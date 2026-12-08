"""Replay the canonical reference from an explicitly recovered source tree."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def main():
    p=argparse.ArgumentParser();p.add_argument('--source-root',type=Path,required=True);p.add_argument('--config',type=Path,required=True);p.add_argument('--reference',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    sys.path.insert(0,str(args.source_root.resolve()))
    import numpy as np
    import pandas as pd
    import torch
    import asfl_iot.federated as source
    assert Path(source.__file__).resolve().is_relative_to(args.source_root.resolve())
    args.out.mkdir(parents=True,exist_ok=False);cfg=json.loads(args.config.read_text())
    (args.out/'configuration.json').write_text(json.dumps(cfg,indent=2))
    history,state=source.run_federated(**cfg,return_state=True)
    history.to_csv(args.out/'round_history.csv',index=False);torch.save(state['global_params'],args.out/'global_params.pt')
    arrays=dict(zip(['X_train','X_test','y_train','y_test'],state['data'][:4]));np.savez_compressed(args.out/'data.npz',**arrays)
    (args.out/'partitions.json').write_text(json.dumps([list(map(int,p)) for p in state['parts']]))
    old=torch.load(args.reference/'global_params.pt',map_location='cpu',weights_only=True)
    assert old.keys()==state['global_params'].keys()
    assert all(torch.equal(old[k],state['global_params'][k]) for k in old)
    before=pd.read_csv(args.reference/'round_history.csv',float_precision='round_trip').drop(columns='elapsed_sec')
    after=pd.read_csv(args.out/'round_history.csv',float_precision='round_trip').drop(columns='elapsed_sec')
    pd.testing.assert_frame_equal(before,after,check_exact=True)
    saved=np.load(args.reference/'data.npz');assert all(np.array_equal(saved[k],v) for k,v in arrays.items())
    assert json.loads((args.reference/'partitions.json').read_text())==json.loads((args.out/'partitions.json').read_text())
    result=dict(status='pass',source_root=str(args.source_root.resolve()),source_module=str(Path(source.__file__).resolve()),bitwise_parameters=True,all_history_rows_exact_excluding_timing=True,loaded_data_exact=True,partitions_exact=True,accuracy=float(history.iloc[-1].accuracy),macro_f1=float(history.iloc[-1].macro_f1),source_sha256=hashlib.sha256(Path(source.__file__).read_bytes()).hexdigest())
    (args.out/'verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

if __name__=='__main__':main()
