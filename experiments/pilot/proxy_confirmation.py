"""Fresh fixed-size replication of rejection/utility counterexamples.
Reuses the exhaustive 12-continuation routine only; its internal calibration
phase means full reference computation. There is no statistical calibration,
forecasting, learned profile, mitigation or policy selection in this study.
"""
from pathlib import Path
import argparse,hashlib,json,os,platform,shutil,sys,time,traceback,importlib.metadata
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import torch
from experiments.pilot.triage_audit import run_trial

def main():
 p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--domain',choices=['brae','fltrust'],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();cfg=json.loads(a.config.read_text());a.out.mkdir(exist_ok=False);torch.set_num_threads(2);start=time.perf_counter();snap=a.out/'source_snapshot';snap.mkdir();hashes={}
 for name in cfg['source_files']:
  f=ROOT/name;hashes[name]=hashlib.sha256(f.read_bytes()).hexdigest();assert hashes[name]==cfg['source_hashes'][name];d=snap/name;d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,d)
 shutil.copy2(a.config,a.out/'config.json');manifest=dict(status='running',domain=a.domain,command=[sys.executable,*sys.argv],source_hashes=hashes,config_sha256=hashlib.sha256(a.config.read_bytes()).hexdigest(),platform=platform.platform(),python=sys.version,packages={x:importlib.metadata.version(x) for x in ['torch','numpy','pandas','scipy']},cpu_threads=2,scope='Fresh exhaustive reference replication; internal phase calibration is only an implementation flag for all12 branches, not a calibration sample. No learned profile used.')
 (a.out/'manifest.json').write_text(json.dumps(manifest,indent=2));dummy={'cohorts':{str(i):dict(mu=0.,scale=1.,eligible=False) for i in range(4)}};completed=[]
 try:
  for row in cfg['queries'][a.domain]:
   result=run_trial(cfg,a.domain,'calibration',row,dummy,None,a.out/row['trial_id']);completed.append(result);print(json.dumps(result),flush=True)
   with (a.out/'progress.jsonl').open('a') as f:f.write(json.dumps(result)+'\n');f.flush();os.fsync(f.fileno())
  manifest.update(status='complete',cases=len(completed),wall_seconds=time.perf_counter()-start,exit_code=0)
 except BaseException:
  manifest.update(status='failed',cases=len(completed),exit_code=1);(a.out/'failure.txt').write_text(traceback.format_exc());raise
 finally:(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
