"""All-case geometry/budget/state audit plus selected exact CPU replays."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
import torch
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from experiments.pilot.fltrust_transfer import run_case,TransferSimulation
from experiments.pilot import causal

def check_rows(f):
    c=f.cosine.to_numpy();scores=np.maximum(c,0);np.testing.assert_allclose(scores,f.score,rtol=0,atol=1e-15);assert np.array_equal(f.shadow_rejected.to_numpy(),scores==0)
    numeric=f[['cosine','score','aggregation_weight','normalization_scale','root_norm','gradient_norm']].to_numpy();assert np.isfinite(numeric).all()
    assert np.all(f.staleness_after.to_numpy()==np.where(f.retained,0,f.staleness_before+1))
    for key,g in f.groupby(['round']):
        if 'horizon' not in g or g.horizon.iloc[0]>0:
            if 'policy' not in g or g.policy.iloc[0]=='fltrust':
                expected=g.score.to_numpy()/(g.score.sum()+1e-9);np.testing.assert_allclose(g.aggregation_weight,expected,rtol=1e-13,atol=1e-15);np.testing.assert_allclose(g.normalization_scale,g.root_norm/(g.gradient_norm+1e-9),rtol=1e-13)
                assert g.all_zero_scores.eq(g.score.sum()==0).all()
    assert np.array_equal(f.retained.to_numpy(),f.aggregation_weight.to_numpy()>0)

def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);m=json.loads((a.batch/'manifest.json').read_text());assert m['status']=='complete';cfg=m['config'];assert hashlib.sha256((a.batch/'config.json').read_bytes()).hexdigest()==m['config_sha256'];torch.set_num_threads(4);total=warm_total=0;replays=[];allzero=0;min_root=float('inf')
    for name,sha in m['source_hashes'].items():assert hashlib.sha256((a.batch/'source_snapshot'/name).read_bytes()).hexdigest()==sha and hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha
    data=np.load(ROOT/cfg['common']['signal_cache']);idx=cfg['root_indices'];assert np.all(data['split'][idx]=='train') and set(data['uid'][idx])<=set(range(1,7));assert not set(sum(cfg['cohorts'],[]))&set(data['uid'][idx])
    for seed in cfg['seeds']:
        for cohort,subjects in enumerate(cfg['cohorts']):
            d=a.batch/f'seed{seed}_cohort{cohort}';prov=json.loads((d/'provenance.json').read_text());sim=TransferSimulation(cfg['common'],seed,subjects,idx);assert json.loads(json.dumps(sim.provenance()))==prov;assert np.array_equal(np.sort(sim.client_subjects),sorted(subjects))
            plans=json.loads((d/'minibatch_plan_hashes.json').read_text());assert len(plans)==(cfg['common']['fork_round']+10)*6
            for key,h in plans.items():
                r,c=map(int,key.split(':'));rng=np.random.default_rng(np.random.SeedSequence([seed,r,c,26591]));assert causal.digest_arrays(rng.choice(60,32,replace=False))==h
            w=pd.read_csv(d/'warmup_events.csv',float_precision='round_trip');f=pd.read_csv(d/'events.csv',float_precision='round_trip');out=pd.read_csv(d/'outcomes.csv',float_precision='round_trip');assert len(w)==1440 and len(f)==924 and len(out)==840;check_rows(w);warm_total+=len(w);total+=len(f)
            for arm,g in f.groupby('arm'):
                check_rows(g);assert len(g)==66 and g.groupby('horizon').size().eq(6).all();policy=g.policy.iloc[0];omit=int(g.omitted.iloc[0]);zero=g[g.horizon==0];keep=[i for i in range(6) if i!=omit];assert zero[zero.retained].client_id.tolist()==keep;np.testing.assert_allclose(zero.aggregation_weight,[1/len(keep) if i in keep else 0 for i in range(6)],rtol=0,atol=0)
                if policy=='all':
                    q=g[g.horizon>0];np.testing.assert_allclose(q.aggregation_weight,1/6,rtol=0,atol=0);assert q.retained.all() and q.normalization_scale.eq(1).all()
                q=out[out.arm==arm].merge(g[g.horizon>0],on=['arm','policy','omitted','horizon','client_id'],validate='one_to_one');assert np.array_equal(q.rejected.to_numpy().astype(bool),q.shadow_rejected);assert q.accuracy.between(0,1).all()
            zero=f[f.horizon==0];assert zero.groupby('client_id').gradient_hash.nunique().eq(1).all() and zero.root_gradient_hash.nunique()==1
            allzero+=int(w.all_zero_scores.sum()+f.all_zero_scores.sum());min_root=min(min_root,float(w.root_norm.min()),float(f.root_norm.min()))
            if seed==cfg['seeds'][0]:
                dest=a.out/f'replay_cohort{cohort}';run_case(cfg['common'],seed,subjects,idx,dest)
                for file in ['warmup_events.csv','events.csv','outcomes.csv','final_hashes.json','minibatch_plan_hashes.json','provenance.json']:
                    assert hashlib.sha256((dest/file).read_bytes()).hexdigest()==hashlib.sha256((d/file).read_bytes()).hexdigest(),file
                replays.append(dict(seed=seed,cohort=cohort,exact=True))
    result=dict(status='pass',cases=64,branch_rows=total,warmup_rows=warm_total,exact_replays=replays,all_zero_score_rows=allzero,minimum_root_norm=min_root,source_hashes_match=True,all_gradients_plans_match=True,root_train_only_disjoint=True);(a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
