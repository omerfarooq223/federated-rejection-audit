"""Analytic identities, nuisance invariance, failure boundary and bounded uncertainty."""
import itertools
import numpy as np
from experiments.pilot.budgeted_audit import column_values,kernel_estimate,interval

def test_exact_unbiasedness_and_design_variance():
    rng=np.random.default_rng(2026112608)
    for n in [3,4,6]:
        d=rng.uniform(-1,1,(n,n));target=np.mean([np.mean([d[i,j]-d[i,i] for j in range(n) if j!=i]) for i in range(n)]);c=column_values(d)
        for k in range(2,n+1):
            subsets=list(itertools.combinations(range(n),k));col=np.array([c[list(s)].mean() for s in subsets]);u=np.array([kernel_estimate(d,s) for s in subsets]);np.testing.assert_allclose([col.mean(),u.mean()],target,rtol=0,atol=1e-14);np.testing.assert_allclose(np.mean((col-target)**2),(1-k/n)*c.var(ddof=1)/k,rtol=0,atol=1e-14)

def test_row_offset_invariance_and_no_uniform_dominance():
    rng=np.random.default_rng(43);d=rng.uniform(-.1,.1,(6,6));shift=rng.uniform(-.4,.4,6)[:,None]
    for s in itertools.combinations(range(6),3):np.testing.assert_allclose(kernel_estimate(d,s),kernel_estimate(d+shift,s),rtol=0,atol=1e-14)
    d=np.array([[0,1,-1,0],[1,0,0,-1],[-1,0,0,1],[0,-1,1,0]],dtype=float);assert not column_values(d).any();assert np.var([kernel_estimate(d,s) for s in itertools.combinations(range(4),2)])>0

def test_certified_intervals_cover_bounded_completions_and_census_exact():
    rng=np.random.default_rng(45)
    for _ in range(40):
        d=rng.uniform(-1,1,(6,6));c=column_values(d);target=float(c.mean())
        for k in [2,3,4,5,6]:
            for s in itertools.combinations(range(6),k):
                lo,hi=interval(c,s);assert lo<=target+1e-14 and target<=hi+1e-14
                if k==6:assert lo==hi
