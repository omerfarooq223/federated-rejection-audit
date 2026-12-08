"""UCI-HAR mirror acquisition audit and non-overlapping signal splits.

No accepted source is modified. Subject IDs come from source files, not row
order assumptions. Source filters/windowing precede this study; only our
normalization is learned, on training data alone.
"""
import argparse,hashlib,io,json,struct,sys,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
CHANNELS=['total_acc_x','total_acc_y','total_acc_z','body_acc_x','body_acc_y','body_acc_z','body_gyro_x','body_gyro_y','body_gyro_z']
def sha(b):return hashlib.sha256(b).hexdigest()
def build(source,out):
    out.mkdir(exist_ok=False);zs=zipfile.ZipFile(source);assert zs.testzip() is None
    files={n:dict(bytes=zs.getinfo(n).file_size,crc32=f'{zs.getinfo(n).CRC:08x}',sha256=sha(zs.read(n))) for n in zs.namelist() if not n.endswith('/')}
    (out/'README.source.txt').write_bytes(zs.read('UCI HAR Dataset/README.txt'))
    parts=[];labels=[];uids=[];origin=[];indices=[]
    for split,n in [('train',7352),('test',2947)]:
        prefix=f'UCI HAR Dataset/{split}/';y=np.loadtxt(io.BytesIO(zs.read(prefix+f'y_{split}.txt')),dtype=np.int64)-1
        uid=np.loadtxt(io.BytesIO(zs.read(prefix+f'subject_{split}.txt')),dtype=np.int64)
        x=np.stack([np.loadtxt(io.BytesIO(zs.read(prefix+f'Inertial Signals/{c}_{split}.txt')),dtype=np.float32) for c in CHANNELS],axis=1)
        assert x.shape==(n,9,128) and y.shape==uid.shape==(n,) and np.isfinite(x).all()
        parts.append(x);labels.append(y);uids.append(uid);origin.extend([split]*n);indices.extend(range(n))
    assert not set(uids[0])&set(uids[1]);X=np.concatenate(parts);y=np.concatenate(labels);uid=np.concatenate(uids);origin=np.array(origin);indices=np.array(indices)
    assert len(X)==10299 and sorted(set(uid))==list(range(1,31)) and sorted(set(y))==list(range(6))
    # Consume non-overlapping windows in source order within participant/activity.
    # Any shared half-window across ANY retained samples is conservatively removed.
    halves=np.array([[sha(np.ascontiguousarray(x[:,j:j+64]).tobytes()) for j in [0,64]] for x in X]);seen=set();keep=[];removed=[]
    for person in sorted(set(uid)):
        for activity in range(6):
            ids=np.where((uid==person)&(y==activity))[0]
            for idx in ids:
                a,b=halves[idx]
                if a in seen or b in seen:removed.append(dict(source_index=int(idx),reason='shared_half_window'));continue
                seen.update([a,b]);keep.append(idx)
    keep=np.array(sorted(keep));splits=np.full(len(X),'discard',dtype='U10')
    for person in sorted(set(uid)):
        for activity in range(6):
            ids=keep[(uid[keep]==person)&(y[keep]==activity)];n=len(ids);a=int(.6*n);b=int(.8*n)
            splits[ids[:a]]='train';splits[ids[a+1:b]]='validation';splits[ids[b+1:]]='test'
    selected=np.where(splits!='discard')[0];wave=np.array([sha(np.ascontiguousarray(X[i]).tobytes()) for i in selected])
    assert len(set(wave))==len(wave)
    ids_by_split={s:set(halves[selected[splits[selected]==s]].ravel()) for s in ['train','validation','test']}
    assert all(not ids_by_split[a]&ids_by_split[b] for a,b in [('train','validation'),('train','test'),('validation','test')])
    table=pd.DataFrame(dict(source_index=selected,source_row=indices[selected],source_split=origin[selected],uid=uid[selected],y=y[selected],split=splits[selected],wave_sha256=wave,first_half_sha256=halves[selected,0],last_half_sha256=halves[selected,1]));table.to_csv(out/'windows.csv',index=False)
    counts=table.groupby(['uid','y','split']).size().unstack(fill_value=0);counts.to_csv(out/'participant_activity_counts.csv');pd.DataFrame(removed).to_csv(out/'overlap_quarantine.csv',index=False)
    np.savez_compressed(out/'signals.npz',X=X[selected],y=y[selected],uid=uid[selected],split=splits[selected],source_index=selected,source_split=origin[selected],half_sha256=halves[selected],wave_sha256=wave)
    meta=dict(status='validated_structure',dataset='UCI-HAR_v1.0',source_url='https://d396qusza40orc.cloudfront.net/getdata%2Fprojectfiles%2FUCI%20HAR%20Dataset.zip',publisher_url='https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones',doi='10.24432/C54S4K',source_sha256=sha(source.read_bytes()),signals_sha256=sha((out/'signals.npz').read_bytes()),builder_sha256=sha(Path(__file__).read_bytes()),archive_files=files,original_windows=len(X),subjects=sorted(map(int,set(uid))),official_train_subjects=sorted(map(int,set(uids[0]))),official_test_subjects=sorted(map(int,set(uids[1]))),retained_windows=len(selected),retained_counts=table['split'].value_counts().to_dict(),quarantined_overlap_windows=len(removed),train_validation_test_half_intersections=0,minimum_per_activity_split={s:int(counts[s].min()) for s in ['train','validation','test']},channels=CHANNELS,split='Source-order within participant/activity60/20/20 after shared-half removal; one retained-window gap at both boundaries',scope='New dataset collection with explicit participant IDs; own-client utility uses known-person disjoint window blocks, not unseen-person forecasting',license='UCI current metadata CC-BY4.0; source2012 README says noncommercial research and requires IWAAL2012 credit; both notices retained; no public redistribution authorized',provenance_qualification='Course CDN mirror CRC validates completely; primary metadata counts/IDs/channels agree; full official byte identity not yet established')
    (out/'manifest.json').write_text(json.dumps(meta,indent=2));print(json.dumps({k:v for k,v in meta.items() if k!='archive_files'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();build(a.source,a.out)
