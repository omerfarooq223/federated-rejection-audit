import pytest
import torch
from experiments.pilot.compare_operators import aggregate


def test_known_coordinate_operators():
    params=[{'x':torch.tensor([float(i),float(9-i)])} for i in range(10)]
    for rule in ['mean','median','trimmed_mean']:
        assert torch.allclose(aggregate(params,rule)['x'],torch.tensor([4.5,4.5]))
    contaminated=[{'x':torch.tensor([float(i)])} for i in [0,1,2,3,100]]
    assert aggregate(contaminated,'mean')['x'].item()>20
    assert aggregate(contaminated,'median')['x'].item()==2
    assert aggregate(contaminated,'trimmed_mean')['x'].item()==2
    with pytest.raises(ValueError):aggregate(contaminated,'trimmed_mean',.5)


def test_translation_and_permutation_invariance():
    params=[{'x':torch.tensor([float(i),float(i*i)])} for i in [1,2,3,9,100]]
    before=[p['x'].clone() for p in params]
    for rule in ['mean','median','trimmed_mean']:
        a=aggregate(params,rule)['x']
        b=aggregate([{'x':p['x']+7} for p in reversed(params)],rule)['x']
        assert torch.allclose(a+7,b)
    assert all(torch.equal(p['x'],q) for p,q in zip(params,before))
