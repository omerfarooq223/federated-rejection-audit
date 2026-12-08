import numpy as np
from scipy.stats import binom
from analysis.bernstein_confirmation import bernstein


def test_affine_scaling_and_unbiased_variance():
    x=np.array([0.,.2,.8,1.]);a=bernstein(x,low=0.,high=1.);b=bernstein(4*x-2)
    assert np.isclose(b['halfwidth'],4*a['halfwidth'])
    pair=sum((u-v)**2 for i,u in enumerate(x) for v in x[i+1:])/(len(x)*(len(x)-1))
    assert np.isclose(pair,a['sample_variance']) and np.isclose(b['mean'],4*a['mean']-2)


def test_zero_variance_not_zero_uncertainty():
    x=bernstein(np.zeros(512));assert x['halfwidth']>0 and x['lower']<0<x['upper']
    assert np.isclose(x['halfwidth'],28*np.log(160)/(3*511))


def test_finite_binomial_coverage_grid():
    n=64
    for p in [0,.01,.1,.3,.5,.8,.99,1]:
        coverage=0.
        for k in range(n+1):
            ci=bernstein([2.]*k+[-2.]*(n-k));mu=4*p-2
            if ci['lower']<=mu<=ci['upper']:coverage+=binom.pmf(k,n,p)
        assert coverage>=.975-1e-12


def test_uniqueness_conditioning_only_widens_bound():
    import math
    M=8;n=4;q=np.prod(1-np.arange(n)/M)
    assert np.isclose(q,math.perm(M,n)/M**n)
    x=[-.2,0.,.3,.5];a=bernstein(x);b=bernstein(x,alpha=.025*q)
    assert b['halfwidth']>=a['halfwidth']
