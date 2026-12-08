"""Fresh-query selective forecasting with exact auditing for other cohorts.
Different coverage promise from the old uniform casewise certification gate.
"""
import argparse,gzip,hashlib,importlib.metadata,json,math,os,platform,shutil,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from experiments.pilot import causal
from experiments.pilot.har_utility import HARSimulation
from experiments.pilot.fltrust_transfer import TransferSimulation

def save_json(path,obj):
    with open(path,'x') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
def compress_json(path,obj):
    with gzip.open(path,'wt') as f:json.dump(obj,f)
def hash_file(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def kernel(d,s):
    assert np.isfinite(d[np.ix_(s,s)]).all()
    return float(np.mean([(d[i,j]-d[i,i]+d[j,i]-d[j,j])/2 for pos,i in enumerate(s) for j in s[pos+1:]]))
def truth(d):
    n=len(d);return float(np.mean([(sum(d[i,j] for j in range(n) if j!=i)/(n-1)-d[i,i]) for i in range(n)]))
def predict(profile,cohort,d,s):
    assert len(s)==0
    return float(profile['cohorts'][str(cohort)]['mu'])
def allocation(profile,cohort,q,margin=.02):
    p=profile['cohorts'][str(cohort)]
    return 0 if p['eligible'] and q*p['scale']<=margin else 6
def calibrated_interval(profile,cohort,d,s,q):
    if len(s)==6:
        assert np.isfinite(d).all()
        val=truth(d);return val,val,val
    assert len(s)==0
    val=predict(profile,cohort,d,s);r=q*profile['cohorts'][str(cohort)]['scale'];return val,max(-2.,val-r),min(2.,val+r)

def simulation(cfg,domain,row):
    c=cfg['rules'][domain];subjects=c['cohorts'][row['cohort']]
    return HARSimulation(c['common'],row['seed'],subjects) if domain=='brae' else TransferSimulation(c['common'],row['seed'],subjects,c['root_indices'])

def column(sim,state,prepared,omit,domain):
    metrics=[];events=[];hashes={}
    for policy in [domain,'all']:
        keep=[i for i in range(6) if i!=omit]
        branch,rows=sim.apply(state,prepared,keep) if domain=='brae' else sim.apply(state,prepared,'all',keep)
        for r in rows:r.update(policy=policy,omitted=omit,horizon=0)
        events.extend(rows)
        for h in range(1,11):
            ready=sim.prepare(branch)
            if domain=='brae':branch,rows=sim.apply(branch,ready,None if policy==domain else ready['candidates'])
            else:branch,rows=sim.apply(branch,ready,policy)
            values=sim.metrics(branch)
            for r,v in zip(rows,values):
                r.update(policy=policy,omitted=omit,horizon=h);metrics.append(dict(policy=policy,omitted=omit,horizon=h,**v))
            events.extend(rows)
        hashes[policy]=causal.parameter_digest(branch.params)
    f=pd.DataFrame(metrics);d=np.array([f[(f.policy==domain)&(f.client_id==i)].accuracy.mean()-f[(f.policy=='all')&(f.client_id==i)].accuracy.mean() for i in range(6)])
    return d,metrics,events,hashes

def run_trial(cfg,domain,phase,row,profile,q,out):
    out.mkdir(exist_ok=False);start=time.perf_counter();sim=simulation(cfg,domain,row);compress_json(out/'provenance.json.gz',sim.provenance());state=sim.initial.clone();warm=[]
    for r in range(cfg['rules'][domain]['common']['fork_round']-1):
        ready=sim.prepare(state);state,trace=sim.apply(state,ready);warm.append(dict(round=r+1,parameters=causal.parameter_digest(state.params),retained=[int(v['client_id']) for v in trace if v['retained']]))
    warm_seconds=time.perf_counter()-start;compress_json(out/'warmup.json.gz',warm);torch.save(vars(state),out/'fork_state.pt');fork_hash=causal.parameter_digest(state.params);prep_start=time.perf_counter();prepared=sim.prepare(state);common_fork_preparation_seconds=time.perf_counter()-prep_start;d=np.full((6,6),np.nan);order=row['order'];horizons=[];events=[];final={};ledger=[];audit_start=time.perf_counter();k=6 if phase=='calibration' else allocation(profile,row['cohort'],q);observed=order[:k]
    for j in observed:
        t0=time.perf_counter();d[:,j],m,e,f=column(sim,state,prepared,j,domain);horizons.extend(m);events.extend(e);final[str(j)]=f;ledger.append(dict(phase='calibration' if phase=='calibration' else 'audit',omitted=j,branches=2,seconds=time.perf_counter()-t0))
    audit_seconds=time.perf_counter()-audit_start;seal_hash=None;sealed_ns=None
    if phase=='evaluation':
        estimate,lower,upper=calibrated_interval(profile,row['cohort'],d,observed,q);decision=dict(domain=domain,phase=phase,trial_id=row['trial_id'],seed=row['seed'],cohort=row['cohort'],order=order,queried_columns=observed,k=k,branches=2*k,fallback=k==6,q=q,estimate=estimate,lower=lower,upper=upper,halfwidth=(upper-lower)/2,audit_seconds=audit_seconds,output_mode='forecast' if k==0 else 'exact',forecast_type='metadata-only known-cohort prediction, not measurement; fresh-query tolerance guarantee',sealed_ns=time.time_ns());save_json(out/'sealed_audit.json',decision);seal_hash=hash_file(out/'sealed_audit.json');sealed_ns=decision['sealed_ns']
    oracle_begin_ns=time.time_ns();oracle_start=time.perf_counter()
    for j in order[k:]:
        t0=time.perf_counter();d[:,j],m,e,f=column(sim,state,prepared,j,domain);horizons.extend(m);events.extend(e);final[str(j)]=f;ledger.append(dict(phase='oracle',omitted=j,branches=2,seconds=time.perf_counter()-t0))
    oracle_seconds=time.perf_counter()-oracle_start;assert np.isfinite(d).all() and causal.parameter_digest(state.params)==fork_hash
    g=truth(d);stratum=profile['cohorts'][str(row['cohort'])];raw_prior_error=abs(g-stratum['mu']);score=raw_prior_error/stratum['scale'] if stratum['eligible'] else 0.;np.save(out/'paired_accuracy_difference.npy',d);pd.DataFrame(horizons).to_csv(out/'outcomes.csv.gz',index=False,compression={'method':'gzip','mtime':0});pd.DataFrame(events).to_csv(out/'events.csv.gz',index=False,compression={'method':'gzip','mtime':0});save_json(out/'ledger.json',ledger);save_json(out/'final_hashes.json',final);save_json(out/'minibatch_plan_hashes.json',sim.minibatch_plan_hashes)
    result=dict(domain=domain,phase=phase,**row,status='complete',G=g,simultaneous_score=score,raw_prior_error=raw_prior_error,eligible_forecast_stratum=bool(stratum['eligible']),warmup_seconds=warm_seconds,common_fork_preparation_seconds=common_fork_preparation_seconds,audit_seconds=audit_seconds,oracle_completion_seconds=oracle_seconds,wall_seconds=time.perf_counter()-start,operational_branches=12 if phase=='calibration' else 2*k,total_reference_branches=12,oracle_branches=2*(6-k),fork_hash=fork_hash)
    if phase=='evaluation':
        assert hash_file(out/'sealed_audit.json')==seal_hash and oracle_begin_ns>=sealed_ns;result.update(covered=lower-1e-12<=g<=upper+1e-12,error=estimate-g,halfwidth=(upper-lower)/2,k=k,fallback=k==6,sealed_sha256=seal_hash,oracle_begin_ns=oracle_begin_ns)
    save_json(out/'result.json',result);return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--domain',choices=['brae','fltrust'],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();cfg=json.loads(a.config.read_text());profile=json.loads((ROOT/cfg['profile']).read_text())[a.domain];assert hash_file(ROOT/cfg['profile'])==cfg['profile_sha256'];a.out.mkdir(exist_ok=False);torch.set_num_threads(cfg['torch_threads']);start=time.perf_counter();sources=[Path(__file__),ROOT/'experiments/pilot/har_utility.py',ROOT/'experiments/pilot/fltrust_transfer.py',ROOT/'experiments/pilot/causal.py',ROOT/'experiments/pilot/architecture_sensitivity.py',ROOT/'asfl_iot/models.py',ROOT/'asfl_iot/brae.py',ROOT/'asfl_iot/federated.py'];snap=a.out/'source_snapshot';snap.mkdir();hashes={}
    for source in sources:
        key=str(source.relative_to(ROOT));hashes[key]=hash_file(source);dest=snap/key;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(source,dest)
    shutil.copy2(a.config,a.out/'config.json');shutil.copy2(ROOT/cfg['profile'],a.out/'profile.json');manifest=dict(status='running',domain=a.domain,command=[sys.executable,*sys.argv],config_sha256=hash_file(a.config),source_hashes=hashes,platform=platform.platform(),python=sys.version,packages={p:importlib.metadata.version(p) for p in ['torch','numpy','pandas','scipy']},torch_threads=cfg['torch_threads'],training_protocol='Declared2-thread fresh-query variant of frozen CNN/gradient rules; no accepted-source change',output_directory=str(a.out));(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2));results=[];q=None
    try:
        for phase in ['calibration','evaluation']:
            for row in cfg['queries'][a.domain][phase]:
                result=run_trial(cfg,a.domain,phase,row,profile,q,a.out/row['trial_id']);results.append(result);pd.DataFrame(results).to_csv(a.out/'summary.csv',index=False)
                with open(a.out/'progress.jsonl','a') as f: f.write(json.dumps(result)+'\n');f.flush();os.fsync(f.fileno())
                print(json.dumps(result),flush=True)
            if phase=='calibration':
                q=max(r['simultaneous_score'] for r in results);cal=dict(q=q,records=len(results),minimum_future_query_coverage=.95,calibration_confidence=1-.95**59,marginal_coverage_lower=59/60,scope='IID future query distribution conditional on fixed model/data/cohorts; not per-case uniform coverage',budgets_by_cohort=[allocation(profile,c,q) for c in range(4)]);cal['expected_branch_saving']=1-float(np.mean(cal['budgets_by_cohort']))/6;save_json(a.out/'calibration.json',cal)
        manifest.update(status='complete',exit_code=0,cases=len(results),q=q)
    except BaseException:
        manifest.update(status='failed',exit_code=1);(a.out/'failure.txt').write_text(traceback.format_exc());raise
    finally:
        manifest['wall_seconds']=time.perf_counter()-start;(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
