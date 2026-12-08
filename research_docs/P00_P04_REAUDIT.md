# P00–P04 strengthened verification

Date: 25 November 2026 (Asia/Karachi). Scope: user-requested re-audit of P00 through P04, not later publication gates. Reference: `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`.

## Decision

**P00–P04 are revalidated within their stated scope.** P01 retains its environment-provenance qualification. This establishes stronger execution and audit evidence; it does not validate the manuscript's privacy/asynchrony claims, resolve the prior trust-archive mismatch, establish general model-mediated exclusion, or make the paper submission-ready.

| Checkpoint | Strengthened evidence | Status |
|---|---|---|
| P00 | Git integrity check; original `main` and research HEAD verified; both frozen backup hashes checked; all 60 tracked payloads verified inside the tar archive and an independent local recovery from the Git bundle | PASS |
| P01 | Current CPU/RAM/Python/CUDA/MPS inspection; all 33 installed dependencies compatible; canonical baseline executed from the recovered source and compared with preserved data, partitions, all 20 history rows and every final tensor | PASS, qualified |
| P02 | Ten behavioral contracts exercise critical discrepancies, in addition to the existing source audit: BRAE bypass/heads, DATT fleet decline, staleness decay, SADP scales and unused privacy knobs, retained PFL heads, fresh local bodies and evaluation/preprocessing leakage | PASS as an audit; defects remain documented |
| P03 | Six additional logging boundary settings; a quorum-label regression discovered and fixed in the research logger; exact canonical 200-row trace and final-model comparison; final combined suite **40 passed** | PASS |
| P04 | All 260 P04 digit cases reconstructed/audited; **146,400 branch-event rows plus 10,660 warm-up rows** validated; two prespecified exact replays; a deliberately corrupted copied event correctly rejected | PASS, execution/data integrity only |

The research branch remains `codex/model-mediated-exclusion`. The accepted package, original tests and archived `results/` have no changes. `.gitignore` is the sole changed originally tracked path. The branch reference has not moved away from the original commit; current research files remain separate additions, not an already versioned research release.

## P00/P01 recovery evidence

`evidence/p00_p04_reaudit_v2/P00.json` and `commands.json` record local `git fsck --full`, bundle verification and recovery. The recovered source is retained under `recovered_source/`; no GitHub clone/push was used for this recovery.

The canonical call imports `asfl_iot.federated` from that recovered tree, not the active research checkout. It produces accuracy **.92** and macro-F1 **.9183967673377659**. Final parameters match the original WP0 tensors bit for bit; all 20 non-timing history rows, all loaded data arrays and all client partitions match exactly. The process took 3.49 seconds, maximum RSS 395,509,760 bytes and zero swaps. This is another same-environment recovery replay, not a new seed replication or cross-environment reproduction.

The resource snapshot reports macOS27.0.1, Apple M2/8 logical cores, 8 GiB RAM, Python3.12.13, torch2.15.0, NumPy2.2.6, pandas2.2.3, SciPy1.18.1 and scikit-learn1.7.2. CUDA is unavailable; MPS is available but unused. The installed environment remains the previously archived payload. Its 44 pandas binary RECORD mismatches remain disclosed; clean independently provisioned replay is still P11. No dependency payload was silently replaced.

The previously failed archived trust-summary reproduction remains failed, with known notebook/package differences documented in `BASELINE_REPRODUCTION.md`. A successful canonical BRAE replay does not erase that mismatch or reproduce a paper-level five-seed average.

## P02/P03 contracts and actual repair

The new behavioral checks are in `../ASFL-IoT-Research/experiments/verification/test_checkpoint_contracts.py`. Their controlled spies/fixtures test data flow and policy semantics; they are not scientific performance measurements. They demonstrate, among other things, that:

- BRAE sees classifier heads and bypasses filtering for at most two candidates.
- DATT's formula responds to fleet-mean decline, without per-client trust history.
- Contribution-age weights decay in the recorded ID order and fall back uniformly under underflow.
- The SADP layer multipliers are name-based; changing epsilon/delta alone leaves the output unchanged under a fixed seed.
- Local PFL heads can persist after rejection; the returned state omits information needed for full restart.
- Local bodies load the latest global body; contribution-age weighting does not create delayed model uploads.
- Personalized evaluation can reuse records already supplied for local training, and the accepted scaler is fit before splitting.
- Passive tracing preserves global parameters, local heads, data/partitions, histories and random streams across the tested boundary settings.

A new regression test **failed** because the passive logger left the reason unset for online clients that could not train when synchronous quorum was unmet. The research copy `experiments/pilot/instrumented.py` now labels those clients `quorum`. Admission/packet-loss reasons remain distinct. The accepted orchestrator and its behavior were not edited.

Validation sequence, retained without deleting failures:

1. Before the additional quorum test/repair: **39 passed in 4.38s**.
2. New quorum-label regression: **1 failed in 27.52s**, as expected from the observed missing label.
3. After the metadata-only repair: **10 targeted invariance checks passed in 3.92s**.
4. Final full P00–P04 suite: **40 passed in 4.73s** (original9 + existing research14 + new contract/boundary17).
5. The current logger's canonical20-round replay matches all200 saved client rows, all20 non-timing history rows and the original final tensors exactly.

Original tests were explicitly re-executed for this user-requested strengthened revalidation. These runs do not replace their earlier WP0 result or supply independent validation of the scientific claims. No tests were weakened to conceal failure.

## P04 exhaustive artifact checks

Authoritative case audit: `../ASFL-IoT-Research/analysis/p00_p04_reaudit_v4/`. It covers `pilot_v1`, `pilot_v2`, `pilot_v3`, `heldout_cpu_v1` and `long_horizon_cpu_v1` (260 cases). Checks include source/config snapshot hashes, exact reconstruction of data/partitions/schedules/initial parameters, train/test and inter-client disjointness, equal local sample counts, honest target identities, complete/unique client-round keys, BRAE geometry/decision masks, availability/admission/NA semantics, aggregation weights, retained/reset and incremented staleness, fork/warm-up continuity, outcome-to-event links, budgets and recomputed primary/mean contrasts.

Two cases selected before their replays were rerun into new directories:

- No-attack disjoint-label case: `pilot_v1/seed42_minority1_uniform_byz0_loss0`.
- DATT/packet-loss/Byzantine/staleness stress case: `pilot_v3/seed42_minority2_staleness_byz0.2_loss0.2_labels0.6`.

All their warm-up events, branch events and outcomes match exactly, and fork tensors match bit for bit. A one-value corruption in an in-memory copy is rejected by the transition validator. Prior artifacts are untouched; these checks are not additional independent scientific cases.

Historical shadow-cutoff telemetry evaluates one expression with NumPy float32 scalars, whereas BRAE uses Python scalars. The maximum stored-cutoff difference across14,640 branch groups is **3.725590302927628e-08**. The audit reproduces both arithmetic paths and confirms the stored decision masks against BRAE's actual arithmetic. No threshold or old value was changed. Continuous-margin telemetry must retain this numerical precision qualification.

## Failed attempts and adjustments

- First foundation audit used `python -m pip check`; this uv-managed environment has no pip module. Its failure and source are retained in `evidence/p00_p04_reaudit_v1/`. The corrected audit uses `uv pip check --python ...`; all33 packages are compatible. No package installation or learning-code change was needed.
- First digit-artifact checker assumed all historical case-summary CSVs had `minority_label_fraction`. The original disjoint-label v1 has no such column. The adapter now uses its documented disjoint-support default; the failed checker/source/log are retained in `analysis/p00_p04_reaudit_v1/`.
- The second checker correctly exposed the float32/Python-scalar cutoff difference above. Its source/failure are retained in `analysis/p00_p04_reaudit_v2/`. The correction reproduces the historical telemetry formula separately while still checking decisions against BRAE's formula; it does not relax decision validation.
- `analysis/p00_p04_reaudit_v3/` retains the passing branch audit and cutoff-precision measurement. V4 additionally checks every warm-up transition through the saved fork. V4 is authoritative for full case coverage.

## Commands and next boundary

All command outputs are retained under the audit evidence roots. Main commands from the repository root:

```sh
.venv/bin/python experiments/verification/audit_foundations.py --out ../research_docs/evidence/p00_p04_reaudit_v2
.venv/bin/python -m pytest tests experiments/pilot/test_research.py experiments/verification/test_checkpoint_contracts.py -q --junitxml=../research_docs/evidence/p00_p04_reaudit_v2/pytest_final.xml
.venv/bin/python experiments/verification/audit_logger_reference.py --out ../research_docs/evidence/p00_p04_reaudit_v2/logger_reference
.venv/bin/python experiments/verification/audit_digit_cases.py --out analysis/p00_p04_reaudit_v4
```

Do not rerun these unchanged just to accumulate passes. P07–P12 remain open/partial as recorded in `PUBLICATION_PLAN.md`, including the failed P09 precision criterion and clean-environment replay. No GPU, threshold change, persistent trust, mitigation, push, manuscript compilation or PDF rendering occurred.
