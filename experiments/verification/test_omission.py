import numpy as np
from experiments.pilot.omission import omission_sensitivity,control_mixture


def test_omission_orientation_and_symmetry():
    assert np.array_equal(omission_sensitivity(np.eye(6)),np.ones(6))
    assert np.array_equal(omission_sensitivity(np.ones((6,6))),np.zeros(6))
    x=np.array([[1,0,0],[1,0,1],[0,1,1]])
    t=omission_sensitivity(x);assert np.array_equal(t,[1,-1,.5])
    perm=[2,0,1];assert np.array_equal(omission_sensitivity(x[np.ix_(perm,perm)]),t[perm])


def test_control_identity_enumerates_all_binary_donors():
    import itertools
    for k in range(1,7):
        for vals in itertools.product([0,1],repeat=k):
            for r in [0,1]:
                direct=np.mean([r,*vals]);assert np.isclose(control_mixture(r,vals),direct)
                assert np.isclose(r-direct,k/(k+1)*(r-np.mean(vals)))


def test_primary_bound():
    rng=np.random.default_rng(1)
    for _ in range(100):
        x=rng.integers(0,2,(6,6));t=omission_sensitivity(x);z=t[0]-t[1:].mean()
        assert -2<=z<=2 and np.all(np.abs(t)<=1)
