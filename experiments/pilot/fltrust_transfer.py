"""Prospective FLTrust transfer diagnostic, separate from ASFL-IoT.

Fresh gradient scores only; author-code sign convention, no persistent trust.
"""
import argparse,copy,hashlib,importlib.metadata,json,platform,shutil,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from asfl_iot.models import get_params,set_params
from experiments.pilot import causal
from experiments.pilot.har_utility import HARSimulation,SignalCNN

def vector(params):return torch.cat([v.reshape(-1).double() for v in params.values()])
def fltrust_weights(gradients,root):
    norms=torch.linalg.vector_norm(gradients,dim=1);rn=torch.linalg.vector_norm(root)
    cosine=(gradients@root)/(norms+1e-9)/(rn+1e-9)
    scores=torch.clamp(cosine,min=0);weights=scores/(scores.sum()+1e-9)
    scales=rn/(norms+1e-9)
    update=(gradients*scales[:,None]*weights[:,None]).sum(0)
    return update,cosine,scores,weights,scales

def root_indices(cfg):
    c=dict(cfg['common']);dev=HARSimulation(c,cfg['development']['seed'],cfg['development']['subjects']);d=np.load(ROOT/c['signal_cache'])
    used=dev.train_indices[np.concatenate(dev.parts)];pool=np.where(np.isin(d['uid'],cfg['development']['subjects'])&(d['split']=='train')&~np.isin(np.arange(len(d['y'])),used))[0]
    rng=np.random.default_rng(cfg['root_seed']);idx=np.concatenate([rng.choice(pool[d['y'][pool]==i],10,replace=False) for i in range(6)])
    assert not set(idx)&set(used)
    return idx

class TransferSimulation(HARSimulation):
    def __init__(self,cfg,seed,subjects,root_idx):
        super().__init__(cfg,seed,subjects);self.root_idx=np.asarray(root_idx);d=np.load(ROOT/cfg['signal_cache']);mean=np.asarray(self.extra['channel_mean']);scale=np.asarray(self.extra['channel_scale'])
        assert np.all(d['split'][self.root_idx]=='train') and not set(self.root_idx)&set(self.train_indices[np.concatenate(self.parts)])
        self.root_X=((d['X'][self.root_idx]-mean[None,:,None])/scale[None,:,None]).astype(np.float32);self.root_y=d['y'][self.root_idx]
        self.extra.update(algorithm='FLTrust gradient core; author-code epsilon1e-9/sign; mean CE',root_indices=self.root_idx.tolist(),root_participants=sorted(set(d['uid'][self.root_idx].tolist())),root_hash=causal.digest_arrays(self.root_idx,self.root_X,self.root_y),optimizer='one mean-loss gradient per client per round, no momentum; full root gradient',global_lr=cfg['lr'])
    def gradient(self,state,X,y,cid):
        with self.rng_scope(state.round+1,cid):model=SignalCNN()
        set_params(model,state.params);model.train();loss=torch.nn.functional.cross_entropy(model(torch.from_numpy(X)),torch.from_numpy(y));loss.backward()
        return torch.cat([p.grad.detach().reshape(-1).double() for p in model.parameters()])
    def prepare(self,state):
        gradients=[]
        for cid,p in enumerate(self.parts):
            rng=np.random.default_rng(np.random.SeedSequence([self.seed,state.round+1,cid,26591]));idx=rng.choice(len(p),self.cfg['batch_size'],replace=False)
            key=f'{state.round+1}:{cid}';h=causal.digest_arrays(idx);assert self.minibatch_plan_hashes.setdefault(key,h)==h
            gradients.append(self.gradient(state,self.X[p[idx]],self.y[p[idx]],cid))
        gradients=torch.stack(gradients);root=self.gradient(state,self.root_X,self.root_y,999)
        update,cosine,scores,weights,scales=fltrust_weights(gradients,root)
        return dict(gradients=gradients,root=root,update=update,cosine=cosine,scores=scores,weights=weights,scales=scales)
    def apply(self,state,ready,policy='fltrust',keep=None):
        keep=list(range(6)) if keep is None else list(keep);out=state.clone();out.round+=1;out.staleness+=1
        if policy=='fltrust':
            assert keep==list(range(6));update=ready['update'];weights=ready['weights'];scales=ready['scales']
        elif policy=='all':
            weights=torch.zeros(6,dtype=torch.float64);weights[keep]=1/len(keep);scales=torch.ones(6,dtype=torch.float64);update=(ready['gradients']*weights[:,None]).sum(0)
        else:raise ValueError(policy)
        offset=0
        for name,p in out.params.items():
            n=p.numel();out.params[name]=p-self.cfg['lr']*update[offset:offset+n].reshape(p.shape).to(p.dtype);offset+=n
        rows=[]
        for cid in range(6):
            w=float(weights[cid]);out.staleness[cid]=0 if w>0 else out.staleness[cid]
            rows.append(dict(round=out.round,client_id=cid,shadow_rejected=bool(ready['scores'][cid]==0),cosine=float(ready['cosine'][cid]),score=float(ready['scores'][cid]),aggregation_weight=w,normalization_scale=float(scales[cid]),root_norm=float(torch.linalg.vector_norm(ready['root'])),gradient_norm=float(torch.linalg.vector_norm(ready['gradients'][cid])),all_zero_scores=bool(ready['scores'].sum()==0),retained=w>0,staleness_before=float(state.staleness[cid]),staleness_after=float(out.staleness[cid]),gradient_hash=causal.digest_arrays(ready['gradients'][cid].numpy()),root_gradient_hash=causal.digest_arrays(ready['root'].numpy())))
        return out,rows

def development(cfg,out):
    out.mkdir(exist_ok=False);root=root_indices(cfg);np.save(out/'root_indices.npy',root);rows=[]
    for lr in cfg['development']['learning_rates']:
        for rounds in cfg['development']['rounds']:
            for policy in ['fltrust','all']:
                c=dict(cfg['common'],lr=lr,trigger_last_round=rounds+1);sim=TransferSimulation(c,cfg['development']['seed'],cfg['development']['subjects'],root);state=sim.initial.clone()
                for _ in range(rounds):state,_=sim.apply(state,sim.prepare(state),policy)
                vals=sim.metrics(state,'validation');row=dict(lr=lr,rounds=rounds,policy=policy,mean_client_validation_accuracy=float(np.mean([v['accuracy'] for v in vals])),client_validation_accuracy=[v['accuracy'] for v in vals],final_hash=causal.parameter_digest(state.params));rows.append(row);print(json.dumps(row),flush=True)
    table=pd.DataFrame(rows);table.to_csv(out/'candidates.csv',index=False);scores=table.groupby(['lr','rounds']).mean_client_validation_accuracy.min();best=sorted([(float(v),int(r),float(l)) for (l,r),v in scores.items()],key=lambda t:(-t[0],t[1],t[2]))[0]
    result=dict(status='pass' if best[0]>=cfg['development']['minimum_validation_accuracy'] else 'failed_quality_gate',selected_lr=best[2],selected_rounds=best[1],minimum_two_policy_mean_client_validation_accuracy=best[0],test_predictions_used=False,root_indices=root.tolist(),root_index_hash=causal.digest_arrays(root));(out/'selection.json').write_text(json.dumps(result,indent=2));return result

def run_case(cfg,seed,subjects,root_idx,out):
    out.mkdir(exist_ok=False);sim=TransferSimulation(cfg,seed,subjects,root_idx);(out/'provenance.json').write_text(json.dumps(sim.provenance(),indent=2));state=sim.initial.clone();warm=[]
    for _ in range(cfg['fork_round']-1):state,rows=sim.apply(state,sim.prepare(state));warm.extend(rows)
    pd.DataFrame(warm).to_csv(out/'warmup_events.csv',index=False);torch.save(vars(state),out/'fork_state.pt');prepared=sim.prepare(state);original=causal.parameter_digest(state.params);events=[];outcomes=[];final={}
    for policy in ['fltrust','all']:
        for omit in [-1,*range(6)]:
            arm=f'{policy}_'+('full' if omit==-1 else f'omit{omit}');keep=[i for i in range(6) if i!=omit];branch,trace=sim.apply(state,prepared,'all',keep)
            for r in trace:r.update(arm=arm,policy=policy,omitted=omit,horizon=0)
            events.extend(trace)
            for h in range(1,cfg['horizon']+1):
                branch,trace=sim.apply(branch,sim.prepare(branch),policy);metrics=sim.metrics(branch)
                for r,metric in zip(trace,metrics):
                    r.update(arm=arm,policy=policy,omitted=omit,horizon=h);outcomes.append(dict(arm=arm,policy=policy,omitted=omit,horizon=h,rejected=int(r['shadow_rejected']),**metric))
                events.extend(trace)
            final[arm]=causal.parameter_digest(branch.params)
    assert causal.parameter_digest(state.params)==original
    pd.DataFrame(events).to_csv(out/'events.csv',index=False);pd.DataFrame(outcomes).to_csv(out/'outcomes.csv',index=False)
    for name,value in [('final_hashes',final),('minibatch_plan_hashes',sim.minibatch_plan_hashes)]: (out/(name+'.json')).write_text(json.dumps(value,indent=2,sort_keys=True))
    result=dict(seed=seed,subjects=subjects,status='complete');(out/'summary.json').write_text(json.dumps(result,indent=2));return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--development',action='store_true');a=p.parse_args();cfg=json.loads(a.config.read_text());torch.set_num_threads(4);start=time.perf_counter()
    if not a.development:a.out.mkdir(exist_ok=False)
    sources=[Path(__file__),ROOT/'experiments/pilot/har_utility.py',ROOT/'experiments/pilot/causal.py',ROOT/'asfl_iot/models.py'];hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources};manifest=dict(status='running',command=[sys.executable,*sys.argv],config=cfg,config_sha256=hashlib.sha256(a.config.read_bytes()).hexdigest(),source_hashes=hashes,python=sys.version,platform=platform.platform(),packages={n:importlib.metadata.version(n) for n in ['torch','numpy','pandas','scipy']},accepted_sha='98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563',device='cpu')
    try:
        if a.development:manifest['result']=development(cfg,a.out)
        else:
            snap=a.out/'source_snapshot';snap.mkdir()
            for name in hashes:
                dest=snap/name;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(ROOT/name,dest)
            shutil.copy2(a.config,a.out/'config.json');rows=[]
            for seed in cfg['seeds']:
                for cohort,subjects in enumerate(cfg['cohorts']):
                    name=f'seed{seed}_cohort{cohort}';r=run_case(cfg['common'],seed,subjects,cfg['root_indices'],a.out/name);r.update(cohort=cohort,scenario=name);rows.append(r);pd.DataFrame(rows).to_csv(a.out/'summary.csv',index=False);print(json.dumps(r),flush=True)
            manifest['cases']=len(rows)
        manifest.update(status='complete',exit_code=0)
    except BaseException:
        manifest.update(status='failed',exit_code=1);a.out.mkdir(exist_ok=True);(a.out/'failure.txt').write_text(traceback.format_exc());raise
    finally:
        manifest['wall_seconds']=time.perf_counter()-start;(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
