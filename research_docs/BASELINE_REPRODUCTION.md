# WP0 baseline reproduction

Reference commit: `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`. Outputs are new files under `research_docs/evidence/baseline/`; accepted `ASFL-IoT-Research/results/` was neither used as an output directory nor modified.

## Canonical federated run

Selected before inspecting reproduction outcomes: the existing runner's `run_byzantine_experiment` condition `digits`, `brae_sign_flip`, seed 42, alpha .5, 20 rounds, 30% sign-flip Byzantine participation, BRAE enabled, CPU. The external WP0 wrapper calls the unmodified `run_federated` function with exactly those arguments and saves its existing returned values; no hooks, decision changes or per-client instrumentation were introduced. `return_state=True` only exposes the function's existing return option. This is a single canonical grid cell, not the entire 90-cell Byzantine sweep.

Command, from workspace root:

```sh
python3 research_docs/evidence/run_logged.py baseline/brae-cpu \
  /usr/bin/time -l .venv-wp0-py312/bin/python \
  research_docs/evidence/baseline/run_brae_reference.py
```

Effective configuration (`brae_seed42/configuration.json`): 10 clients; hidden width 96; two local epochs; SGD lr .02, momentum .9, batch size 32; seed 42; default static admission at .55 remains **enabled**; DATT false; AsyncFLP false; synchronous blocking false; BRAE true with unchanged defaults MAD beta 3 and cosine minimum −.3; DP none; PFL false; packet loss zero; 3 adversarial clients selected by the accepted code. Method names are labels, not flag presets.

The digits loader uses 1,347 train and 450 test records, 64 features, 10 labels. Standardization and data leakage are preserved exactly for reference reproduction and documented as limitations. Actual loaded arrays are saved as `data.npz`; client indices as `partitions.json`; final global parameters as `global_params.pt`. These are saved outputs, not a complete restart checkpoint. SHA-256 hashes are in the evidence manifest.

| Final-round metric | CPU reproduced | Archived matching seed | Difference |
|---|---:|---:|---:|
| Accuracy | 0.9200000000 | 0.9200000000 | 0 |
| Macro-F1 | 0.9183967673377659 | 0.9183967673377660 | −1.11×10⁻¹⁶ |
| Online clients | 10 | 10 | 0 |
| Retained clients | 7 | 7 | 0 |
| BRAE rejected count (`detected`) | 3 | 3 | 0 |
| Final round `skipped` | 0 | 0 | 0 |
| Internal cumulative elapsed seconds | 1.533763 | 3.315897 | Different hardware/environment; no speedup claim |

Process elapsed: 5.98 s (`run_logged` wall 5.998 s), user 3.06 s, system .73 s. Maximum resident set: 364,216,320 bytes (~347.34 MiB); peak memory footprint 315,622,432 bytes (~301.00 MiB). Zero swaps reported by `/usr/bin/time`. This is process resource usage, not total machine memory consumption. Twenty history rows were produced, rounds 1–20, with no skipped flags in this condition. Only the archived final row is available for comparison: exact earlier historical trajectories cannot be checked.

Evidence: `brae-cpu.log`, `brae_seed42/{round_history.csv,final.csv,configuration.json,comparison.json,archived_match.csv,data.npz,partitions.json,global_params.pt}`. Both runs used the bundled pandas payload documented in ENVIRONMENT. The optional registry replacement never installed; final fixed-seed repeat verification is recorded below. Matching one seed does **not** reproduce or estimate the paper's five-seed mean .896±.033, demonstrate correct malicious-vs-honest rejection, or test minority exclusion.

## Supplemental packaged trust CLI

```sh
python3 research_docs/evidence/run_logged.py baseline/trust-cpu \
  .venv-wp0-py312/bin/python ASFL-IoT-Research/scripts/run_experiments.py \
  --experiment trust --seeds 1 7 21 42 100 --rounds 20 --device cpu \
  --out-dir research_docs/evidence/baseline/trust_cli
```

The trust routine internally uses **50** simulation rounds and 1,000 nodes, 20% adversaries; the CLI `--rounds 20` does not change that routine. Seeds are the complete default five-seed list. It produced all 30 per-seed/CV/method raw rows and six summary rows in .68 s (runner-reported suite time). `trust_configuration.json` records constants; `trust_comparison.json` includes every group.

At CV .5:

| Quantity | Current packaged CLI, mean±sample SD (5 seeds) | Archived mean±sample SD |
|---|---:|---:|
| DATT malicious admission FNR | .005820±.000665 | .004400±.001746 |
| DATT benign rejection FPR | .059290±.000930 | .042750±.001930 |
| Static malicious admission FNR | .739640±.002988 | 1.000000±.000000 |
| Static benign rejection FPR | .002295±.000162 | .002050±.000429 |

This is a **failed numeric reproduction of the archived trust summary**, despite successful command execution. Known structural reasons: notebook cell13 uses adversary anomaly Beta(9,1.7)×.72+.20 and averages the last ten rounds; CLI uses Beta(6,2)×.70+.20 and averages all fifty rounds. Static and DATT modes consume consecutive random draws rather than matched exogenous draws. No claim is made that these differences exhaust all historical environment effects. Do not silently replace archive values or tune until they match.

## Tests and archive checks

The unchanged nine-test suite was actually executed: `tests/pytest.log` and `pytest.xml` record **9 passed in 134.99 s**, exit 0, no failed/skipped/xfailed cases or reported warnings. Collection was slow on the first use of scientific libraries; the retained `collection-sample.txt` sampled native dynamic-library loading. Tests use ordinary upstream randomness, including an unseeded BRAE unit test; a pass does not establish universal false-positive control or robust experimental claims.

The archive contains internally consistent group summaries: 708 numerical comparisons across eight suites, no differences above abs 1e−12 / rel 1e−10 tolerance. This validates summary arithmetic only. The archive has no complete historical lockfile, hardware manifest, per-round weights or client traces.

## Reproduction boundary

Only WP0 was executed. No client-round event logger, shadow score, causal branch, altered trust state, BRAE threshold sweep or mitigation was implemented. The source-level mismatch list must be reviewed before choosing the canonical entrypoint for future instrumentation. The CPU reference run is reproducible execution evidence, not evidence for the proposed model-mediated exclusion mechanism.

## Final fixed-seed verification

After the optional fresh pandas download was stopped (without installation), the same canonical CPU call was executed again into `brae_seed42_repeat/`:

```sh
python3 research_docs/evidence/run_logged.py baseline/brae-cpu-repeat \
  /usr/bin/time -l .venv-wp0-py312/bin/python \
  research_docs/evidence/baseline/run_brae_reference.py brae_seed42_repeat
python3 research_docs/evidence/run_logged.py baseline/repeat-verification \
  .venv-wp0-py312/bin/python research_docs/evidence/baseline/compare_repeat.py
```

Both commands exited 0. All final model tensors were **bitwise identical**, maximum absolute parameter difference **0.0**; all non-timing columns in all 20 history rows were identical. `repeat_verification.json` records this check. This is repeated execution in the same machine/environment, not independent cross-platform validation. No test rerun is represented as a different environment: the original nine-test result remains the sole pytest run, and no replacement package installed afterward. `environment/final-check.log` confirms all 33 dependencies compatible.

## Clean replay, P11

A separate official-PyPI hash-locked Python3.12 environment reproduces the recovered-source canonical run **exactly**: global tensors,20 non-timing history rows, data and partitions; accuracy .92, macro-F1 .9183967673377659. The preselected positive natural-client run also matches its complete event/outcome traces, fork tensors and final parameter hashes exactly. All33 distributions/23779 hashed RECORD files verify without discrepancies;16 clean tests pass. The bundled historical environment is preserved, including its documented pandas qualification. See `evidence/clean_replay_v1/` for frozen criteria, commands, outcomes, retained install timeout and logs.
