# Manuscript / implementation discrepancies

Reference: commit `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`. Source locators below are original line numbers, not modified code. Accepted manuscript page/equation references use the six-page PDF in `evidence/source/`. These are audit observations; no baseline fixes were made.

| ID | Manuscript / supporting source | Observed implementation | Consequence |
|---|---|---|---|
| D01 | p2 Eqs (2)–(3): per-client positive trust rise penalty; floor T0; IQR of risk-adjusted scores | `datt.py:37–53,89–97`: risk=T−.5A; **fleet mean decline** penalty .6 max(0,prev_mu−mu); raw-trust IQR; inertia .3(prev_theta−prev_mu); clip [.15,.85] | Different algorithm. No client trust history supplied to DATT. Preserve actual formula. |
| D02 | p3 Fig1 risk feedback and p4/p5 discussion: BRAE failures lower future trust/certificate validity | `federated.py:128–139,230–241`: trust and anomaly resampled each round; keep indices discarded after filtering; no trust writes or certificates | No persistent trust-mediated exclusion path. Global weights, staleness and local heads are possible state paths, not demonstrated amplification. |
| D03 | p2 Eq(1), p2 Eq(4): quality/diversity coefficient α times exponential staleness | `asyncflp.py:12–42`, `models.py:67–105`: only normalized exp decay or uniform | Neither quality/diversity, client trust nor client sample counts enter averaging. Calling this the manuscript's retained trust-weighted aggregation is inaccurate. |
| D04 | p3 Eq(5): server step ξ | `federated.py:253–260` directly averages parameters | Equivalent to ξ=1 only; no configurable server step. |
| D05 | pp2–3: stale uploads/returning devices | `federated.py:190–200` initializes every local body from current global state; no queues or arrival timestamps | Round partial participation with contribution-age weighting, not a delayed-model asynchronous simulator. High λ does not itself implement quorum blocking. |
| D06 | p3 BRAE gradient/update geometry language; norm clipping discussed | `brae.py:39–58,65–88` flattens full models including heads; cosine vs global full model; attacks transform full parameters; no gradient norm clipping | Full-model cosine depends on initialization/parameter origin; delta or body-only variants change the baseline. |
| D07 | p3 small-cohort fallback described as trust-weighted averaging | `brae.py:36–37` bypass at ≤2; later weighting is staleness-only/uniform | Small-cohort bypass exists, but no trust-weighted fallback or specially increased decay. |
| D08 | p3 Eq(6), p4 privacy-accountant/budget exhaustion; README ε=.7 | `sadp.py:19–40`; `config.py` epsilon/delta unused: hardcoded relative noise scales, no sensitivity classes, clipping, adjacency, composition, accountant or exhaustion control | Parameter-noise utility experiment, not evidence of stated formal DP protection or privacy-budget consumption. No reconstruction attack measurement in current runner. |
| D09 | p3 Eq(7) PFL proximity regularizer; only body transmitted | `federated.py:55–67,212–233`: plain cross entropy, no head regularizer; full heads reach server BRAE; only subsequent average is body-only | Local storage/aggregation split exists; head confidentiality and regularized objective are not implemented. Heads persist even after model rejection. |
| D10 | p4/p5 PFL client-local held-out evaluation | `pfl.py:45–76` splits `X_train[parts[cid]]` only after those records are used in local training | Evaluation leakage; scores cannot establish unseen-client-record generalization. Single-label/tiny-client exclusion also changes denominator. |
| D11 | p4 standardized train/test datasets; implied out-of-sample assessment | `dataset.py:19–22,48–52` fits scaler before splitting | Test-distribution information enters preprocessing; preserve for reproduction, correct only in named future variant. |
| D12 | p4 metrics include Byzantine detection and privacy consumption | `federated.py:233–234,277–295`: detected counts all rejected candidates; most empty iterations absent from history; `skipped` normally final-round flag, not cumulative stalls | Not a true-positive rate; final-row CSVs do not measure complete stall or per-client false-rejection histories. |
| D13 | Notebook and package both advertised as reproduction entrypoints | Trust script `run_experiments.py:~40–103`: adversarial Beta(6,2)×.70+.20 and mean over all 50 rounds. Notebook cell13: Beta(9,1.7)×.72+.20, last 10 rounds | Different data-generating distributions and estimands explain structural archive mismatch. CPU rerun compares them explicitly. |
| D14 | Synthetic IoT claimed as same benchmark across entrypoints | Notebook cell4 `class_sep=1.6`; package `dataset.py:36–47` omits it (sklearn default 1.0) | Different classification task; IoT archive cannot be assumed reproducible via package runner. |
| D15 | Notebook/package parity | Notebook cell9 always samples adversary choice, even zero; package `federated.py:123–124` avoids choice at zero. Eval batch 256 vs package 64; fallback partitions differ; notebook omits staleness increment in some empty branches; PFL stratification condition differs | Random schedules and edge behavior differ. Package vs notebook exact equality is not promised even with same seed. |
| D16 | README says pinned dependencies, all suites and scalability runner, SmallMLP/LargeMLP | `requirements.txt` contains lower bounds only; CLI lacks scalability option, notebook implements it; only SmallMLP exists with configurable hidden size | Original archive package versions unknown. WP0 freeze pins the newly installed environment, not the historical one. |
| D17 | `metrics.py` docstring mentions Student-t CI | `metrics.py:67` always uses 1.96×s/√n | Normal approximation, not Student-t, including n=5. Do not reuse as exact small-sample uncertainty. |
| D18 | Generalization table and full framework may be conflated | Notebook cell11 `asfl_core` has `use_pfl=False`, whereas full ablation/IoT enables PFL | Do not compare generalization table as the identical full-PFL configuration. |

## Additional implementation limits

- `pfl.py:61` recreates hidden=96; larger hidden configurations are not supported by this evaluator without a change.
- `config.py` fields including `datt_k`, `max_train_samples`, `byzantine_fraction`, `dp_epsilon`, `dp_delta` do not automatically control the matching run arguments or provide privacy guarantees.
- `run_federated(return_state=True)` is not sufficient for exact resumption or paired state cloning; see SOURCE_STATE_MAP.
- Simulated malicious identities directly determine anomaly-score sampling. This is an oracle-conditioned simulator, not a validated deployed anomaly estimator.
- The dossier switches b from retention to rejection between system model and estimand. The provisional manuscript consistently uses R=1 for rejection.
- The dossier's reported prior nine-test run is historical evidence, not the present pytest outcome. WP0 records its own uncensored run separately.

## Resolution for WP0

Document and freeze these behaviors. The canonical operational reference is the packaged implementation at the recorded SHA. Archived results remain historical notebook-era outputs whose exact dependency/hardware manifest is absent. No discrepancy is silently repaired; no hypothesis is promoted to a result.


## P00–P04 behavioral revalidation, 25 November 2026

The critical source observations now have executed behavioral/data-flow checks; see `P00_P04_REAUDIT.md` and `ASFL-IoT-Research/experiments/verification/test_checkpoint_contracts.py`. Tests demonstrate discrepancies, not repaired baseline behavior or validated guarantees. The accepted implementation is unchanged. The research-only logger’s missing online-quorum exclusion label was corrected without changing model/history/RNG results. Historical research shadow-cutoff telemetry has a maximum3.73e-08 float32/Python-scalar arithmetic difference across the audited branch groups; all actual decision masks were revalidated. No archived threshold or result was changed.

## Separate comparator source contract,26 November2026

The FLTrust transfer does not alter any ASFL-IoT finding above. Its official paper's Algorithm1 returns a descent displacement while Algorithm2 subtracts the aggregate; author-released nd_aggregation.py/test_byz_p.py instead compute gradients and subtract them. The isolated experimental module follows the release and declares mean-loss/float64 aggregation adaptations. Zero-support guards are explicit, with no invented fallback or persistent score state. Sources/hashes and all behavior checks are in evidence/diagnostic_transfer_v1/source_review.json and DIAGNOSTIC_REVISION_REPORT.md. This is an aggregation-core audit, not silent reconciliation or published-score reproduction.
