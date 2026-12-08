"""Exploratory paired experiment, separate from the accepted ASFL-IoT baseline.

Training-only preprocessing, controlled equal-size label-support partitions and
client-round keyed randomness are intentional experimental changes. No trust
feedback or mitigation is added. Forced inclusion uses simulator-only honesty.
"""
import copy
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import torch

from asfl_iot.brae import brae_filter, make_byzantine
from asfl_iot.datt import datt_filter
from asfl_iot.asyncflp import compute_staleness_weights
from asfl_iot.federated import train_local
from asfl_iot.models import SmallMLP, get_params, set_params, average_params
from asfl_iot.metrics import evaluate_model


def digest_arrays(*arrays):
    h=hashlib.sha256()
    for a in arrays:
        a=np.ascontiguousarray(a);h.update(str((a.shape,str(a.dtype))).encode());h.update(a.tobytes())
    return h.hexdigest()


def parameter_digest(params):
    return digest_arrays(*(v.numpy() for v in params.values()))


@dataclass
class State:
    params: dict
    staleness: np.ndarray
    round: int = 0
    theta: float = .55
    mu: float = .55

    def clone(self):
        return copy.deepcopy(self)


def intervention_keep(natural, arm, target, donor=None):
    natural=list(natural)
    if arm=='reject':return natural
    if target in natural:raise ValueError('Intervention target must be naturally rejected')
    if arm=='include':return natural+[target]
    if arm=='swap':
        if donor not in natural:raise ValueError('Missing retained swap donor')
        return [i for i in natural if i!=donor]+[target]
    raise ValueError(arm)


class Simulation:
    def __init__(self, cfg, seed, minority_clients, weight_mode, byz_frac, packet_loss=0., device='cpu'):
        self.cfg=cfg;self.seed=seed;self.minority_clients=minority_clients
        self.weight_mode=weight_mode;self.packet_loss=packet_loss;self.device=device
        self.n=cfg['num_clients'];self.rounds=cfg['trigger_last_round']+cfg['horizon']
        self.input_dim=64;self.num_classes=10
        raw=load_digits();indices=np.arange(len(raw.target))
        tr,te=train_test_split(indices,test_size=.25,random_state=seed,stratify=raw.target)
        scaler=StandardScaler().fit(raw.data[tr].astype(np.float32))
        self.X=scaler.transform(raw.data[tr].astype(np.float32)).astype(np.float32)
        self.Xtest=scaler.transform(raw.data[te].astype(np.float32)).astype(np.float32)
        self.y=raw.target[tr].astype(np.int64);self.ytest=raw.target[te].astype(np.int64)
        self.train_indices=tr;self.test_indices=te
        rng=np.random.default_rng(np.random.SeedSequence([seed,101]))
        minority=np.where(np.isin(self.y,cfg['minority_labels']))[0];majority=np.where(~np.isin(self.y,cfg['minority_labels']))[0]
        rng.shuffle(minority);rng.shuffle(majority);size=cfg['samples_per_client']
        if len(minority)<minority_clients*size or len(majority)<(self.n-minority_clients)*size:raise ValueError('Insufficient disjoint records')
        if cfg.get('partition_mode','disjoint_label_support')=='mixed_label_support':
            counts=[int(round(size*(cfg['minority_label_fraction'] if c<minority_clients else cfg['majority_label_fraction']))) for c in range(self.n)]
            if sum(counts)>len(minority) or self.n*size-sum(counts)>len(majority):raise ValueError('Insufficient mixed-label records')
            self.parts=[];mi=ma=0
            for count in counts:
                self.parts.append(np.concatenate([minority[mi:mi+count],majority[ma:ma+size-count]]));mi+=count;ma+=size-count
        else:
            self.parts=[minority[c*size:(c+1)*size] if c<minority_clients else majority[(c-minority_clients)*size:(c-minority_clients+1)*size] for c in range(self.n)]
        self.byz=set(rng.choice(np.arange(minority_clients,self.n),int(self.n*byz_frac),replace=False).tolist())
        self.available=rng.random((self.rounds,self.n))>=packet_loss
        self.trust=np.clip(rng.normal(.72,.08,(self.rounds,self.n)),0,1)
        self.anomaly=rng.beta(1.2,10.,(self.rounds,self.n))*.35
        for cid in sorted(self.byz):
            self.trust[:,cid]=np.clip(rng.normal(.58+.005*np.arange(self.rounds),.06),0,1)
            self.anomaly[:,cid]=np.clip(rng.beta(7,2,self.rounds)*.65+.25,0,1)
        with self.rng_scope(0,999):
            model=SmallMLP(self.input_dim,self.num_classes,hidden=cfg['hidden']).to(device)
            self.initial=State(get_params(model),np.zeros(self.n))

    def rng_scope(self, r, cid):
        # All stochastic local operations, including model construction and shuffling,
        # are keyed by seed/round/client. Global RNG state is restored on exit.
        from contextlib import contextmanager
        @contextmanager
        def scope():
            devices=[] if self.device=='cpu' else [torch.device(self.device).index or 0]
            with torch.random.fork_rng(devices=devices):
                torch.manual_seed(int(np.random.SeedSequence([self.seed,r,cid,991]).generate_state(1)[0]))
                yield
        return scope()

    def prepare(self,state):
        r=state.round;params=[]
        for cid,idx in enumerate(self.parts):
            with self.rng_scope(r+1,cid):
                model=SmallMLP(self.input_dim,self.num_classes,hidden=self.cfg['hidden']).to(self.device);set_params(model,state.params)
                train_local(model,self.X[idx],self.y[idx],epochs=self.cfg['local_epochs'],lr=self.cfg['lr'],batch_size=self.cfg['batch_size'],device=self.device)
                p=get_params(model)
                if cid in self.byz:p=make_byzantine(p,'sign_flip')
                params.append(p)
        if self.cfg['use_datt']:
            admitted,theta,mu=datt_filter(self.trust[r],self.anomaly[r],prev_theta=state.theta,prev_mu=state.mu)
        else:admitted=list(range(self.n));theta,mu=state.theta,state.mu
        candidates=[i for i in admitted if self.available[r,i]]
        keep_pos,actual=brae_filter(state.params,[params[i] for i in candidates],self.cfg['brae_mad_beta'],self.cfg['brae_cosine_min'])
        keep=[candidates[k] for k in keep_pos]
        shadow_keep,shadow=brae_filter(state.params,params,self.cfg['brae_mad_beta'],self.cfg['brae_cosine_min'])
        d=shadow['distances'];cutoff=float(np.median(d)+self.cfg['brae_mad_beta']*(np.median(np.abs(d-np.median(d)))+1e-12))
        rows=[]
        for cid in range(self.n):
            pos=candidates.index(cid) if cid in candidates else None
            rows.append(dict(round=r+1,client_id=cid,honest=cid not in self.byz,minority=cid<self.minority_clients,
                available=bool(self.available[r,cid]),admitted=cid in admitted,entered_brae=cid in candidates,
                trust=float(self.trust[r,cid]),anomaly_input=float(self.anomaly[r,cid]),datt_threshold=theta if self.cfg['use_datt'] else None,
                actual_rejected=None if pos is None else cid not in keep,
                actual_distance=None if pos is None or 'distances' not in actual else float(actual['distances'][pos]),
                actual_cosine=None if pos is None or 'cosines' not in actual else float(actual['cosines'][pos]),
                shadow_rejected=cid not in shadow_keep,shadow_distance=float(d[cid]),shadow_cosine=float(shadow['cosines'][cid]),shadow_cutoff=cutoff,
                staleness_before=float(state.staleness[cid]),retained=False,aggregation_weight=0.))
        return dict(params=params,candidates=candidates,keep=keep,rows=rows,theta=theta,mu=mu)

    def apply(self,state,prepared,keep=None):
        keep=prepared['keep'] if keep is None else list(keep)
        if not set(keep).issubset(set(prepared['candidates'])):raise ValueError('Cannot aggregate unavailable or unadmitted clients')
        out=state.clone();out.round+=1;out.theta=prepared['theta'];out.mu=prepared['mu'];out.staleness+=1
        if keep:
            weights=compute_staleness_weights(state.staleness,keep,self.cfg['staleness_lambda']).tolist() if self.weight_mode=='staleness' else [1./len(keep)]*len(keep)
            out.params=average_params([prepared['params'][i] for i in keep],weights)
            for cid,w in zip(keep,weights):out.staleness[cid]=0.
        else:weights=[]
        rows=copy.deepcopy(prepared['rows'])
        for cid,w in zip(keep,weights):rows[cid].update(retained=True,aggregation_weight=float(w))
        for row in rows:row['staleness_after']=float(out.staleness[row['client_id']])
        return out,rows

    def evaluate(self,state):
        with self.rng_scope(state.round+1000,999):
            model=SmallMLP(self.input_dim,self.num_classes,hidden=self.cfg['hidden']).to(self.device);set_params(model,state.params)
            all_metrics=evaluate_model(model,self.Xtest,self.ytest,device=self.device)
            mask=np.isin(self.ytest,self.cfg['minority_labels'])
            minority=evaluate_model(model,self.Xtest[mask],self.ytest[mask],device=self.device)
            majority=evaluate_model(model,self.Xtest[~mask],self.ytest[~mask],device=self.device)
        return dict(accuracy=all_metrics['accuracy'],macro_f1=all_metrics['macro_f1'],minority_accuracy=minority['accuracy'],majority_accuracy=majority['accuracy'])

    def provenance(self):
        return dict(data_sha256=digest_arrays(self.X,self.y,self.Xtest,self.ytest),partition_sha256=digest_arrays(*self.parts),
            train_indices=self.train_indices.tolist(),test_indices=self.test_indices.tolist(),parts=[i.tolist() for i in self.parts],
            byzantine_ids=sorted(self.byz),schedule_sha256=digest_arrays(self.available,self.trust,self.anomaly),initial_parameter_sha256=parameter_digest(self.initial.params))


def run_scenario(sim,out):
    import pandas as pd
    out.mkdir(parents=True,exist_ok=False)
    (out/'provenance.json').write_text(json.dumps(sim.provenance(),indent=2))
    np.savez_compressed(out/'schedule.npz',available=sim.available,trust=sim.trust,anomaly=sim.anomaly)
    state=sim.initial.clone();warm=[];trigger=None
    for r in range(sim.cfg['trigger_last_round']):
        prepared=sim.prepare(state)
        eligible=[i for i in prepared['candidates'] if i<sim.minority_clients and i not in sim.byz and i not in prepared['keep']]
        donor=next((i for i in prepared['keep'] if i>=sim.minority_clients and i not in sim.byz),None)
        if r+1>=sim.cfg['warmup_min_round'] and eligible and donor is not None:
            trigger=min(eligible);break
        state,rows=sim.apply(state,prepared);warm.extend(rows)
    pd.DataFrame(warm).to_csv(out/'warmup_events.csv',index=False)
    if trigger is None:
        result=dict(status='no_trigger',evaluated_rounds=state.round,final=sim.evaluate(state))
        (out/'summary.json').write_text(json.dumps(result,indent=2));return result
    torch.save(dict(params=state.params,staleness=state.staleness,round=state.round,theta=state.theta,mu=state.mu),out/'fork_state.pt')
    before_hash=parameter_digest(state.params);events=[];outcomes=[]
    for arm in sim.cfg['arms']:
        kept=prepared['candidates'] if arm=='filter_disabled' else intervention_keep(prepared['keep'],arm,trigger,donor)
        branch,rows=sim.apply(state,prepared,kept)
        for row in rows:row.update(arm=arm,horizon=0)
        events.extend(rows)
        if arm=='swap':assert len(kept)==len(prepared['keep'])
        for h in range(1,sim.cfg['horizon']+1):
            future=sim.prepare(branch)
            branch,rows=sim.apply(branch,future,future['candidates'] if arm=='filter_disabled' else None)
            for row in rows:row.update(arm=arm,horizon=h)
            events.extend(rows);target=rows[trigger]
            outcomes.append(dict(arm=arm,horizon=h,target=trigger,round=branch.round,
                shadow_rejected=int(target['shadow_rejected']),actual_rejected=target['actual_rejected'],
                distance=target['shadow_distance'],cosine=target['shadow_cosine'],cutoff=target['shadow_cutoff'],
                target_staleness=target['staleness_after'],used_clients=sum(x['retained'] for x in rows),**sim.evaluate(branch)))
    assert before_hash==parameter_digest(state.params),'Branch mutated shared fork state'
    pd.DataFrame(events).to_csv(out/'branch_events.csv',index=False)
    frame=pd.DataFrame(outcomes);frame.to_csv(out/'outcomes.csv',index=False)
    final=frame[frame.horizon==sim.cfg['horizon']].set_index('arm')
    result=dict(status='triggered',trigger_round=state.round+1,target=trigger,donor=donor,natural_kept=len(prepared['keep']),
        minority_clients=sim.minority_clients,seed=sim.seed,weight_mode=sim.weight_mode,
        primary_horizon=sim.cfg['horizon'],
        delta_include_primary=float(final.loc['reject','shadow_rejected']-final.loc['include','shadow_rejected']),
        delta_swap_primary=float(final.loc['reject','shadow_rejected']-final.loc['swap','shadow_rejected']),
        minority_accuracy_gain_include=float(final.loc['include','minority_accuracy']-final.loc['reject','minority_accuracy']),
        minority_accuracy_gain_swap=float(final.loc['swap','minority_accuracy']-final.loc['reject','minority_accuracy']))
    at10=frame[frame.horizon==10].set_index('arm')
    if not at10.empty:
        for arm in ['include','swap']:
            result['delta_'+arm+'_h10']=float(at10.loc['reject','shadow_rejected']-at10.loc[arm,'shadow_rejected'])
    for arm in ['include','swap']:
        a=frame[frame.arm=='reject'].sort_values('horizon');b=frame[frame.arm==arm].sort_values('horizon')
        result['delta_'+arm+'_mean_future']=float(np.mean(a.shadow_rejected.to_numpy()-b.shadow_rejected.to_numpy()))
    (out/'summary.json').write_text(json.dumps(result,indent=2));return result
