"""Natural FSDD speaker clients with the source's utterance-disjoint split.

This is an audio benchmark, not a wearable-IoT deployment or unseen-speaker test.
"""
import hashlib
import io
import json
from pathlib import Path
import zipfile
import numpy as np
from scipy.io import wavfile
from sklearn.preprocessing import StandardScaler
import torch
from asfl_iot.models import SmallMLP,get_params,set_params
from asfl_iot.metrics import evaluate_model
from experiments.pilot.causal import Simulation,State,digest_arrays

ROOT=Path(__file__).resolve().parents[2]


def audio_features(wave,sample_rate):
    if sample_rate!=8000 or wave.ndim!=1:raise ValueError('Expected mono 8 kHz waveform')
    x=wave.astype(np.float64);x=x/max(np.max(np.abs(x)),1.)
    if len(x)<200:x=np.pad(x,(0,200-len(x)))
    frames=np.lib.stride_tricks.sliding_window_view(x,200)[::80]*np.hamming(200)
    power=np.abs(np.fft.rfft(frames,n=256))**2/256
    hz=700*(10**(np.linspace(0,2595*np.log10(1+4000/700),34)/2595)-1)
    freq=np.fft.rfftfreq(256,1/8000);filters=[]
    for a,b,c in zip(hz[:-2],hz[1:-1],hz[2:]):
        filters.append(np.maximum(0,np.minimum((freq-a)/(b-a),(c-freq)/(c-b))))
    logmel=np.log(np.maximum(power@np.array(filters).T,1e-10))
    return np.concatenate([logmel.mean(axis=0),logmel.std(axis=0)]).astype(np.float32)


def build_cache(source,output):
    if output.exists():raise FileExistsError(output)
    rows=[];features=[];labels=[];speakers=[];indices=[];hashes=[]
    with zipfile.ZipFile(source) as z:
        assert z.testzip() is None
        files=sorted(n for n in z.namelist() if '/recordings/' in n and n.endswith('.wav'))
        for name in files:
            digit,speaker,index=Path(name).stem.split('_');raw=z.read(name)
            rate,wave=wavfile.read(io.BytesIO(raw));features.append(audio_features(wave,rate));labels.append(int(digit));speakers.append(speaker);indices.append(int(index));rows.append(name);hashes.append(hashlib.sha256(raw).hexdigest())
        commit=z.comment.decode()
    assert len(files)==3000 and len(set(speakers))==6
    for speaker in set(speakers):
        subset=[(y,i) for s,y,i in zip(speakers,labels,indices) if s==speaker]
        assert set(subset)=={(y,i) for y in range(10) for i in range(50)} and len(subset)==500
    output.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(output,X=np.array(features),y=np.array(labels),speakers=np.array(speakers),recording_index=np.array(indices),files=np.array(rows))
    output.with_suffix('.json').write_text(json.dumps(dict(source_zip_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),source_commit=commit,feature_sha256=hashlib.sha256(output.read_bytes()).hexdigest(),extractor_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),files=rows,wave_sha256=hashes,split='recording index 0..4 test; 5..49 training, per official FSDD README',features='32 log-mel means + 32 log-mel standard deviations, 25ms windows, 10ms hop, 256 FFT, per-utterance peak normalization'),indent=2))


class FSDDSimulation(Simulation):
    def __init__(self,cfg,seed,weight_mode):
        self.cfg=cfg;self.seed=seed;self.minority_clients=1;self.weight_mode=weight_mode;self.packet_loss=0.;self.device='cpu'
        self.n=6;self.input_dim=64;self.num_classes=10;self.rounds=cfg['trigger_last_round']+cfg['horizon'];self.byz=set()
        cache=ROOT/cfg['feature_cache'];meta=json.loads(cache.with_suffix('.json').read_text())
        assert hashlib.sha256(cache.read_bytes()).hexdigest()==meta['feature_sha256']
        d=np.load(cache,allow_pickle=False);train=np.where(d['recording_index']>=5)[0];test=np.where(d['recording_index']<=4)[0]
        self.train_indices=train;self.test_indices=test;scaler=StandardScaler().fit(d['X'][train])
        self.X=scaler.transform(d['X'][train]).astype(np.float32);self.y=d['y'][train].astype(np.int64)
        self.Xtest=scaler.transform(d['X'][test]).astype(np.float32);self.ytest=d['y'][test].astype(np.int64)
        ids=sorted(set(d['speakers'].tolist()));centroids={s:self.X[d['speakers'][train]==s].mean(axis=0) for s in ids};fleet=self.X.mean(axis=0)
        distances={s:float(np.linalg.norm(v-fleet)) for s,v in centroids.items()};minority=min(ids,key=lambda s:(-distances[s],s))
        self.client_speakers=[minority]+[s for s in ids if s!=minority];self.test_mask=d['speakers'][test]==minority
        rng=np.random.default_rng(np.random.SeedSequence([seed,101]));self.parts=[]
        for speaker in self.client_speakers:
            part=[]
            for label in range(10):
                pool=np.where((d['speakers'][train]==speaker)&(self.y==label))[0];part.extend(rng.choice(pool,10,replace=False).tolist())
            self.parts.append(np.array(part))
        self.available=np.ones((self.rounds,self.n),dtype=bool)
        self.trust=np.clip(rng.normal(.72,.08,(self.rounds,self.n)),0,1);self.anomaly=rng.beta(1.2,10.,(self.rounds,self.n))*.35
        self.extra=dict(dataset='FSDD',source_commit=meta['source_commit'],source_zip_sha256=meta['source_zip_sha256'],feature_cache_sha256=meta['feature_sha256'],client_speakers=self.client_speakers,minority_speaker=minority,training_centroid_distances=distances,minority_rule='largest standardized training centroid distance to fleet centroid; lexicographic tie-break; no model/test outcomes',minority_utility_definition='Accuracy on 50 held-out utterances of the designated speaker, all ten labels',train_files=d['files'][train].tolist(),test_files=d['files'][test].tolist(),scaler_mean=scaler.mean_.tolist(),scaler_scale=scaler.scale_.tolist(),evaluation_limit='Known-speaker held-out utterances; not subject-disjoint or deployment validation')
        with self.rng_scope(0,999):self.initial=State(get_params(SmallMLP(64,10,hidden=cfg['hidden'])),np.zeros(self.n))

    def provenance(self):
        return dict(super().provenance(),**self.extra)

    def evaluate(self,state):
        with self.rng_scope(state.round+1000,999):
            model=SmallMLP(64,10,hidden=self.cfg['hidden']);set_params(model,state.params)
            all_metrics=evaluate_model(model,self.Xtest,self.ytest,device='cpu')
            minority=evaluate_model(model,self.Xtest[self.test_mask],self.ytest[self.test_mask],device='cpu')
            majority=evaluate_model(model,self.Xtest[~self.test_mask],self.ytest[~self.test_mask],device='cpu')
        return dict(accuracy=all_metrics['accuracy'],macro_f1=all_metrics['macro_f1'],minority_accuracy=minority['accuracy'],majority_accuracy=majority['accuracy'])
