"""Execute the fixed exploratory grid. All outputs go to a new directory."""
import argparse
import hashlib
import importlib.metadata
import itertools
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from experiments.pilot.causal import Simulation,run_scenario
import pandas as pd
import torch


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',type=Path,default=ROOT/'experiments/configs/pilot_v1.json');p.add_argument('--out',type=Path,required=True);p.add_argument('--device',default='cpu');args=p.parse_args()
    cfg=json.loads(args.config.read_text());args.out.mkdir(parents=True,exist_ok=False)
    import shutil
    head=subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,text=True,capture_output=True).stdout.strip() if shutil.which('git') else ''
    manifest=dict(status='running',command=[sys.executable,*sys.argv],python=sys.version,platform=platform.platform(),device=args.device,
        baseline_sha='98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563',
        research_head=head or None,
        config=cfg,config_sha256=hashlib.sha256(args.config.read_bytes()).hexdigest(),
        packages={k:importlib.metadata.version(k) for k in ['torch','numpy','pandas','scikit-learn','scipy']},
        source_hashes={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((ROOT/'experiments/pilot').glob('*.py'))})
    import shutil
    snapshot=args.out/'source_snapshot';snapshot.mkdir()
    for filename in manifest['source_hashes']:shutil.copy2(ROOT/filename,snapshot/Path(filename).name)
    (args.out/'manifest.json').write_text(json.dumps(manifest,indent=2));start=time.perf_counter();results=[]
    grid=list(itertools.product(cfg['seeds'],cfg['minority_clients'],cfg['weight_modes'],cfg['byzantine_fractions'],cfg['packet_loss'],cfg.get('minority_label_fractions',[1.])))
    try:
        for index,(seed,minority,weight,byz,loss,label_fraction) in enumerate(grid):
            name=f'seed{seed}_minority{minority}_{weight}_byz{byz:g}_loss{loss:g}_labels{label_fraction:g}'
            scenario_cfg=dict(cfg,minority_label_fraction=label_fraction)
            sim=Simulation(scenario_cfg,seed,minority,weight,byz,loss,args.device)
            result=run_scenario(sim,args.out/name)
            result.update(scenario=name,seed=seed,minority_clients=minority,weight_mode=weight,byz_frac=byz,packet_loss=loss,minority_label_fraction=label_fraction)
            results.append(result);pd.DataFrame(results).to_csv(args.out/'scenario_summary.csv',index=False)
            print(f'[{index+1}/{len(grid)}] {name}: {result["status"]}; include terminal={result.get("delta_include_primary")}; swap terminal={result.get("delta_swap_primary")}',flush=True)
        manifest['status']='complete';manifest['exit_code']=0
    except BaseException:
        manifest['status']='failed';manifest['exit_code']=1;raise
    finally:
        manifest['wall_seconds']=time.perf_counter()-start;(args.out/'manifest.json').write_text(json.dumps(manifest,indent=2))
        print(f'Elapsed {manifest["wall_seconds"]:.2f}s',flush=True)


if __name__=='__main__':main()
