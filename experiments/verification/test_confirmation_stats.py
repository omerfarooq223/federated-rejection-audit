import numpy as np
from scipy.stats import multinomial
from analysis.confirmation_stats import exact_interval,contrast_interval


def test_binomial_edges_and_known_case():
    assert exact_interval(0,10)[0]==0 and exact_interval(10,10)[1]==1
    assert np.isclose(exact_interval(0,10)[1],1-.025**.1)
    assert exact_interval(5,10)[0]<.5<exact_interval(5,10)[1]


def test_contrast_corners_have_nonzero_uncertainty():
    for v in [np.zeros(160),np.ones(160),-np.ones(160)]:
        x=contrast_interval(v);assert x['lower']<=v.mean()<=x['upper'] and x['width']>0
    assert contrast_interval([0,0,1],family=5)['width']>contrast_interval([0,0,1])['width']


def test_exact_small_multinomial_coverage():
    n=8
    for pp in [0,.1,.4,.8,1.]:
        for pn in [0,.1,.2]:
            if pp+pn>1:continue
            coverage=0.
            for a in range(n+1):
                for b in range(n-a+1):
                    vals=[1]*a+[-1]*b+[0]*(n-a-b);ci=contrast_interval(vals)
                    if ci['lower']<=pp-pn<=ci['upper']:coverage+=multinomial.pmf([a,b,n-a-b],n,np.array([pp,pn,max(0.,1-pp-pn)])/sum([pp,pn,max(0.,1-pp-pn)]))
            assert coverage>=.95-1e-12
