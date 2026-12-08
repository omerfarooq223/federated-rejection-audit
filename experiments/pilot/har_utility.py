"""Isolated CNN omission-by-continuation diagnostic on UCI-HAR.

BRAE and accepted aggregation/SGD formulas are preserved. Filter-disabled arms
are oracle diagnostics; no deployable algorithm is introduced.
"""
import argparse,hashlib,importlib.metadata,json,platform,shutil,sys,time,traceback
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from asfl_iot.models import get_params,set_params
from experiments.pilot import causal
from experiments.pilot.architecture_sensitivity import index_plan,ordered_train

class SignalCNN(torch.nn.Module):
    def __init__(self):
        super().__init__();self.body=torch.nn.Sequential(torch.nn.Conv1d(9,16,5,2,2),torch.nn.ReLU(),torch.nn.Conv1d(16,32,5,2,2),torch.nn.ReLU(),torch.nn.AdaptiveAvgPool1d(4),torch.nn.Flatten());self.head=torch.nn.Linear(128,6)
    def forward(self,x):return self.head(self.body(x))

class HARSimulation(causal.Simulation):
    def __init__(self,cfg,seed,subjects):
        self.cfg=cfg;self.seed=seed;self.n=6;self.minority_clients=1;self.input_dim=9;self.num_classes=6;self.device='cpu';self.weight_mode='uniform';self.packet_loss=0.;self.byz=set();self.rounds=cfg['trigger_last_round']+cfg['horizon']
        cache=ROOT/cfg['signal_cache'];meta=json.loads((cache.parent/'manifest.json').read_text());assert hashlib.sha256(cache.read_bytes()).hexdigest()==meta['signals_sha256']
        d=np.load(cache);uid=d['uid'];split=d['split'];cohort=np.isin(uid,subjects);tr=np.where(cohort&(split=='train'))[0]
        mean=d['X'][tr].mean(axis=(0,2),dtype=np.float64);scale=d['X'][tr].std(axis=(0,2),dtype=np.float64);assert (scale>0).all()
        full=((d['X'][tr]-mean[None,:,None])/scale[None,:,None]).astype(np.float32)
        stats=np.concatenate([full.mean(2),full.std(2)],axis=1);fleet=stats.mean(0);dist={int(i):float(np.linalg.norm(stats[uid[tr]==i].mean(0)-fleet)) for i in subjects};focal=min(subjects,key=lambda i:(-dist[int(i)],int(i)))
        self.client_subjects=[int(focal)]+[int(i) for i in sorted(subjects) if i!=focal]
        self.train_indices=tr;self.X=full;self.y=d['y'][tr];self.parts=[]
        for cid,person in enumerate(self.client_subjects):
            rng=np.random.default_rng(np.random.SeedSequence([seed,int(person),101]))
            self.parts.append(np.concatenate([rng.choice(np.where((uid[tr]==person)&(self.y==label))[0],10,replace=False) for label in range(6)]))
        self.evaluation={}
        for name in ['validation','test']:
            idx=np.where(cohort&(split==name))[0];self.evaluation[name]=dict(X=((d['X'][idx]-mean[None,:,None])/scale[None,:,None]).astype(np.float32),y=d['y'][idx],ids=np.array([self.client_subjects.index(int(i)) for i in uid[idx]]),indices=idx)
        te=self.evaluation['test'];self.Xtest=te['X'];self.ytest=te['y'];self.test_indices=te['indices'];self.test_client_ids=te['ids'];self.test_mask=te['ids']==0
        self.available=np.ones((self.rounds,6),dtype=bool);self.trust=np.full((self.rounds,6),.72);self.anomaly=np.zeros((self.rounds,6));self.minibatch_plan_hashes={}
        with self.rng_scope(0,999):self.initial=causal.State(get_params(SignalCNN()),np.zeros(6))
        self.extra=dict(dataset='UCI-HAR_v1.0_course_mirror',source_sha256=meta['source_sha256'],signal_sha256=meta['signals_sha256'],client_subjects=self.client_subjects,focal_centroid_distances=dist,channel_mean=mean.tolist(),channel_scale=scale.tolist(),normalization_fit_indices=tr.tolist(),client_label_counts=[np.bincount(self.y[p],minlength=6).tolist() for p in self.parts],validation_indices=self.evaluation['validation']['indices'].tolist(),test_half_sha256=d['half_sha256'][self.test_indices].tolist(),train_half_sha256=d['half_sha256'][tr].tolist(),model='CNN16/32 temporal9x128',local_samples=60)
    def prepare(self,state):
        cid=0
        def train(model,X,y,epochs,lr,batch_size,device):
            nonlocal cid
            orders=index_plan(self.seed,state.round+1,cid,len(y),epochs);key=f'{state.round+1}:{cid}';h=causal.digest_arrays(*orders);assert self.minibatch_plan_hashes.setdefault(key,h)==h;cid+=1
            ordered_train(model,X,y,orders,lr,batch_size,device)
        with patch.object(causal,'SmallMLP',lambda *args,**kwargs:SignalCNN()),patch.object(causal,'train_local',train):result=super().prepare(state)
        assert cid==6;return result
    def provenance(self):return dict(super().provenance(),**self.extra)
    def metrics(self,state,split='test'):
        d=self.evaluation[split]
        with self.rng_scope(state.round+1000,999):model=SignalCNN()
        set_params(model,state.params);model.eval()
        with torch.no_grad():
            logits=model(torch.from_numpy(d['X']));pred=logits.argmax(1).numpy();loss=torch.nn.functional.cross_entropy(logits,torch.from_numpy(d['y']),reduction='none').numpy()
        return [dict(client_id=i,participant=self.client_subjects[i],accuracy=float((pred[d['ids']==i]==d['y'][d['ids']==i]).mean()),loss=float(loss[d['ids']==i].mean()),test_examples=int((d['ids']==i).sum())) for i in range(6)]

def development(cfg,out):
    out.mkdir(exist_ok=False);rows=[]
    for lr in cfg['development']['learning_rates']:
        for rounds in cfg['development']['rounds']:
            for policy in ['brae','all']:
                c=dict(cfg['common'],lr=lr,trigger_last_round=rounds+1,horizon=1);sim=HARSimulation(c,cfg['development']['seed'],cfg['development']['subjects']);state=sim.initial.clone()
                for _ in range(rounds):
                    prepared=sim.prepare(state);state,_=sim.apply(state,prepared,None if policy=='brae' else prepared['candidates'])
                vals=sim.metrics(state,'validation');row=dict(lr=lr,rounds=rounds,policy=policy,mean_client_validation_accuracy=float(np.mean([v['accuracy'] for v in vals])),client_validation_accuracy=[v['accuracy'] for v in vals],final_hash=causal.parameter_digest(state.params));rows.append(row);print(json.dumps(row),flush=True)
    table=pd.DataFrame(rows);table.to_csv(out/'candidates.csv',index=False);scores=table.groupby(['lr','rounds']).mean_client_validation_accuracy.min();best=sorted([(float(v),int(r),float(l)) for (l,r),v in scores.items()],key=lambda t:(-t[0],t[1],t[2]))[0]
    result=dict(status='pass' if best[0]>=cfg['development']['minimum_validation_accuracy'] else 'failed_quality_gate',selected_lr=best[2],selected_rounds=best[1],minimum_two_policy_mean_client_validation_accuracy=best[0],test_predictions_used=False,subjects=cfg['development']['subjects'],selection='maximize minimum policy mean-client validation accuracy; fewer rounds then lower lr tie-break')
    (out/'selection.json').write_text(json.dumps(result,indent=2));return result

def run_case(cfg,seed,subjects,out):
    out.mkdir(exist_ok=False);sim=HARSimulation(cfg,seed,subjects);(out/'provenance.json').write_text(json.dumps(sim.provenance(),indent=2));state=sim.initial.clone();warm=[]
    for _ in range(cfg['fork_round']-1):state,rows=sim.apply(state,sim.prepare(state));warm.extend(rows)
    pd.DataFrame(warm).to_csv(out/'warmup_events.csv',index=False);torch.save(vars(state),out/'fork_state.pt');prepared=sim.prepare(state);original=causal.parameter_digest(state.params);events=[];outcomes=[];final={};assignments={}
    for policy in ['brae','all']:
        for omit in [-1,*range(6)]:
            arm=f'{policy}_'+('full' if omit==-1 else f'omit{omit}');keep=[i for i in range(6) if i!=omit];assignments[arm]=keep;branch,trace=sim.apply(state,prepared,keep)
            for r in trace:r.update(arm=arm,policy=policy,omitted=omit,horizon=0)
            events.extend(trace)
            for h in range(1,cfg['horizon']+1):
                ready=sim.prepare(branch);branch,trace=sim.apply(branch,ready,None if policy=='brae' else ready['candidates']);metrics=sim.metrics(branch)
                for r,metric in zip(trace,metrics):
                    r.update(arm=arm,policy=policy,omitted=omit,horizon=h)
                    outcomes.append(dict(arm=arm,policy=policy,omitted=omit,horizon=h,rejected=int(r['shadow_rejected']),distance=r['shadow_distance'],cosine=r['shadow_cosine'],cutoff=r['shadow_cutoff'],**metric))
                events.extend(trace)
            final[arm]=causal.parameter_digest(branch.params)
    assert causal.parameter_digest(state.params)==original
    pd.DataFrame(events).to_csv(out/'events.csv',index=False);pd.DataFrame(outcomes).to_csv(out/'outcomes.csv',index=False)
    for name,value in [('assignments',assignments),('final_hashes',final),('minibatch_plan_hashes',sim.minibatch_plan_hashes)]: (out/(name+'.json')).write_text(json.dumps(value,indent=2,sort_keys=True))
    f=pd.DataFrame(outcomes);f=f[f.horizon==cfg['horizon']];rows=[]
    for cid in range(6):
        v=dict(client_id=cid,participant=sim.client_subjects[cid],focal=cid==0)
        for policy in ['brae','all']:
            q=f[(f.client_id==cid)&(f.policy==policy)].set_index('omitted');others=q.loc[[i for i in range(6) if i!=cid]]
            v['U_'+policy]=float(others.accuracy.mean()-q.loc[cid,'accuracy']);v['T_'+policy]=float(q.loc[cid,'rejected']-others.rejected.mean());v['full_accuracy_'+policy]=float(q.loc[-1,'accuracy']);v['full_minus_own_accuracy_'+policy]=float(q.loc[-1,'accuracy']-q.loc[cid,'accuracy'])
        v['G']=v['U_brae']-v['U_all'];rows.append(v)
    pd.DataFrame(rows).to_csv(out/'client_summary.csv',index=False);result=dict(seed=seed,subjects=subjects,status='complete',G=float(np.mean([r['G'] for r in rows])),U_brae=float(np.mean([r['U_brae'] for r in rows])),U_all=float(np.mean([r['U_all'] for r in rows])),focal_U_brae=rows[0]['U_brae'],focal_T_brae=rows[0]['T_brae'],full_accuracy_brae=float(np.mean([r['full_accuracy_brae'] for r in rows])),full_accuracy_all=float(np.mean([r['full_accuracy_all'] for r in rows])))
    (out/'summary.json').write_text(json.dumps(result,indent=2));return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--development',action='store_true');a=p.parse_args();cfg=json.loads(a.config.read_text());torch.set_num_threads(4)
    if a.development:root=a.out.parent
    else:root=a.out;root.mkdir(exist_ok=False)
    sources=[Path(__file__),ROOT/'experiments/pilot/har_external.py',ROOT/'experiments/pilot/architecture_sensitivity.py',ROOT/'experiments/pilot/causal.py',ROOT/'asfl_iot/models.py',ROOT/'asfl_iot/brae.py',ROOT/'asfl_iot/federated.py'];hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    manifest=dict(status='running',command=[sys.executable,*sys.argv],config=cfg,config_sha256=hashlib.sha256(a.config.read_bytes()).hexdigest(),source_hashes=hashes,python=sys.version,platform=platform.platform(),packages={n:importlib.metadata.version(n) for n in ['torch','numpy','pandas','scipy']},accepted_sha='98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563',device='cpu');start=time.perf_counter()
    try:
        if a.development:r=development(cfg,a.out);manifest['result']=r
        else:
            snap=root/'source_snapshot';snap.mkdir()
            for name in hashes:
                dest=snap/name;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(ROOT/name,dest)
            shutil.copy2(a.config,root/'config.json');rows=[]
            for seed in cfg['seeds']:
                for cohort,subjects in enumerate(cfg['cohorts']):
                    name=f'seed{seed}_cohort{cohort}';r=run_case(cfg['common'],seed,subjects,root/name);r.update(cohort=cohort,scenario=name);rows.append(r);pd.DataFrame(rows).to_csv(root/'summary.csv',index=False);print(json.dumps(r),flush=True)
            manifest['cases']=len(rows)
        manifest.update(status='complete',exit_code=0)
    except BaseException:
        manifest.update(status='failed',exit_code=1);root.mkdir(exist_ok=True);(root/'failure.txt').write_text(traceback.format_exc());raise
    finally:
        manifest['wall_seconds']=time.perf_counter()-start;(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
