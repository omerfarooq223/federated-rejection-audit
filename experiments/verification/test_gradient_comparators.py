import numpy as np
import torch
from experiments.pilot.gradient_comparators import centered_clip,coordinate_median,bucket_median,pack,unpack,attack


def test_clipping_hand_case_and_translation():
    x=torch.tensor([[0.,0.],[100.,0.]])
    assert torch.equal(centered_clip(x,torch.zeros(2),2.),torch.tensor([1.,0.]))
    assert torch.equal(centered_clip(x,torch.zeros(2),float('inf')),x.mean(dim=0))
    shift=torch.tensor([2.,3.]);assert torch.equal(centered_clip(x+shift,shift,2.),torch.tensor([1.,0.])+shift)


def test_buckets_and_even_median():
    x=torch.tensor([[0.],[2.],[4.],[6.],[8.],[10.]])
    assert coordinate_median(x).item()==5
    assert bucket_median(x,np.arange(6),1).item()==5
    assert bucket_median(x,np.array([0,5,1,4,2,3]),2).item()==5


def test_normalized_momentum_equivalence():
    m=0.;u=0.;x=1.;y=1.
    for g in [2.,-3.,4.]:
        m=.9*m+.1*g;u=.9*u+g;x-=.1*m;y-=.01*u
        assert np.isclose(x,y)


def test_parameters_and_attack():
    p={'a':torch.arange(6.).reshape(2,3),'b':torch.ones(2)};q=unpack(pack(p),p)
    assert all(torch.equal(p[k],q[k]) for k in p)
    x=torch.tensor([[1.,2.],[3.,4.],[99.,99.]])
    a=attack(x,2,10.);assert torch.equal(a[2],torch.tensor([-20.,-30.])) and torch.equal(a[:2],x[:2])
