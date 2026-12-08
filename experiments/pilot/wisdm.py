"""Audited WISDM laboratory smartphone data; explicit time-blocked windows."""
import argparse,hashlib,json,tarfile,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from asfl_iot.models import SmallMLP,get_params
from experiments.pilot.causal import Simulation,State,digest_arrays

LABELS=['Downstairs','Jogging','Sitting','Standing','Upstairs','Walking']


def feature_window(x):
    mag=np.linalg.norm(x,axis=1)
    return np.concatenate([x.mean(0),x.std(0),x.min(0),x.max(0),np.median(x,axis=0),np.sqrt((x*x).mean(0)),[mag.mean(),mag.std()]]).astype(np.float32)


def build(source,out):
    out.mkdir(exist_ok=False)
    with tarfile.open(source,'r:gz') as t:
        names=t.getnames();name=next(n for n in names if n.endswith('_raw.txt'));raw=t.extractfile(name).read();readme=t.extractfile('WISDM_ar_v1.1/readme.txt').read()
    (out/'README.source.txt').write_bytes(readme);records=[];bad=[]
    for ordinal,chunk in enumerate(raw.decode().split(';')):
        chunk=chunk.strip()
        if not chunk:continue
        f=[v.strip() for v in chunk.split(',')]
        try:
            if len(f)!=6:raise ValueError('field_count')
            uid=int(f[0]);label=LABELS.index(f[1]);stamp=int(f[2]);xyz=np.array(list(map(float,f[3:])))
            if not 1<=uid<=36:raise ValueError('subject_id')
            if stamp<=0:raise ValueError('nonpositive_timestamp')
            if not np.isfinite(xyz).all():raise ValueError('nonfinite')
            records.append((ordinal,uid,label,stamp,*xyz))
        except (ValueError,OverflowError) as e:bad.append(dict(ordinal=ordinal,reason=str(e),sha256=hashlib.sha256(chunk.encode()).hexdigest()))
    f=pd.DataFrame(records,columns=['ordinal','uid','label','timestamp','x','y','z']);dup=f.duplicated(['uid','timestamp'],keep=False);duplicate_records=int(dup.sum());f=f[~dup].copy()
    # Split participant/activity timelines before constructing any windows.
    f['split']='gap'
    for _,g in f.groupby(['uid','label'],sort=False):
        idx=g.index.to_numpy();n=len(idx);a=int(.6*n);b=int(.8*n)
        for label,left,right in [('train',0,a),('validation',a+100,b),('test',b+100,n)]:f.loc[idx[left:right],'split']=label
    # Never join a source discontinuity, participant, activity, or split boundary.
    start=(f.uid!=f.uid.shift())|(f.label!=f.label.shift())|(f.split!=f.split.shift())|(f.ordinal-f.ordinal.shift()!=1)|(f.timestamp<=f.timestamp.shift())|(f.timestamp-f.timestamp.shift()>1_000_000_000)
    f['segment']=start.cumsum();windows=[];features=[];seen=set();duplicates=[];split_raw={k:set() for k in ['train','validation','test']};segment_rows=[]
    for seg,g in f.groupby('segment',sort=False):
        n=len(g);split=g['split'].iloc[0];segment_rows.append(dict(segment=int(seg),uid=int(g.uid.iloc[0]),label=int(g.label.iloc[0]),samples=n,split=split))
        if split=='gap':continue
        for j in range(0,n-99,100):
            w=g.iloc[j:j+100];x=w[['x','y','z']].to_numpy(dtype=np.float64);sha=hashlib.sha256(x.tobytes()).hexdigest()
            if sha in seen:duplicates.append(dict(segment=int(seg),start=j,split=split,sha256=sha));continue
            seen.add(sha);features.append(feature_window(x));ids=set(w.ordinal.tolist());split_raw[split].update(ids)
            windows.append(dict(uid=int(w.uid.iloc[0]),label=int(w.label.iloc[0]),split=split,segment=int(seg),first_record=int(w.ordinal.iloc[0]),last_record=int(w.ordinal.iloc[-1]),first_timestamp=int(w.timestamp.iloc[0]),last_timestamp=int(w.timestamp.iloc[-1]),wave_sha256=sha))
    assert all(not split_raw[a]&split_raw[b] for a,b in [('train','test'),('train','validation'),('test','validation')])
    w=pd.DataFrame(windows);w.to_csv(out/'windows.csv',index=False);pd.DataFrame(bad).to_csv(out/'quarantined_records.csv',index=False);pd.DataFrame(duplicates).to_csv(out/'duplicate_windows_removed.csv',index=False);pd.DataFrame(segment_rows).to_csv(out/'segments.csv',index=False)
    counts=pd.crosstab(w.uid,w.split);eligible=counts.index[(counts.train>=64)&(counts.validation>=6)&(counts.test>=12)].tolist();counts.to_csv(out/'participant_counts.csv')
    np.savez_compressed(out/'features.npz',X=np.array(features),y=w.label.to_numpy(dtype=np.int64),uid=w.uid.to_numpy(dtype=np.int64),split=w.split.to_numpy(dtype='U10'),wave_sha256=w.wave_sha256.to_numpy(dtype='U64'))
    source_sha=hashlib.sha256(source.read_bytes()).hexdigest();meta=dict(source_url='https://www.cis.fordham.edu/wisdm/includes/datasets/latest/WISDM_ar_latest.tar.gz',source_sha256=source_sha,raw_sha256=hashlib.sha256(raw).hexdigest(),feature_sha256=hashlib.sha256((out/'features.npz').read_bytes()).hexdigest(),builder_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),raw_valid_before_duplicate_quarantine=len(records),malformed_or_nonpositive_records=len(bad),duplicate_timestamp_records_removed=duplicate_records,segments=len(segment_rows),windows=len(w),duplicate_windows_removed=len(duplicates),raw_split_intersections=0,window_hashes_unique=bool(w.wave_sha256.is_unique),labels=LABELS,observed_subjects=sorted(map(int,w.uid.unique())),eligible_subjects=list(map(int,eligible)),eligibility='At least64train/6validation/12test windows, fixed before model outcomes',features='20 mean/std/min/max/median/RMS peraxis plus magnitude mean/std;100sample windows; no scaling yet',split='Within each participant/activity timeline:60/20/20 valid-record chronology with100sample boundary gaps; windowing then restricted to continuous source/time/split segments',deduplication='Retain first encountered exact acceleration-window hash; quarantine later duplicates regardless of split',scope='Controlled laboratory smartphone data, known-participant time blocks; no population/deployment guarantee',notices='Source README retained; cite Kwapisz etal2010 as requested; no new open-license claim')
    (out/'manifest.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta,indent=2))
    assert meta['window_hashes_unique'] and len(eligible)>=6


class WISDMSimulation(Simulation):
    def __init__(self,cfg,seed):
        self.cfg=cfg;self.seed=seed;self.minority_clients=1;self.weight_mode='uniform';self.packet_loss=0.;self.device='cpu';self.n=6;self.input_dim=20;self.num_classes=6;self.rounds=cfg['trigger_last_round']+cfg['horizon'];self.byz=set()
        cache=ROOT/cfg['feature_cache'];meta=json.loads((cache.parent/'manifest.json').read_text());assert hashlib.sha256(cache.read_bytes()).hexdigest()==meta['feature_sha256']
        d=np.load(cache,allow_pickle=False);rng=np.random.default_rng(np.random.SeedSequence([seed,101]));cohort=sorted(map(int,rng.choice(meta['eligible_subjects'],6,replace=False)))
        tr=np.where(np.isin(d['uid'],cohort)&(d['split']=='train'))[0];te=np.where(np.isin(d['uid'],cohort)&(d['split']=='test'))[0]
        scaler=StandardScaler().fit(d['X'][tr]);self.X=scaler.transform(d['X'][tr]).astype(np.float32);self.y=d['y'][tr];self.Xtest=scaler.transform(d['X'][te]).astype(np.float32);self.ytest=d['y'][te]
        self.train_indices=tr;self.test_indices=te;distances={i:float(np.linalg.norm(self.X[d['uid'][tr]==i].mean(0)-self.X.mean(0))) for i in cohort};focal=min(cohort,key=lambda i:(-distances[i],i));self.client_subjects=[focal]+[i for i in cohort if i!=focal]
        self.parts=[rng.choice(np.where(d['uid'][tr]==i)[0],64,replace=False) for i in self.client_subjects];self.test_client_ids=np.array([self.client_subjects.index(int(i)) for i in d['uid'][te]]);self.test_mask=self.test_client_ids==0
        self.available=np.ones((self.rounds,self.n),dtype=bool);self.trust=np.full((self.rounds,self.n),.72);self.anomaly=np.zeros((self.rounds,self.n))
        self.extra=dict(dataset='WISDM_ar_v1.1',source_sha256=meta['source_sha256'],feature_sha256=meta['feature_sha256'],client_subjects=self.client_subjects,centroid_distances=distances,scaler_mean=scaler.mean_.tolist(),scaler_scale=scaler.scale_.tolist(),train_wave_hashes=d['wave_sha256'][tr].tolist(),test_wave_hashes=d['wave_sha256'][te].tolist(),client_label_counts=[np.bincount(self.y[p],minlength=6).tolist() for p in self.parts],test_client_counts=np.bincount(self.test_client_ids,minlength=6).tolist(),validation_used=False)
        with self.rng_scope(0,999):self.initial=State(get_params(SmallMLP(20,6,hidden=cfg['hidden'])),np.zeros(6))

    def provenance(self):return dict(super().provenance(),**self.extra)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();build(a.source,a.out)
