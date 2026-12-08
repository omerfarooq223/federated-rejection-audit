"""Contracts for new alternatives and necessary interval-width certificates."""
import itertools,math
import numpy as np
from experiments.pilot.budgeted_uncertainty_step3 import uncertainty,conformal_rank,lower_bound,lp_certificate,lp_components
from experiments.pilot.budgeted_audit import column_values

def test_two_alternatives_coupling_and_width_floor():
    d=np.random.default_rng(2026112609).uniform(-1,1,(6,6));j=2;lo=d.copy();hi=d.copy();lo[:,j]=-1;lo[j,j]=1;hi[:,j]=1;hi[j,j]=-1;mask=[i for i in range(6) if i!=j];assert np.array_equal(lo[:,mask],hi[:,mask]);assert math.isclose(column_values(hi).mean()-column_values(lo).mean(),4/6,abs_tol=1e-14)
    sets=list(itertools.combinations(range(6),3));assert sum(j not in s for s in sets)/len(sets)==.5;assert math.isclose(lower_bound(6,3),2/15) and lower_bound(6,5)>.02 and lower_bound(6,6)==0

def test_jackknife_pseudovalues_and_exact_bootstrap():
    d=np.random.default_rng(4321).uniform(-.2,.2,(6,6));s=(0,2,5);u,b,z=uncertainty(d,s);assert abs(z['pseudovalue_mean']-u)<1e-14;assert all(lo<=hi for lo,hi in b.values());assert z['se']>=0

def test_conformal_finite_rank_does_not_clamp():
    assert conformal_rank(8)==(9,True);assert conformal_rank(19)==(19,False);assert conformal_rank(20)==(20,False)

def test_lp_primal_dual_and_necessary_bound():
    c=np.array([-.1,.2,.0,-.2,.1,.03]);cert=lp_certificate(c);obj,eq,beq,a,b,*_=lp_components(c);x=np.zeros(len(obj))
    for i,v in cert['solution_sparse']:x[i]=v
    y=np.array(cert['dual_eq']);z=np.array(cert['dual_ineq']);assert np.max(np.abs(eq@x-beq))<1e-7 and np.max(a@x-b)<1e-7;assert (obj-eq.T@y-a.T@z).min()>-1e-7 and z.max()<1e-7;assert abs(obj@x-(beq@y+b@z))<1e-7;assert cert['necessary_mean_halfwidth']>=lower_bound(6,3)-1e-7
