"""Audit all P04 digit artifacts and replay two prespecified cases; no archive writes."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from experiments.pilot.causal import Simulation,run_scenario


def read(path):return pd.read_csv(path,float_precision='round_trip')


def truth(series):
    def convert(value):
        if pd.isna(value):return False
        if value is True or value is False or isinstance(value,np.bool_):return bool(value)
        if str(value).lower() in ['true','false']:return str(value).lower()=='true'
        raise ValueError(f'Unexpected boolean {value!r}')
    return series.map(convert).to_numpy(dtype=bool)


def filtered(distances,cosines,cfg):
    # Recreate the accepted float32-distance arithmetic, not an approximate float64 boundary.
    d=np.asarray(distances,dtype=np.float32);med=float(np.median(d));mad=float(np.median(np.abs(d-med)))+1e-12
    cutoff=med+cfg['brae_mad_beta']*mad
    return ~((d<=cutoff)&(np.asarray(cosines)>=cfg['brae_cosine_min'])),cutoff


def validate_events(events,cfg,fork,weight_mode,summary,interventions=True):
    n=cfg['num_clients'];horizon=cfg['horizon'];arms=cfg['arms']
    assert len(events)==len(arms)*(horizon+1)*n
    assert not events.duplicated(['arm','horizon','client_id']).any()
    assert set(events.arm)==set(arms)
    for arm in arms:
        previous=np.array(fork['staleness']);arm_rows=events[events.arm==arm]
        assert set(arm_rows.horizon)==set(range(horizon+1))
        for h,g in arm_rows.groupby('horizon',sort=True):
            g=g.sort_values('client_id');assert g.client_id.tolist()==list(range(n))
            before=g.staleness_before.to_numpy();after=g.staleness_after.to_numpy();kept=truth(g.retained)
            assert np.array_equal(before,previous)
            assert np.array_equal(after,np.where(kept,0.,before+1))
            entry=truth(g.entered_brae);assert np.array_equal(entry,truth(g.available)&truth(g.admitted))
            assert not (kept&~entry).any()
            assert g.actual_rejected.isna().to_numpy().tolist()==(~entry).tolist()
            rejected=truth(g.actual_rejected)
            entered=g[entry]
            if len(entered)>2:
                expected,_=filtered(entered.actual_distance,entered.actual_cosine,cfg)
                assert np.array_equal(rejected[entry],expected)
            else:
                assert not rejected[entry].any()
                assert entered.actual_distance.isna().all() and entered.actual_cosine.isna().all()
            shadow,cutoff=filtered(g.shadow_distance,g.shadow_cosine,cfg)
            assert np.array_equal(truth(g.shadow_rejected),shadow)
            # The historical telemetry expression kept NumPy float32 scalars; BRAE itself uses Python scalars.
            d=g.shadow_distance.to_numpy(dtype=np.float32)
            telemetry_cutoff=float(np.median(d)+cfg['brae_mad_beta']*(np.median(np.abs(d-np.median(d)))+1e-12))
            assert np.allclose(g.shadow_cutoff,telemetry_cutoff,rtol=1e-12,atol=1e-12)
            if arm=='filter_disabled':assert np.array_equal(kept,entry)
            elif h>0 or arm=='reject':assert np.array_equal(kept,entry&~rejected)
            if h==0 and arm in ['include','swap']:
                assert kept[int(summary['target'])]
                if arm=='swap':assert not kept[int(summary['donor'])]
            expected_weights=np.zeros(n)
            if kept.any():
                raw=np.exp(-cfg['staleness_lambda']*before[kept]) if weight_mode=='staleness' else np.ones(kept.sum())
                expected_weights[kept]=raw/raw.sum() if raw.sum()>1e-12 else 1./kept.sum()
            assert np.allclose(g.aggregation_weight,expected_weights,rtol=1e-12,atol=1e-12)
            previous=after
    if interventions:
        counts=events[events.horizon==0].groupby('arm').retained.sum()
        assert counts['include']==counts['reject']+1 and counts['swap']==counts['reject']


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);args=parser.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=False)
    cases=[];replays=[];audited_event_rows=0;audited_warm_rows=0;fault_checks=0
    try:
        for batch in ['pilot_v1','pilot_v2','pilot_v3','heldout_cpu_v1','long_horizon_cpu_v1']:
            root=ROOT/'experiments/results'/batch;m=json.loads((root/'manifest.json').read_text());cfg=m['config']
            assert m['status']=='complete' and m['exit_code']==0
            assert hashlib.sha256((ROOT/'experiments/configs'/f'{batch}.json').read_bytes()).hexdigest()==m['config_sha256']
            for filename,sha in m['source_hashes'].items():assert hashlib.sha256((root/'source_snapshot'/Path(filename).name).read_bytes()).hexdigest()==sha
            rows=read(root/'scenario_summary.csv')
            expected=len(cfg['seeds'])*len(cfg['minority_clients'])*len(cfg['weight_modes'])*len(cfg['byzantine_fractions'])*len(cfg['packet_loss'])*len(cfg.get('minority_label_fractions',[1.]))
            assert len(rows)==expected and rows.scenario.is_unique
            for _,case in rows.iterrows():
                folder=root/case.scenario;c=dict(cfg,minority_label_fraction=float(case.get('minority_label_fraction',1.)))
                sim=Simulation(c,int(case.seed),int(case.minority_clients),case.weight_mode,float(case.byz_frac),float(case.packet_loss),'cpu')
                old=json.loads((folder/'provenance.json').read_text());current=sim.provenance();assert current==old
                assert not set(old['train_indices'])&set(old['test_indices'])
                flat=np.concatenate(sim.parts);assert len(set(flat))==len(flat)==cfg['num_clients']*cfg['samples_per_client']
                assert all(len(p)==cfg['samples_per_client'] for p in sim.parts)
                assert not set(range(sim.minority_clients))&sim.byz
                with np.load(folder/'schedule.npz') as z:
                    assert all(np.array_equal(z[k],getattr(sim,k)) for k in ['available','trust','anomaly'])
                summary=json.loads((folder/'summary.json').read_text());assert summary['status']==case.status=='triggered'
                fork=torch.load(folder/'fork_state.pt',map_location='cpu',weights_only=False)
                assert fork['round']+1==summary['trigger_round']
                warm=read(folder/'warmup_events.csv')
                assert len(warm)==fork['round']*cfg['num_clients']
                assert not warm.duplicated(['round','client_id']).any()
                assert set(warm['round'])==set(range(1,fork['round']+1))
                if len(warm):
                    warm=warm.assign(arm='reject',horizon=warm['round']-1)
                    warm_cfg=dict(cfg,arms=['reject'],horizon=fork['round']-1)
                    validate_events(warm,warm_cfg,{'staleness':np.zeros(cfg['num_clients'])},case.weight_mode,summary,interventions=False)
                    last=warm[warm['round']==fork['round']].sort_values('client_id')
                    assert np.array_equal(last.staleness_after,fork['staleness'])
                audited_warm_rows+=len(warm)
                events=read(folder/'branch_events.csv');validate_events(events,cfg,fork,case.weight_mode,summary)
                outcomes=read(folder/'outcomes.csv');assert len(outcomes)==len(cfg['arms'])*cfg['horizon']
                assert not outcomes.duplicated(['arm','horizon']).any()
                for _,r in outcomes.iterrows():
                    g=events[(events.arm==r.arm)&(events.horizon==r.horizon)].set_index('client_id');target=g.loc[int(r.target)]
                    assert int(r.shadow_rejected)==int(truth(pd.Series([target.shadow_rejected]))[0])
                    assert r.distance==target.shadow_distance and r.cosine==target.shadow_cosine and r.cutoff==target.shadow_cutoff
                    assert r.target_staleness==target.staleness_after
                    assert r.used_clients==truth(g.retained).sum() and r['round']==target['round']
                    assert 0<=r.accuracy<=1 and 0<=r.minority_accuracy<=1 and 0<=r.majority_accuracy<=1
                final=outcomes[outcomes.horizon==cfg['horizon']].set_index('arm')
                for arm in ['include','swap']:
                    delta=int(final.loc['reject','shadow_rejected']-final.loc[arm,'shadow_rejected'])
                    if 'delta_'+arm+'_primary' in summary:assert delta==summary['delta_'+arm+'_primary']
                    h10=outcomes[outcomes.horizon==10].set_index('arm')
                    assert int(h10.loc['reject','shadow_rejected']-h10.loc[arm,'shadow_rejected'])==summary['delta_'+arm+'_h10']
                    paired=outcomes.pivot(index='horizon',columns='arm',values='shadow_rejected')
                    assert np.isclose((paired['reject']-paired[arm]).mean(),summary['delta_'+arm+'_mean_future'],atol=1e-15)
                if fault_checks==0:
                    damaged=events.copy();damaged.loc[damaged.index[0],'staleness_after']+=1
                    try:validate_events(damaged,cfg,fork,case.weight_mode,summary)
                    except AssertionError:fault_checks+=1
                    else:raise AssertionError('Audit failed to detect deliberately corrupted copied event')
                selected=(batch=='pilot_v1' and int(case.seed)==42 and int(case.minority_clients)==1 and case.weight_mode=='uniform' and case.byz_frac==0.) or (batch=='pilot_v3' and int(case.seed)==42 and case.weight_mode=='staleness' and case.byz_frac==.2)
                if selected:
                    dest=out/'replays'/batch;run_scenario(sim,dest)
                    for filename in ['warmup_events.csv','branch_events.csv','outcomes.csv']:
                        pd.testing.assert_frame_equal(read(folder/filename),read(dest/filename),check_exact=True)
                    newfork=torch.load(dest/'fork_state.pt',map_location='cpu',weights_only=False)
                    assert all(torch.equal(v,newfork['params'][k]) for k,v in fork['params'].items())
                    assert np.array_equal(fork['staleness'],newfork['staleness'])
                    replays.append(dict(batch=batch,scenario=case.scenario,all_events_and_outcomes_exact=True,fork_parameters_bitwise=True))
                audited_event_rows+=len(events);cases.append(dict(batch=batch,scenario=case.scenario,seed=int(case.seed),provenance_reconstructed_exact=True,all_event_transitions_valid=True,all_outcome_links_valid=True,summary_recomputed=True))
            pd.DataFrame(cases).to_csv(out/'case_checks.csv',index=False);print(batch,len(rows),'cases verified',flush=True)
        assert len(cases)==260 and len(replays)==2 and fault_checks==1
        summary=dict(status='pass',cases=len(cases),client_event_rows=audited_event_rows,warmup_client_event_rows=audited_warm_rows,replays=replays,deliberate_copy_corruption_detected=fault_checks,scope='P04 digits only; source/config/data/schedule provenance and recorded transitions, plus two same-environment replays. No statistical generalization or clean-environment claim.')
        (out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
    except BaseException:
        pd.DataFrame(cases).to_csv(out/'case_checks_partial.csv',index=False);(out/'failure.txt').write_text(traceback.format_exc());raise

if __name__=='__main__':main()
