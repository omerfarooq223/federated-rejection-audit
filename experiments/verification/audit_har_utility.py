"""Complete crossed utility trace audit and first-seed replay for each cohort."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from experiments.pilot import har_utility as h,causal
from experiments.verification.audit_digit_cases import read,validate_events

def load(p):return json.loads(p.read_text())
def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);checks=[];torch.set_num_threads(4)
    try:
        m=load(a.batch/'manifest.json');c=m['config'];cfg=c['common'];assert m['status']=='complete' and m['exit_code']==0 and m['cases']==128
        assert len(c['seeds'])==32 and len(set(c['seeds']))==32 and len(c['cohorts'])==4 and sorted(sum(c['cohorts'],[]))==list(range(7,31))
        assert hashlib.sha256((a.batch/'config.json').read_bytes()).hexdigest()==m['config_sha256']
        for name,digest in m['source_hashes'].items():assert hashlib.sha256((a.batch/'source_snapshot'/name).read_bytes()).hexdigest()==digest and hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
        table=read(a.batch/'summary.csv');assert len(table)==128 and not table.duplicated(['seed','cohort']).any();total=warm_total=0;replays=[]
        for seed in c['seeds']:
            for cohort,subjects in enumerate(c['cohorts']):
                name=f'seed{seed}_cohort{cohort}';d=a.batch/name;sim=h.HARSimulation(cfg,seed,subjects);prov=load(d/'provenance.json');assert json.loads(json.dumps(sim.provenance()))==prov
                assert not set(prov['train_indices'])&set(prov['test_indices']) and not set(prov['train_indices'])&set(prov['validation_indices']) and not set(prov['validation_indices'])&set(prov['test_indices'])
                assert not set(sum(prov['train_half_sha256'],[]))&set(sum(prov['test_half_sha256'],[]))
                assert sorted(prov['client_subjects'])==subjects and len(set(np.concatenate(sim.parts)))==360
                for ids in sim.parts:assert np.array_equal(np.bincount(sim.y[ids],minlength=6),np.full(6,10))
                plans=load(d/'minibatch_plan_hashes.json');expected={f'{r}:{cid}':causal.digest_arrays(*h.index_plan(seed,r,cid,60,2)) for r in range(1,cfg['fork_round']+cfg['horizon']+1) for cid in range(6)};assert plans==expected
                fork=torch.load(d/'fork_state.pt',weights_only=False);assert fork['round']==cfg['fork_round']-1
                warm=read(d/'warmup_events.csv');validate_events(warm.assign(arm='reject',horizon=warm['round']-1),dict(cfg,arms=['reject'],horizon=cfg['fork_round']-2),{'staleness':np.zeros(6)},'uniform',{},interventions=False)
                assert np.array_equal(warm[warm['round']==fork['round']].sort_values('client_id').staleness_after,fork['staleness'])
                events=read(d/'events.csv');assert len(events)==14*(cfg['horizon']+1)*6 and not events.duplicated(['arm','horizon','client_id']).any();assign=load(d/'assignments.json')
                natural=events[events.policy=='brae'];validate_events(natural,dict(cfg,arms=sorted(natural.arm.unique())),fork,'uniform',{},interventions=False)
                for arm,g in events.groupby('arm'):
                    g0=g[g.horizon==0].sort_values('client_id');omit=int(g0.omitted.iloc[0]);expectedkeep=[i for i in range(6) if i!=omit];assert assign[arm]==expectedkeep and g0.retained.tolist()==[i in expectedkeep for i in range(6)]
                    validate_events(g0.assign(arm='fork',horizon=0),dict(cfg,arms=['fork'],horizon=0),fork,'uniform',{},interventions=False)
                    if arm.startswith('all_'):
                        future=g[g.horizon>0].copy();future['horizon']-=1;future['arm']='filter_disabled';validate_events(future,dict(cfg,arms=['filter_disabled'],horizon=cfg['horizon']-1),{'staleness':g0.staleness_after.to_numpy()},'uniform',{},interventions=False)
                # All oracle fork arms use the same prepared client uploads/filter geometry.
                forkrows=events[events.horizon==0]
                for cid,g in forkrows.groupby('client_id'):
                    for col in ['shadow_rejected','shadow_distance','shadow_cutoff','shadow_cosine','actual_rejected','actual_distance','actual_cosine']:assert g[col].nunique()==1
                f=read(d/'outcomes.csv');assert len(f)==14*cfg['horizon']*6 and not f.duplicated(['arm','horizon','client_id']).any()
                link=f.merge(events,on=['arm','horizon','client_id'],validate='one_to_one',suffixes=('_out','_event'));assert len(link)==len(f) and np.array_equal(link.rejected,link.shadow_rejected.astype(int))
                for x,y in [('distance','shadow_distance'),('cosine','shadow_cosine'),('cutoff','shadow_cutoff')]:assert np.array_equal(link[x],link[y])
                assert f.accuracy.between(0,1).all() and np.isfinite(f.loss).all();client=read(d/'client_summary.csv');s=load(d/'summary.json');end=f[f.horizon==cfg['horizon']];gs=[]
                for cid in range(6):
                    got=client[client.client_id==cid].iloc[0];assert got.participant==sim.client_subjects[cid];v={}
                    for policy in ['brae','all']:
                        q=end[(end.client_id==cid)&(end.policy==policy)];own=q[q.omitted==cid].iloc[0];others=q[(q.omitted>=0)&(q.omitted!=cid)];full=q[q.omitted==-1].iloc[0]
                        v[policy]=float(others.accuracy.mean()-own.accuracy);assert np.isclose(v[policy],got['U_'+policy],rtol=0,atol=1e-14)
                        assert np.isclose(own.rejected-others.rejected.mean(),got['T_'+policy],rtol=0,atol=1e-14)
                        assert np.isclose(full.accuracy,got['full_accuracy_'+policy],rtol=0,atol=1e-14)
                    g=v['brae']-v['all'];assert np.isclose(g,got.G,rtol=0,atol=1e-14);gs.append(g)
                assert np.isclose(np.mean(gs),s['G'],rtol=0,atol=1e-14)
                if seed==c['seeds'][0]:
                    state=causal.State(**fork);altered=state.clone();altered.staleness+=17+np.arange(6);p0=sim.prepare(state);p1=sim.prepare(altered)
                    assert all(torch.equal(v,p1['params'][i][k]) for i,p in enumerate(p0['params']) for k,v in p.items())
                    a0,_=sim.apply(state,p0);a1,_=sim.apply(altered,p1);assert all(torch.equal(v,a1.params[k]) for k,v in a0.params.items())
                    dest=a.out/f'first_seed_cohort{cohort}_replay';assert h.run_case(cfg,seed,subjects,dest)==s
                    for filename in ['events.csv','outcomes.csv','warmup_events.csv','client_summary.csv']:pd.testing.assert_frame_equal(read(d/filename),read(dest/filename),check_exact=True)
                    assert load(d/'final_hashes.json')==load(dest/'final_hashes.json');replays.append(cohort)
                total+=len(events);warm_total+=len(warm);checks.append(dict(seed=seed,cohort=cohort,status='pass',source_data_provenance=True,all_geometry_age_weights=True,assignments=True,outcome_links=True,utility_recomputed=True,minibatches_policy_independent=True))
        pd.DataFrame(checks).to_csv(a.out/'case_checks.csv',index=False);result=dict(status='pass',cases=len(checks),seed_families=32,external_participants=24,disjoint_cohorts=4,branch_event_rows=total,warmup_event_rows=warm_total,first_seed_exact_replay_cohorts=replays,age_only_model_invariance_first_seed=True,configuration_sha256=m['config_sha256']);(a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    except BaseException:
        pd.DataFrame(checks).to_csv(a.out/'case_checks_partial.csv',index=False);(a.out/'failure.txt').write_text(traceback.format_exc());raise
if __name__=='__main__':main()
