"""One canonical cell from scripts/run_experiments.py:run_byzantine_experiment.
Saves existing return values; no hooks, patches, instrumentation or policy changes.
"""
import hashlib, inspect, json, pathlib, sys
root=pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'ASFL-IoT-Research'))
import torch
from asfl_iot import run_federated, DEFAULT_CONFIG
from asfl_iot.dataset import load_dataset,dirichlet_partition
out=root/'research_docs/evidence/baseline'/(sys.argv[1] if len(sys.argv)>1 else 'brae_seed42');out.mkdir(exist_ok=False)
kwargs=dict(dataset_name='digits',method='brae_sign_flip',seed=42,alpha=0.5,rounds=20,byz_frac=0.3,attack='sign_flip',use_brae=True,device='cpu')
resolved={k:v.default for k,v in inspect.signature(run_federated).parameters.items() if v.default is not inspect.Parameter.empty};resolved.update(kwargs)
manifest=dict(kwargs=kwargs,resolved_arguments=resolved,default_config=DEFAULT_CONFIG,torch_threads=torch.get_num_threads(),torch_interop_threads=torch.get_num_interop_threads(),code_sha='98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563')
(out/'configuration.json').write_text(json.dumps(manifest,indent=2))
df,state=run_federated(**kwargs,return_state=True)
df.to_csv(out/'round_history.csv',index=False);df.tail(1).to_csv(out/'final.csv',index=False)
torch.save(state['global_params'],out/'global_params.pt')
parts=state['parts'];(out/'partitions.json').write_text(json.dumps(parts))
import numpy as np
np.savez_compressed(out/'data.npz',X_train=state['data'][0],X_test=state['data'][1],y_train=state['data'][2],y_test=state['data'][3])
archive=__import__('pandas').read_csv(root/'ASFL-IoT-Research/results/byzantine_results.csv')
match=archive[(archive.seed==42)&(archive.byz_frac==.3)&(archive.method=='brae_sign_flip')]
match.to_csv(out/'archived_match.csv',index=False)
comparison={'reproduced':df.iloc[-1].to_dict(),'archive':match.to_dict('records'),'delta':{k:float(df.iloc[-1][k]-match.iloc[0][k]) for k in ['accuracy','macro_f1','detected','used_clients']}}
(out/'comparison.json').write_text(json.dumps(comparison,indent=2));print(df.to_string(index=False));print(json.dumps(comparison,indent=2))
