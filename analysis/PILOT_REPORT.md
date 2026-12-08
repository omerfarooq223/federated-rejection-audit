# Experimental pilot and research decision

Date: 24 November 2026. Branch: `codex/model-mediated-exclusion`. Baseline source SHA: `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`.

**Current decision:** the experiments demonstrate substantial static honest-minority rejection in constructed digits settings, but do **not** establish sustained model-mediated rejection amplification. Do not develop or claim a novel mitigation from these results. The working manuscript is an evidence-grounded exploratory draft, not submission-ready.

## What was actually executed

| Grid | Construction | Configurations | Reused seeds | Grid CPU seconds |
|---|---|---:|---:|---:|
| v1 | Disjoint minority/majority label supports; uniform/staleness weights; 0/20% Byzantine | 40 | 5 | 61.76 |
| v2 | Shared labels, minority fractions .4/.6/.8 versus majority .1; no attackers | 60 | 5 | 90.45 |
| v3 | Shared labels .6/.1; DATT, 20% packet loss; 0/20% Byzantine | 20 | 5 | 39.74 |

Total: **120 configurations**, all producing an eligible natural rejection; four branches per configuration. These are **not 120 independent seed replications**: all three grids reuse `[1,7,21,42,100]`. Total grid time was 191.95 seconds on Apple M2/8 GiB RAM, CPU only. This excludes setup, tests, analysis and manuscript work. No GPU or Kaggle experiment has been executed.

V1 was specified before its results. V2 was specified after observing saturated v1 rejection; v3 is an additional systems stress grid. They are exploratory adaptations, not confirmatory preregistration. Their exact configurations, run-specific source snapshots, source/config hashes, fixed schedules, partition and data hashes, fork states, complete client events, outcomes and run manifests are under `experiments/results/pilot_v{1,2,3}/`. Each grid's complete stdout/stderr is in its adjacent `.log`. Original `asfl_iot/`, tests and archived `results/` are unchanged.

## Validation and separation from the accepted baseline

- The existing original test suite remains **9 passed**, as executed previously; it was not rerun just to produce another pass.
- The final new research suite is **14 passed in one final suite execution**; incremental development logs are also retained. Checks cover passive logging invariance, unchanged RNG states, parameter equality, complete client-round rows/NA semantics, cloned-state independence, matched intervention counts, disjoint evaluation records, mixed-support quotas, effective model intervention, identical sham trajectories, and analytical counterexamples.
- `experiments/results/logged_reference/invariance.json` verifies that passive tracing produces **bitwise-identical** final parameters to the preserved WP0 canonical seed42 model and records **200** client-round events.
- The causal simulator is separately labeled and is **not claimed identical to the accepted pipeline**. It intentionally changes data construction, preprocessing and random-stream organization to remove confounding. The accepted BRAE/DATT/weighting functions and thresholds are reused.
- A source-only packaging smoke initially failed because the runner assumed `.git` existed. The failure log is retained as `kaggle_packaging_smoke.log`; the failed first ZIP is also retained. Metadata handling was corrected without changing the learning algorithm. The corrected archive verifies all 30 file hashes and successfully runs a seed999 smoke scenario without `.git`; this smoke is excluded from scientific summaries and the held-out seed set.

## Design and estimand

The source is scikit-learn's 1,797-record optical-digits subset, not the full 5,620-record UCI dataset. We split 1,347 training and 450 test records before fitting standardization. The scaler uses training records only. Ten clients each receive exactly 100 disjoint training records; unused training records do not enter local SGD. Test labels 8/9 form the minority utility subset (88 records per split in these runs). These client groups are label-distribution constructs, not demographic groups or natural devices.

Minority clients (one or two) are defined before outcomes. They are always honest; simulated attackers are sampled from majority clients. The first eligible natural minority rejection in rounds 5–15 triggers paired branches, with client-index tie breaking and an honest retained majority donor. We clone global parameters, contribution-age counters and DATT fleet state before aggregation. Local SGD optimizer state is recreated per call, as in the baseline. Client-round keyed random scopes fix local initialization, shuffling and attack randomness; availability and telemetry are fixed exogenous arrays.

Arms: (1) natural reject, (2) include that honest target once, (3) include it while removing one retained honest majority donor, preserving client/record count, and (4) disable filtering from the intervention onward. Arm 4 changes multiple rounds and the budget: it is a diagnostic, not an isolated treatment or deployable defense.

All ten clients receive shadow model calculations each round in isolated RNG scopes. They enter the fixed full-client scoring cohort but not actual aggregation unless selected. Primary rejection is measured in this diagnostic cohort; actual-policy rejection is separately measured only when the target enters BRAE in both branches. Uniform weighting isolates the model pathway; staleness weighting additionally changes contribution-age effects. PFL and DP perturbations are disabled in the initial causal isolation pilot. Baseline thresholds remain MAD beta 3 and cosine minimum −.3.

Primary endpoint: `R_reject(t+10) − R_include(t+10)`, and the analogous matched-swap contrast; positive indicates amplification. The before-execution protocol records .1 as a practically interesting difference, but these small grids do not power an equivalence conclusion at that margin. Secondary analyses examine horizons 1–10, distance/cutoff geometry and held-out minority-label accuracy.

## Findings

No-attack actual BRAE rejection rates, averaged per configuration, then within seed, then across five seeds:

| Grid | Honest majority | Honest minority |
|---|---:|---:|
| v1 | .0345 | 1.0000 |
| v2 | .0336 | .9394 |
| v3 | .0350 | .8964 |

This is a strong static filtering disparity in the constructed setting. It is not a discovery that honest non-IID outliers can be rejected; existing work addresses that issue.

At horizon 10, **all 240 paired inclusion/swap contrasts are zero**. Across all ten horizons there are 2,400 dependent scenario–arm–horizon contrasts: **nine** are nonzero, **three positive and six negative**. Actual-policy rejection changes in **seven of 2,264** jointly evaluated contrasts. Missing operational evaluations are not encoded as accepted clients. These are descriptive counts, not independent Bernoulli trials or a confidence bound for a general null hypothesis.

Mean future full-cohort rejection differences:

| Grid | Reject − include | Reject − swap |
|---|---:|---:|
| v1 | .00000 | .00000 |
| v2 | .00167 | −.00167 |
| v3 | −.01000 | −.00500 |

One-round interventions do change parameters (explicitly tested) and later geometry, so the null retention contrast is not due to a no-op intervention. In v1 the mean future distance difference (reject minus include) is .02543 and the mean normalized-margin difference is .07877, but rejection remains saturated. V2/v3 show smaller heterogeneous geometry effects. A changed score alone is insufficient for a sustained rejection-feedback claim.

No-attack horizon-10 minority-label accuracy under repeated filter disabling is .2398, .4045 and .5909 in v1/v2/v3; one-round inclusion gives .0000, .0426 and .0466. This suggests substantial underlearning under continued filtering, but the disabled-filter diagnostic simultaneously changes selection and update budget. Under attack it also removes the defense. It is not a fair mitigation comparison.

The exported figure `paper/figures/pilot_summary.pdf` and CSV files under `analysis/pilot_results/` are generated directly from raw logs by `analysis/analyze_pilot.py`. Error bars and pooled p-values are intentionally absent; the small reused-seed grid does not support pretending that thousands of dependent rows are independent evidence.

## Analytical checks

Equal-curvature quadratic objectives have model-independent gradient gaps, so non-IID optima do not universally imply growing discrepancy. Also, subtracting a common global vector preserves coordinate-wise-median distances and their MAD cutoff mathematically. Full-model cosine is not translation invariant. A numerical check leaves distances unchanged but changes cosine filtering under a common shift. This is a filter property, not a claim that arbitrary neural-network translations preserve predictions. Future delta ablations must distinguish the unchanged distance component from changed directional screening.

## Related-work verification and novelty constraints

- [Fair detection of poisoning attacks on non-IID data](https://pubmed.ncbi.nlm.nih.gov/36619003/): journal metadata/abstract verified. The [authors' six-page earlier conference manuscript](https://crises-deim.urv.cat/publications/pdf/id/1129) was accessible and directly addresses minority-client exclusion with microaggregation and mixture models. Full journal text was not successfully retrieved. Static honest exclusion cannot be claimed as new.
- [Learning from History (ICML 2021)](https://proceedings.mlr.press/v139/karimireddy21a.html): official proceedings abstract verifies failures without attackers and time-coupled attacks. This limits claims that temporal robust-learning failures are unexplored.
- [Bucketing (ICLR 2022)](https://arxiv.org/abs/2006.09365): author/arXiv and institutional records verified at abstract level; heterogeneous Byzantine robustness is established prior work. No faithful comparator implementation is claimed here.
- [ConTaFL](https://researchers.mq.edu.au/en/publications/federated-learning-with-noisy-and-imbalanced-data-a-contrastive-r/): author-institution abstract and citation metadata verified; directly overlaps tail-aware selection and rehabilitation. Linked full text returned 403. It has not been implemented or numerically compared.
- [DeMoA (ICML 2026)](https://proceedings.mlr.press/v306/otsuka26a.html): official proceedings abstract verifies cached momentum for partial participation; a relevant systems comparator, not an already reproduced baseline.
- FLAURA surfaced in primary publisher search results, but direct full-text access was blocked. TAFL remained supported by secondary records in this search session. Neither is treated as a fully verified, implemented comparison in the manuscript.

These findings make a generic fairness threshold, rehabilitation mechanism or recurring non-IID false-positive observation an inadequate novelty claim. A causal characterization would need a reproducible nontrivial effect beyond these known issues; the current endpoint does not establish one.

## Manuscript, authors and next steps

`paper/main.tex` now uses the user’s revised follow-up author order: **Muhammad Umar Farooq; Hasaan Ahmed; Fatima Tariq; Muhammad Ahmed Nasir**, all with the Department of Artificial Intelligence, University of Management and Technology, Lahore, Pakistan affiliation. All four supplied emails are now included, including fatima-tariq@umt.edu.pk and ahmadawam684@gmail.com. Historical ASFL-IoT citations retain their original authors. The draft contains supported background, related-work boundaries, the explicit controlled protocol, measured exploratory results, mathematical checks and limitations. The hypothesized feedback figure remains marked UNVERIFIED. It must not be submitted as proof of a validated feedback mechanism.

The optional cross-environment package is `experiments/kaggle/replicate_pilot.ipynb` plus `asfl_exclusion_research.zip`. The ten prospectively held-out seeds `[2,3,5,11,13,17,19,23,29,31]` have now completed locally; they must no longer be described as unused. The notebook has not run on Kaggle. **Neither GPU nor Kaggle is required for this SmallMLP workload.** The user prefers local CPU execution; Kaggle is optional for replaying the same seeds in a different software environment. Larger natural-device datasets or image models may later justify a GPU request after runtime benchmarking.

Before a defensible submission: a fixed next protocol with adequate power; longer-horizon/trigger sensitivity; real IoT data with natural client identities and leakage audit; faithful published comparators; and a clear decision whether the contribution is a causal mechanism or a carefully scoped negative measurement study. The present evidence does not justify inventing a mitigation, declaring novelty or guaranteeing conference acceptance.

Commands are directly runnable from the repository root:

```sh
.venv/bin/python -m pytest -q experiments/pilot/test_research.py
.venv/bin/python experiments/pilot/log_reference.py
.venv/bin/python -u experiments/pilot/run_pilot.py --config experiments/configs/pilot_v1.json --out experiments/results/NEW_V1 --device cpu
.venv/bin/python -u experiments/pilot/run_pilot.py --config experiments/configs/pilot_v2.json --out experiments/results/NEW_V2 --device cpu
.venv/bin/python -u experiments/pilot/run_pilot.py --config experiments/configs/pilot_v3.json --out experiments/results/NEW_V3 --device cpu
.venv/bin/python analysis/analyze_pilot.py
tectonic --keep-logs --outdir paper/build paper/main.tex
```

Run directories must be new; existing output directories are refused. The fixed-name reference-log directory likewise must not already exist if rerunning its helper. Raw failures are retained. No source was pushed or externally published.

## Final artifact checks

The final research suite reports **14 passed in 4.11 seconds**. Final IEEEtran compilation succeeded; the five-page PDF, measured figure and author block were rendered and visually checked. No overfull boxes or unresolved citations remain; nonfatal spacing/font fallback warnings are retained in the build logs. Notebook code cells parse and the full notebook schema validates using cached nbformat 5.11.1 (the first attempted runtime lacked nbformat; validation reused the cache without modifying the experimental environment).

The final private-upload bundle is 44,170 bytes, SHA-256 `8f8cb5920352bd82f37bec60201a013e325595097d89fdc885b9f82a4923f259`. Its corrected no-Git packaging smoke completed in 3.35 seconds. Run-specific source snapshots for all three scientific grids match their recorded hashes. Final accepted-source verification found no changes to original package code, original tests or archived results; only the research branch's `.gitignore` differs among originally tracked files. Original `main` remains at the accepted SHA. No push or publication was performed.


## Completed local new-seed extension

At the user’s request, resources were checked first: Apple M2, 8 CPU cores, 8 GiB RAM, reported system memory-free percentage 43%, about 25 GiB free disk and load average 3.85. Prior process memory use was roughly 350 MiB. These observations supported a sequential local run, without requiring Kaggle. The raw check is `experiments/results/heldout_cpu_resource_check.json`.

The preselected ten new seeds completed all **120 configurations**, with **120 eligible triggers**. The numerical engine hashes match the earlier shared-label grid; configuration parameters are identical except seed list and status description. This is new-seed evaluation on the **same environment**, not independent-environment replication. The exact configuration is `experiments/configs/heldout_cpu_v1.json`.

Results: all **240** inclusion/swap primary contrasts at horizon 10 are zero. Across the 2,400 dependent scenario–arm–horizon contrasts, **three are positive and none negative**, confined to earlier horizons. Mean future rejection differences are **0.00083** (inclusion) and **0.00167** (matched swap). The raw positive cases are retained. These observations do not establish sustained amplification or population equivalence.

Resource measurements: **195.43 seconds** process elapsed, **192.96 seconds** grid elapsed, **373,833,728 bytes / 356.5 MiB** maximum RSS, **zero process swaps**. These are process measurements; host swap counters from before the experiment are cumulative and are not attributed to this run. No GPU was used.

Raw events, fork states, fixed schedules, data/partition provenance, source snapshots and run metadata are under `experiments/results/heldout_cpu_v1/`, with the full log in `experiments/results/heldout_cpu_v1.log`. `analysis/heldout_cpu_v1/` contains per-seed/per-configuration summaries and paired outcomes. The analysis checked all 120 data splits, equal client counts, intervention budgets, source snapshot hashes and absence of overlap with the initial seed set. The existing test suite was not rerun because the numerical code and dependencies were unchanged.

Commands actually executed:

```sh
/usr/bin/time -l .venv/bin/python -u experiments/pilot/run_pilot.py --config experiments/configs/heldout_cpu_v1.json --out experiments/results/heldout_cpu_v1 --device cpu
.venv/bin/python analysis/analyze_heldout_cpu.py
```

The manuscript now distinguishes the initial 120 configurations/five seeds from this additional 120 configurations/ten seeds. No persistent trust, threshold changes or mitigation were introduced. Continue locally whenever measured CPU/RAM requirements fit; request external compute only when a specific workload warrants it.

## CPU follow-up and supplied author emails — 25 November 2026

Fatima Tariq (`fatima-tariq@umt.edu.pk`) and Muhammad Ahmed Nasir (`ahmadawam684@gmail.com`) now appear in the IEEE author block. The earlier pending addresses were not inferred. The four-author order and shared UMT affiliation follow the user; historical citations are unchanged.

Two additional fixed CPU batches completed successfully, with raw events, schedules, partitions, final/fork states, configurations, source snapshots and package manifests retained:

| Batch | Scope | Cases | Grid / complete-process time | Peak RSS | Process swaps |
|---|---|---:|---:|---:|---:|
| `long_horizon_cpu_v1` | Ten previously evaluated seeds; two minority clients, .6/.1 label mix; uniform/staleness; no attacks/loss; horizon 50 | 20 | 146.45 / 149.39 s | 363.0 MiB | 0 |
| `operator_cpu_v1` | Five previously evaluated seeds; 30 rounds; BRAE/mean/coordinate median/20%-trimmed mean; 0/20% full-model sign-flip attackers | 40 | 40.66 / 43.71 s | 369.9 MiB | 0 |

**Longer follow-up:** all 40 primary inclusion/swap differences at horizon 50 equal zero. All 2,000 dependent scenario/arm/horizon contrasts in this narrower grid equal zero. All 20 scenarios' first ten horizons match the preserved new-seed outputs exactly. These reused seeds and restricted setting do not establish population equivalence or rule out other mechanisms. The code now explicitly records the terminal `primary_horizon` and `delta_*_primary`, while `delta_*_h10` always refers to horizon 10. Prior results were not rewritten.

**Operator context:** round-30 mean global / minority-label accuracy, as percentages across five seeds:

| Attack fraction | BRAE | Mean | Coordinate median | Trimmed mean |
|---|---:|---:|---:|---:|
| 0 | 90.67 / 65.45 | 94.31 / 87.50 | 92.00 / 75.23 | 92.58 / 78.18 |
| .2 | 92.09 / 75.23 | 9.82 / 50.23 | 89.38 / 64.77 | 89.82 / 68.18 |

The manuscript and exported CSV give sample standard deviations across seeds; paired seed contrasts are also retained. Standard averaging performs better without attackers but collapses under this sign flip. No other attack robustness or general superiority is established. Full-model sign flip is the original `-3*parameters` operation, not gradient negation. Median averages the central pair for even cohorts; trimmed mean removes two values per tail per coordinate, fixed across both attack conditions. These operators adapt definitions in [Yin et al., ICML 2018, Definitions 1–2](https://proceedings.mlr.press/v80/yin18a/yin18a.pdf) to multi-epoch local models. They do not reproduce that paper's GD procedure, attack, assumptions or guarantees. Diagnostic BRAE rejection in comparator event files is not comparator selection; for nonlinear operators `retained` means supplied to aggregation and scalar weights are absent. No mitigation or BRAE threshold change was introduced.

Validation: the 14 research checks passed in 9.72 s after the reporting change; two added operator checks passed in 2.68 s. Snapshot/config validation and the exact 20-case prefix check passed. Accepted source, original tests and archived results still have no diff against the original SHA. The original nine-test suite was not rerun. Runs, analysis and manuscript compilation exited zero. The new six-page PDF was rendered and visually checked on pages 1, 5 and 6, including emails, table and bibliography. The first build had a 1.45-point overfull vertical box from automatic reference balancing; its log is retained. An explicit IEEEtran reference-column break removed it. The final build has no overfull boxes or unresolved citations; nonfatal underfull/font warnings remain in `paper/build/followup_final_build.log`. The final sixth page was rendered again and checked.

**Acquisition blocker:** the official [UCI HAR archive](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones) download timed out at 600 seconds after approximately 6.9 MB. Curl began a retry, replacing its partial output; that retry was stopped and its incomplete 192,512 bytes retained. Static and legacy endpoint Range probes returned 200 rather than 206. ZIP validation failed explicitly (`AssertionError: Download is not a ZIP`, exit 1). Logs, headers and `data/uci_har/acquisition_status.json` retain the failure. No incomplete sensor data entered experiments. GPU availability cannot resolve this acquisition issue.

Next sensor protocol, still **unexecuted**: preserve official subject-disjoint train/test splits and their window-overlap boundary; use subject IDs as natural clients; define statistical minority groups from training data before model outcomes; report all no-trigger cases. Do not silently substitute random window splits or equate training-user task-label accuracy with held-out per-user accuracy. A usable sensor download, faithful heterogeneous-robustness comparators, donor/trigger sensitivity and a defensible novelty assessment remain necessary before submission. The present evidence supports continuing falsification, not inventing a positive mechanism.

Additional commands executed from the repository root (stdout/stderr retained beside results):

```sh
.venv/bin/python -m pytest experiments/pilot/test_research.py -q
/usr/bin/time -l .venv/bin/python -u experiments/pilot/run_pilot.py --config experiments/configs/long_horizon_cpu_v1.json --out experiments/results/long_horizon_cpu_v1 --device cpu
.venv/bin/python -m pytest experiments/pilot/test_operators.py -q
/usr/bin/time -l .venv/bin/python -u experiments/pilot/compare_operators.py --config experiments/configs/operator_cpu_v1.json --out experiments/results/operator_cpu_v1
.venv/bin/python analysis/analyze_followup_cpu.py
tectonic --keep-logs --outdir paper/build paper/main.tex
pdftotext paper/build/main.pdf paper/build/main.txt
pdfinfo paper/build/main.pdf
pdftoppm -f 1 -singlefile -scale-to 1500 -png paper/build/main.pdf paper/build/followup_page1
pdftoppm -f 5 -l 6 -scale-to 1300 -png paper/build/main.pdf paper/build/followup_final
```

New maintained source: two fixed configurations, `experiments/pilot/compare_operators.py`, `test_operators.py` and `analysis/analyze_followup_cpu.py`. New outputs: two raw run directories/logs, `analysis/followup_cpu_v1/` CSV/JSON validations and `paper/figures/followup_cpu_summary.pdf/png`. Existing causal runner, manuscript sections, bibliography and author instructions were updated. No push, publication, trust feedback or baseline modification occurred.

## Submission-readiness review — 25 November 2026

**Decision: not final and not ready for conference submission.** There is a reproducible exploratory audit, not a demonstrated model-mediated-exclusion mechanism. A negative result can support a measurement paper if its scope, sensitivity and contribution are established; the present evidence is insufficient for that claim too. No acceptance prediction is warranted without a target venue and completed review.

Review performed against manuscript sources, the causal simulator, analysis script, original test and reproduction logs, discrepancy register and all six batch manifests. Source-snapshot hashes and saved configuration hashes verified for `pilot_v1`, `pilot_v2`, `pilot_v3`, `heldout_cpu_v1`, `long_horizon_cpu_v1` and `operator_cpu_v1`; all have complete status and exit 0. The batches total 300 configurations/runs, not 300 independent replications. Accepted source/tests/archives still have no diff against the baseline. Rechecked raw primary summaries: 480 initial/new-seed horizon-10 inclusion/swap contrasts are zero; 40 focused horizon-50 contrasts are zero. No experiments or tests were rerun for this review, and no LaTeX compilation or PDF rendering was performed.

A new diagnostic from the preserved long-horizon outcome CSVs makes the ceiling problem explicit: each reject/include/swap arm has **996 rejections in 1,000 target follow-up evaluations** (20 scenarios × 50 horizons). These are dependent records, not binomially independent observations. The zero paired differences cannot support a well-powered general absence claim. This finding was added to the manuscript limitations without rebuilding the PDF; its source is newer than the existing PDF.

| Review area | Current evidence | Requirement before submission |
|---|---|---|
| Operational reference | Canonical accuracy .92 and macro-F1 .9183967673 reproduced; logging invariance checked | Preserve separately from corrected evaluation; do not pool its metrics with causal pilots |
| Claimed mechanism | Static selection disparity; sparse early effects; no sustained measured rejection contrast | Either establish an independently reproducible mechanism or frame a bounded negative measurement contribution; do not search indefinitely for favorable settings |
| Endpoint sensitivity | Near-saturated target rejection; actual and shadow endpoints distinguished | Fix a training/calibration-only sensitivity protocol before new outcomes, including continuous margins, donor/trigger sensitivity and a random-exclusion control; keep primary endpoints fixed and report null/no-trigger cases |
| IoT validity | Digits with constructed label groups only; HAR acquisition failed | At least one natural subject/device dataset with train/test leakage audit and natural client mapping; incomplete downloads are unusable |
| Asynchronous validity | Contribution-age weights and round-based participation; no delayed-model arrival queue | Narrow claims/title to the inspected simulator, or separately evaluate a clearly labeled delayed-upload model; do not describe existing pilots as physical asynchronous deployment |
| Novelty and comparators | Static minority rejection and temporal robust-learning failures already studied; basic coordinate operators adapted | Inspect directly relevant full papers and compare suitable methods faithfully under compatible assumptions, or justify exclusions; novelty remains unresolved |
| Uncertainty and experimental design | Small reused seed sets; descriptive seed statistics | Define independent seed as the experimental unit, account for paired conditions and multiple endpoints, and plan precision/power; no round-level pseudo-replication or zero-variance equivalence claims |
| Reproducibility | Raw events, snapshots, config/data/schedule hashes and failed acquisition retained | One replay in a clean environment, resolve/document bundled pandas RECORD differences, and prepare a coherent versioned research artifact; GPU/Kaggle is not mandatory |
| References and manuscript | Modular IEEE sources, provisional title, explicit limitations | Verify remaining full texts and original accepted-paper proceedings metadata; remove internal planning prose and resolve contribution/title only after evidence is fixed |

**Recommended research direction:** continue as an implementation-grounded measurement/falsification study. Do not develop a mitigation or add persistent trust. Complete natural-data validation and a narrowly specified sensitivity/control batch before enlarging the computational budget. If findings remain null, report them and narrow the claim rather than tuning until a positive outcome appears. A provisional alternative framing is “Auditing Honest-Minority Rejection in Byzantine-Robust Federated Learning”; retain the present title as provisional until the research question is resolved.

**Author input:** target conference/workshop and deadline are needed to judge scope, page limits and submission rules. The original paper's final DOI/proceedings record should be supplied if the authors already have it; current bibliography transparently marks that metadata pending. CPU remains adequate for the implemented SmallMLP workloads. If official HAR acquisition continues to fail, the authors can obtain its original ZIP through their own browser; any received archive must be validated and hashed before use. No payment, GPU rental, upload, push or submission is presently required.

The user delegated technical planning/internal review; routine decisions do not require another supervisor approval. Do not invent a formal supervisor credit. Publication disclosures are separate from credit: [IEEE's stated policy](https://ieee-cas.org/publications/using-ai-generated-content-ieee-article) requires acknowledgment of generated content with the system, affected sections and extent of use; its editing-only exception does not describe all work performed here. Final wording must match actual use and the selected venue's policy. The manuscript acknowledgment was not silently finalized in this review.

## Implemented donor/trigger controls and natural clients — 25 November 2026

The previously deferred controls are now implemented in `experiments/pilot/sensitivity.py`. The original accepted package is unchanged. Three trigger-search start rounds (5, 10, 15; search ends at 20), lowest/highest/uniform-random retained honest majority donors, a uniformly randomized honest omission and an exact sham are evaluated. Random omission acts on the natural kept set augmented with the target, can omit the target itself, and matches natural rejection's client count. This is an oracle causal diagnostic, not a defense. No threshold or persistent trust change was introduced. Source snapshots preserve each run's exact harness, including the dimension-only generalization of `SmallMLP` construction in the separate causal simulator.

**Acquisition and selection:** the official HAR download was retried without overwriting its prior failed attempt. After 13,221,888 bytes its slow retry was stopped when an alternative natural-client source was fully acquired; its partial archive/logs remain unused. A 4,259,840-byte incomplete Spoken Arabic Digits archive was likewise stopped and retained. The 639-KB UCI batteryless-wearable archive was downloaded and CRC-validated, but its README identifies anonymized **trials**, not recoverable people; it was excluded from subject-client experiments before training. We do not infer people from trial filenames. These acquisition decisions preceded FSDD model outcomes.

The fully acquired [Free Spoken Digit Dataset](https://github.com/Jakobovski/free-spoken-digit-dataset), commit `26eb9aaf76e81b692f806f9140c2d2777410d7a1`, provides 3,000 utterances from six explicitly named speakers. Its source ZIP and derived features are hashed; all archive members pass CRC validation. Each natural speaker is a client, with ten training utterances per label (100 total). Recording indices 0–4 are test and 5–49 training, following the source README. Thus 300 test utterances are recording-disjoint but **not speaker-disjoint**. Test utterances of the designated speaker measure its own held-out utility. This is a real audio client benchmark, not a wearable-IoT deployment.

Features are 32 log-mel means and standard deviations, fixed before outcomes; normalization is fitted on training utterances only. The single minority client is selected by greatest standardized full-training centroid distance from the fleet centroid, with deterministic ties. This design selects `lucas` in the evaluated cohort; no demographic inference is made. It does not manufacture label skew: all speakers retain all ten labels equally. The FSDD simulator overrides inherited digit partition settings; `partition_mode`, `minority_label_fractions`, `majority_label_fraction` and digit-label utility settings in the inherited JSON are inactive for this dataset. Actual speaker mappings, per-file split membership, sample indices, feature/scaler values and the changed speaker-utility definition are recorded in each provenance file and verified by tests. Do not interpret those inherited JSON keys as label manipulation.

The fixed digit control grid uses seeds `[2,3,5,11,13]`, two weights and three trigger starts (30 cases). The natural v1 grid uses fresh seeds `[101,103,107,109,113]` under the same sensitivity design (30 cases). After inspecting v1, a separate prospectively fixed extension uses `[127,131,137,139,149,151,157,163,167,173]`, trigger start 10 and primary horizon 30; horizon 10 is secondary. It changes seeds and follow-up length, not thresholds, speaker grouping or training. Both natural stages reuse the same six-speaker cohort and are not independent-population validation.

Validation before these runs: the 14 existing research checks and two new control checks passed together (**16 passed in 5.87 s**); two new natural-data checks passed (**2 passed in 3.14 s**). Checks cover random-stream isolation, deterministic donor selection, correct counts, possible random omission of the target, explicit speaker IDs, official utterance split, no train/test file overlap, equal local budgets, finite features and matched shadow training. All original baseline tests were left untouched and not rerun. All prior outputs and acquisition failures remain retained. No LaTeX compilation or PDF rendering was performed.

**Measured outcomes:**

| Batch | Cases / seeds | Primary horizon | Zero / positive / negative primary contrasts | Complete process time | Peak RSS |
|---|---:|---:|---:|---:|---:|
| Digit controls | 30 / 5 reused | 10 | 150 / 0 / 0 | 86.26 s | 357.7 MiB |
| Natural speakers v1 | 30 / 5 new | 10 | 135 / 15 / 0 | 53.94 s | 372.2 MiB |
| Natural speakers v2 | 20 / 10 further new | 30 | 100 / 0 / 0 | 96.88 s | 378.2 MiB |

Each case has five non-sham comparisons; these are not independent trials. All 80 cases have eligible natural rejection triggers; no no-trigger cases were removed. All shams match exactly. Client-count checks pass for every matched arm. Random omission selected the target in four digit, two speaker-v1 and two speaker-v2 cases; each then matches natural rejection's final parameter hash. Ten digit trigger-start-5 scenarios match all ten horizons of the saved reject/include/lowest-donor-swap paths exactly, validating the harmless dimension generalization against earlier results.

Natural v1 inclusion has two positive horizon-10 contrasts, **both from seed107 with uniform weights**, at trigger starts 10 and 15. The other inclusion contrasts are zero. Mean primary contrasts over 30 cases are .0667 include, .1333 swap-lowest, .0667 swap-highest, .1000 swap-random and .1333 random-exclude. Effects concentrate in one seed; random omission also responds to donor identity. No general mechanism follows from this small reused-speaker cohort.

Natural v2 was fixed after inspecting v1 and tests new seeds rather than new people. Its **100 secondary horizon-10 contrasts are also zero**. Across its 3,000 dependent horizon contrasts, 30 are positive and four negative, with mean future differences .00833 include/random-exclude/highest/random donor and .01000 lowest donor. All primary horizon-30 differences are zero. Inclusion still gives mean designated-speaker utility gain .0230 at horizon 30, while mean reference global and designated-speaker accuracy are .7895 and .3780; the pooled average is conditional on these trigger cases and is not an independently standardized recognition benchmark. Rejection and utility are different endpoints.

The correct research update is that **natural clients and the missing controls have now been exercised**, not that the hypothesized mechanism is validated. Native label supports were retained. Initial speaker effects are isolated and fail to recur at the extension's endpoints. Broader populations, actual wearable data, delayed-upload semantics, stronger faithful comparators and appropriately powered inference remain unresolved. No mitigation is justified yet. The earlier readiness review above is historical; its “no natural clients” gap is partly addressed by known-speaker audio, while its wearable/deployment and population-validity concerns remain.

Commands executed (each experiment's stdout, stderr/resources, status, config/source hashes and immutable source snapshot are retained):

```sh
.venv/bin/python -m pytest experiments/pilot/test_sensitivity.py experiments/pilot/test_research.py -q
.venv/bin/python -m pytest experiments/pilot/test_natural.py -q
/usr/bin/time -l .venv/bin/python -u experiments/pilot/sensitivity.py --config experiments/configs/sensitivity_cpu_v1.json --out experiments/results/sensitivity_cpu_v1
/usr/bin/time -l .venv/bin/python -u experiments/pilot/sensitivity.py --config experiments/configs/natural_fsdd_v1.json --out experiments/results/natural_fsdd_v1
/usr/bin/time -l .venv/bin/python -u experiments/pilot/sensitivity.py --config experiments/configs/natural_fsdd_v2.json --out experiments/results/natural_fsdd_v2
.venv/bin/python analysis/analyze_sensitivity.py
.venv/bin/python analysis/analyze_sensitivity.py --batches sensitivity_cpu_v1 natural_fsdd_v1 natural_fsdd_v2 --out analysis/sensitivity_controls_complete_v1
```

Natural-feature extraction actually ran as `build_cache(Path('data/fsdd/source.zip'), Path('data/fsdd/features_v1.npz'))` through the isolated Python environment, after ZIP CRC validation; it cached all 3,000 files. Its file-level waveform hashes, exact source commit, archive hash, extractor hash, feature hash and official split rule are in `data/fsdd/features_v1.json`. Source archive acquisition commands/logs and excluded-trial rationale are under `data/`. The first two-batch analysis is retained under `analysis/sensitivity_controls_v1/`; the full three-batch audit, paired horizons, seed means, donor assignments and validations are under `analysis/sensitivity_controls_complete_v1/`. Existing outputs were not overwritten. All three runs and both analysis executions exited zero. CPU experiment process time totals 237.08 seconds; every batch has zero process swaps. No GPU, push or manuscript build occurred.

## Tracked publication plan and frozen precision follow-up — 25 November 2026

The authoritative checkpoint tracker is `../research_docs/PUBLICATION_PLAN.md`, linked from both instruction files. Seven foundation/execution checkpoints passed; six research/submission checkpoints remain open or partial. The tracker states evidence, pass conditions, conditional scope routes, exact next actions and user-only finalization inputs. Completed experimental execution is not a validated contribution or an acceptance prediction.

The next checkpoint was actually followed: a fixed 29-new-seed/58-case conditional precision audit, specified before outcomes, reuses the same FSDD cohort, two weights, trigger start 10, horizon 30 and controls. Its config SHA is `a68214633086b5a6e22ac7f7716989ccf1514f0f6900ea532703a3bcafebd358`. There were 57 triggered cases and one retained no-trigger case (seed366273169/uniform). Of the 285 observed primary contrasts, 29 are positive and 256 zero. Five inclusion contrasts are positive, from three seeds, including uniform-weight effects. Thus the earlier all-zero extension is a fact about that seed set, not a general absence result.

The primary precision event was any nonzero endpoint contrast across all five comparisons and both weights within a seed. Seven of 28 complete seed families have this event; the remaining seed lacks one eligible trigger. The frozen missing-condition rule prevents a full-protocol confidence bound/precision pass. It was not repaired, replaced or coded as zero, and no seeds were added after outcomes. Failure of this conservative sufficient criterion does not establish a mean effect greater than .10.

The first analysis already reports `precision_pass=false` and a null bound, but its available-case seed descriptives could mix complete and incomplete families. The checked analysis explicitly flags completeness and restricts complete-family descriptives, retaining the earlier files. It does not change the frozen decision or raw outcomes. Authoritative results are under `analysis/natural_fsdd_precision_v1_checked/`; complete trajectories/paired signs are under `analysis/natural_fsdd_precision_v1_trajectories/`. Raw source/config snapshots and full events remain under `experiments/results/natural_fsdd_precision_v1/`. Ten numerical sidedness/CDF checks of the exact-binomial calculation passed; they are method checks, not confidence bounds for the incomplete sample.

The CPU process completed in 295.77 seconds, peaked at 359.9 MiB and had zero process swaps. Both analysis versions and the trajectory audit exited zero. No unchanged original tests were rerun, and no manuscript compilation/rendering, push or GPU use occurred. Current total is ten batches/438 configurations or runs, not independent replications.

The closest fair-detection journal text was also acquired through the public Europe PMC full-text API after a retained 30-second timeout; a 90-second retry produced valid XML with matching title/DOI. Methods inspection confirms protected-attribute microaggregation and density-based GMM/EM and DBSCAN alternatives. This removes an access blocker, not the remaining reproduction or novelty work. The source XML, extracted text, SHA and acquisition logs are under `../research_docs/evidence/literature/`. The ICLR bucketing primary methods were inspected too; its full optimization uses worker momentum, so a local-model wrapper alone would be an adaptation. See the plan's source-review notes; no new superiority claim follows.


## P09–P12 review snapshot, 25 November 2026

Authoritative summary: `../research_docs/P09_P12_REVIEW.md` (workspace parent, reached as `../../research_docs/` from this analysis folder). The old fixed29-seed precision non-pass remains. A distinct frozen160-seed uniform availability-aware follow-up completes154 triggers/six no-trigger; primary random-swap mean .14935, conservative95% CI [.06289,.22541], width .16252 meets its fixed .20 criterion. All23 positive primary cases support a shared-model path in this simulator; random-omission specificity is unresolved (paired exploratory contrast .03896, CI [-.01574,.08984]). New analysis/raw outputs are under `fsdd_availability_confirmation_v1` and `fsdd_confirmation_audit_v1`.

The separate50-run common-gradient comparator study instantiates published clipping/momentum and bucketing/momentum cores with explicit adaptations; raw outputs, SDs, hash/budget checks and attack failures remain. ConTaFL full text is now reviewed; no new rehabilitation defense or SOTA claim is introduced. Clean official-source environment:33 packages,23779 hashed entries, zero discrepancies; canonical and positive speaker replay exact;16 tests passed. Twelve scoped checkpoints pass; P12 remains for human critique, Overleaf/venue checks and approval. No local manuscript build, upload or push. Local artifact identity is its SHA256, not the unchanged accepted Git HEAD.


## Scientific strengthening after RC1

Current authoritative report: workspace `research_docs/STRENGTHENING_REPORT.md`. New fixed confirmation512seeds/domain,1024configurations, has both criteria unmet. FSDD meanZ .12484375 with joint interval[-.01134968,.26103718]; WISDM .0140625 with interval[-.09857816,.12670316]. Exact control-mixture, all-client balanced omission and cohort-input factorial analyses strengthen the audit but do not establish a general exclusion mechanism. New20-user eligible WISDM data are known-user blocked recordings. No optional expansion or altered primary decision. Raw/source/log/audit artifacts remain under experiments/results and analysis; RC1 is preserved. Source baseline, thresholds and trust semantics unchanged; no GPU, push or TeX build.
