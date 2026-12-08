"""Repeatable complete-source/derived-array identity audit; no training/writes to data."""
import argparse,hashlib,io,json,zipfile
from pathlib import Path
import numpy as np

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False)
root=Path('data/uci_har');outer=zipfile.ZipFile(root/'source_official_v6.zip');assert outer.testzip() is None;payload=outer.read('UCI HAR Dataset.zip');assert payload==(root/'official_inner_v6.zip').read_bytes();official=zipfile.ZipFile(io.BytesIO(payload));mirror=zipfile.ZipFile(root/'course_mirror.zip');assert official.testzip() is None and mirror.testzip() is None
rows=[];required=[];different=[]
for name in mirror.namelist():
    if name.endswith('/'):continue
    x=official.read(name);y=mirror.read(name);same=x==y;rows.append(dict(name=name,official_sha256=hashlib.sha256(x).hexdigest(),mirror_sha256=hashlib.sha256(y).hexdigest(),bytes_exact=same))
    if not same:different.append(name)
    if '/Inertial Signals/' in name or '/subject_' in name or '/y_' in name:required.append(same)
assert len(required)==22 and all(required) and different==['UCI HAR Dataset/README.txt']
old=root/'signals_v1';new=root/'signals_official_rebuild_v1';left=np.load(old/'signals.npz');right=np.load(new/'signals.npz');assert set(left.files)==set(right.files);arrays={k:bool(np.array_equal(left[k],right[k])) for k in left.files};assert len(arrays)==8 and all(arrays.values())
for folder in [old,new]:
    manifest=json.loads((folder/'manifest.json').read_text());assert digest(folder/'signals.npz')==manifest['signals_sha256'] and digest(Path('experiments/pilot/har_external.py'))==manifest['builder_sha256']
for name in ['windows.csv','participant_activity_counts.csv','overlap_quarantine.csv']:assert (old/name).read_bytes()==(new/name).read_bytes()
assert official.read('UCI HAR Dataset/README.txt')==(root/'README.official_prefix.txt').read_bytes()
r=dict(status='pass',official_outer_sha256=digest(root/'source_official_v6.zip'),official_inner_sha256=digest(root/'official_inner_v6.zip'),mirror_sha256=digest(root/'course_mirror.zip'),all_zip_crcs_valid=True,all22scientific_payloads_byte_exact=True,readme_only_difference_retained=True,arrays_bitwise_equal=arrays,split_audit_csvs_byte_equal=True,signals_sha256=digest(old/'signals.npz'),builder_hashes_exact=True,checked_members=rows)
(a.out/'summary.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='checked_members'},indent=2))
