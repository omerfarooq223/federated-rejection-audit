import hashlib,json,pathlib,sys
import numpy as np
folder=pathlib.Path(sys.argv[1]);data=np.load(folder/'data.npz');report={'arrays':{},'partitions':{}}
for k in data.files:
 v=data[k];report['arrays'][k]={'shape':list(v.shape),'dtype':str(v.dtype),'sha256_c_order':hashlib.sha256(v.tobytes(order='C')).hexdigest()}
parts=json.loads((folder/'partitions.json').read_text());report['partitions']={'sizes':[len(p) for p in parts],'canonical_json_sha256':hashlib.sha256(json.dumps(parts,separators=(',',':')).encode()).hexdigest(),'total':sum(map(len,parts)),'unique':len(set(sum(parts,[])))}
report['labels']={k:{str(c):int(n) for c,n in zip(*np.unique(data[k],return_counts=True))} for k in ['y_train','y_test']}
(folder/'data_manifest.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
