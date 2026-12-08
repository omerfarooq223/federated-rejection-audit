import numpy as np
import torch
from experiments.pilot.sensitivity import assignments


def test_control_budgets_and_independent_randomness():
    keep=[2,3,4,5,6,7,8,9];original=keep.copy();rng=np.random.get_state();t=torch.get_rng_state().clone()
    a=assignments(keep,0,set(range(10)),range(2,10),42,5)
    assert a==assignments(keep,0,set(range(10)),range(2,10),42,5)
    assert a['swap_lowest'][1]==2 and a['swap_highest'][1]==9
    assert a['reject'][0]==a['sham'][0]==keep and len(a['include'][0])==9
    for arm in ['swap_lowest','swap_highest','swap_random','random_exclude']:
        assert len(a[arm][0])==8 and a[arm][1] not in a[arm][0]
    assert keep==original and torch.equal(t,torch.get_rng_state())
    after=np.random.get_state();assert all(np.array_equal(x,y) for x,y in zip(rng,after))


def test_random_omission_can_select_target_and_all_retained_honest_clients():
    omitted={assignments([2,3,4],0,{0,2,3},[2,3,4],seed,5)['random_exclude'][1] for seed in range(100)}
    assert omitted=={0,2,3} # Byzantine client 4 is never an oracle-honest omission target.
