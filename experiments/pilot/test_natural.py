import json
from pathlib import Path
import numpy as np
import torch
from experiments.pilot.natural import FSDDSimulation,audio_features


def test_natural_speaker_split_quota_and_group_definition():
    cfg=json.loads(Path('experiments/configs/natural_fsdd_v1.json').read_text());sim=FSDDSimulation(cfg,101,'uniform');p=sim.provenance()
    assert len(sim.y)==2700 and len(sim.ytest)==300
    assert not set(p['train_files'])&set(p['test_files'])
    assert len(set(np.concatenate(sim.parts)))==600 and sim.test_mask.sum()==50
    assert len(sim.client_speakers)==6 and len(set(sim.client_speakers))==6
    for idx,speaker in zip(sim.parts,sim.client_speakers):
        assert len(idx)==100 and np.array_equal(np.bincount(sim.y[idx]),np.full(10,10))
        assert all(Path(p['train_files'][i]).stem.split('_')[1]==speaker for i in idx)
    assert np.allclose(sim.X.mean(axis=0),0,atol=1e-5)
    assert p['training_centroid_distances'][p['minority_speaker']]==max(p['training_centroid_distances'].values())
    assert all(int(Path(f).stem.split('_')[2])<=4 for f in p['test_files'])
    assert all(int(Path(f).stem.split('_')[2])>=5 for f in p['train_files'])


def test_audio_features_and_natural_sham_rng():
    f=audio_features(np.zeros(80,dtype=np.int16),8000);assert f.shape==(64,) and np.isfinite(f).all()
    cfg=json.loads(Path('experiments/configs/natural_fsdd_v1.json').read_text());sim=FSDDSimulation(cfg,101,'uniform');rng=torch.get_rng_state().clone()
    a=sim.prepare(sim.initial.clone());b=sim.prepare(sim.initial.clone())
    assert torch.equal(rng,torch.get_rng_state())
    assert all(torch.equal(x[k],y[k]) for x,y in zip(a['params'],b['params']) for k in x)
    s,_=sim.apply(sim.initial,a);assert np.isfinite(sim.evaluate(s)['accuracy'])
