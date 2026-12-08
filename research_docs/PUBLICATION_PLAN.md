# Publication plan and checkpoint tracker

## 8 December 2026 — VFAST journal extension

J00–J01 prepared the matched estimand and audited MotionSense after the
official WISDM acquisition timed out. J02 completed eight CPU development
cases and passed reverse-order exact replay. The independent audit
reproduced 73.27% mean validation accuracy and four qualifying client
observations out of 48. The frozen minimum of six was unmet. The two
held-out cohorts remain unopened, and J03–J06 remain open.

The [journal experiment plan](VFAST_JOURNAL_EXPERIMENT_PLAN.md) and
[development report](VFAST_JOURNAL_DEVELOPMENT_REPORT.md) record the active
study. Full run receipts, including the retained launcher failure, are kept
under local `evidence/vfast_journal_v1/`. The dated entries below record the
state at their respective checkpoints.

## 3 December 2026 — Workspace cache cleanup

Removed four regenerated `__pycache__` directories from the ASFL-IoT source checkout (about 96 KiB allocated). No source, environment, dataset, experiment output, log, manuscript, archive, or Git object was deleted. The workspace remains about 8.2 GiB; its largest components are research archives (2.4 GiB), `.git` (2.3 GiB), the ASFL-IoT checkout (1.7 GiB), and two Python environments (1.8 GiB combined). Those are retained research materials or active environments, not safely classifiable as irrelevant.

The historical `Blockchain Final Idea.pdf` was checked against the active standalone manuscript. It is an unverified proposal about model-mediated exclusion; the current paper instead measures binary rejection traces against matched omission accuracy costs and does not cite or use the proposal's results. The PDF was removed as requested. All current RC1–RC6 research archives remain relevant to reported measurements or reproduction and were retained. Neither Git repository has commits ahead of its GitHub upstream. The outer repository has 71 unreachable Git blobs totaling 2,343,030,520 logical bytes; 58 are exact copies of workspace files, including the preserved archives. The remaining 13 small historical objects total 176,156 bytes. Git metadata is read-only in this environment, so those duplicate objects could not be pruned here; no Git objects were changed.

## 29 November 2026 — Annotated conference review response

The active title is **What Binary Rejection Traces Reveal About Client Accuracy Costs in Federated Learning**. The source revision brings the observed archive range, plain-aggregation estimates, and earlier natural-trigger design into the ICIT manuscript. It specifies how the fork implements forced omission, states the held-out loss comparison for the selected pair, and cites Chen et al. (PVLDB 2024) on contribution estimation. The high-reference-accuracy strata now show both the total observation counts and the numbers of qualifying costs.

The archive reconstruction read all 64 frozen BRAE cases. The 384 rows produce 198 equivalence groups, including 36 repeated groups with 222 observations. Median/maximum within-group accuracy-cost ranges are 0.7957958/20.4102564 percentage points across repeated groups. The selected pair's shared 360-bit trace contains 55 focal rejections and 305 retentions. Its own-minus-peer cross-entropy differences are 0.8434347 and 0.9378985. These retrospective summaries leave all frozen endpoints intact.

The PDF review recommends weak reject for an unspecified regular track. The source revision addresses scope and reporting. Stronger telemetry comparisons, prospectively measured accuracy after natural rejection, additional full-trace transfer, and training-stage sensitivity remain open. The historical natural-trigger FSDD experiment primarily measured later rejection. The high-reference-accuracy UCI-HAR strata are descriptive and leave convergence effects unresolved.

The next substantive question is whether continuous measurements improve prediction of the archived omission-cost target. The event records already contain distances, cosines and weights. A pilot should define when each feature becomes available, compare with simple prevalence and binary-only baselines, and split by seed family and separately by cohort. Held-out test loss is an outcome and cannot serve as an input. With four known cohorts, cohort holdout tests transfer within the fixed panel.

The refreshed standalone source and modular ZIP in submission_icit_revision_v5 use the existing scientific evidence. No new training or local TeX build. Overleaf six-page layout, reviewer artifact delivery and author approval remain open.

## 29 November 2026 — Editorial revision

The active ICIT manuscript is **Client Accuracy Costs under Identical Rejection Traces in Federated Learning**. The wording pass removes promotional and defensive phrasing, states the evidence and scope directly, and uses Wikipedia:Signs of AI writing as editorial guidance. Equations, table cells, figure, authors, results, and 17 cited references were checked against the preceding revision. The current modular source ZIP is `submission_icit_revision_v4/overleaf_icit_revision_v4.zip`. The refreshed standalone file contains the same manuscript. The existing reviewer archives supply its scientific evidence. The revised PDF awaits the Overleaf layout check.


## 29 November 2026 — Complete binary trace study and storage cleanup

The current ICIT manuscript is **Identical Rejection Traces Can Conceal Different Client Accuracy Costs**. See [BINARY_TRACE_RESULT.md](BINARY_TRACE_RESULT.md). The archived BRAE witness has identical360decision traces and held-out indices, but costs1.23 and21.64 percentage points. Any deterministic trace-only estimator has worst-case absolute error at least10.21 points on this pair. There are four archived mixed-label classes. A frozen new24-case BRAE study has78/144 archived trace matches and15opposite-label observations across all six new seed families. All cases and three exact replays pass. Evidence concerns the fixed cohorts and observation channel. Additional rule/data results concern summary misses rather than full-trace ambiguity. Internal recommendation is Accept for the scoped measurement contribution, with external significance judgment remaining. Do not convert this into an acceptance prediction or population claim.

Round3 standalone/Overleaf assets use the new witness figure and 17 references. The local 3.2 MiB binary-trace reviewer add-on combines with the previously verified base ZIP and reproduces the analysis. No full archive duplicated for this revision. Removed5,979 source-backed bytecode caches (about164 MiB allocated); no datasets, environments or raw scientific records removed. All18,632 prior RC6 scientific files verified. No TeX build/upload/push. Revised Overleaf PDF, reviewer access and author approval remain open.


## 29 November 2026 — Second rejection-risk response

Current ICIT title: **Binary Rejection and Client Accuracy in Matched Federated Omission Audits**. See [REJECTION_RESPONSE_ROUND2.md](REJECTION_RESPONSE_ROUND2.md). The paper now evaluates retrospective reporting completeness. The new descriptive analysis compares absolute own-omission rejection frequency, positive contrast and uniform random selection at equal budgets within each case. It includes fixed one-client-per-case sensitivity, classifies negative/zero/canceling decisions and reports test-window granularity. FLTrust shows no enrichment over matched random review at the original budgets. Absolute rejection recovers additional costs at one-per-case budgets in all four panels, while missing costs in every panel. Results use 160 archived cases and 57,600 binary decisions. Independent reconstruction and package extraction checks pass. The paper distinguishes BRAE across three datasets from FLTrust on UCI-HAR and corrects the method and table units. Earlier outcomes and protocols retain their original interpretations.

The current standalone and `submission_icit_revision_v2/overleaf_icit_revision_v2.zip` contain the revised manuscript. `reviewer_artifact_proxy_v2/reviewer_artifact_proxy_v2.zip` verifies 2,121 files and reproduces the new analysis after extraction. Both are local. PDF layout and six-page compliance await Overleaf. Reviewer delivery and author approval remain open. Strict simulated recommendation is weak accept for the bounded measurement paper. Generalization and contribution significance remain within the stated empirical scope.


## 29 November 2026: rejection-risk response completed

See REJECTION_RESPONSE.md. The current ICIT paper quantifies completeness of a positive-rejection-only accuracy review queue. Fresh UCI-HAR qualifying-cost denominators26/27 reveal15misses each, median missed costs4.15/3.53pp. New frozen16-seed FSDD and WISDM studies complete all32cases and native audits/first-seed exact replays. They yield13/21 and6/7missed qualifying costs, with moderate own-omission accuracy .5772/.7017 reported. Single-cohort external events differ from four-cohort UCI families. All48fresh margin/tolerance summaries independently verify. A vector plot shows the first lexicographic historical membership-invariant example and explicitly records constant rejection/saturation. SecondaryG and earlier asymmetry studies remain preserved in the detailed source.

Current sources have17cited references, four IEEE author blocks, two tables and one measured PGFPlots figure embedded in the standalone. A modular Overleaf ZIP and curated68MiB reviewer artifact are prepared. The artifact passes hashes, extraction-based numerical reproduction and native replay. Delivery to external reviewers remains pending author-approved submission/archival access. Internal final R1 reassessment is conditional weak accept. Novelty/significance and finite-data/model scope remain reviewer judgments. Revised six-page PDF/layout awaits user Overleaf. No local build/push/upload.


## 29 November 2026: peer review and IEEE author revision

See [MENTOR_PEER_REVIEW.md](MENTOR_PEER_REVIEW.md). The user reports that the earlier standalone draft compiled to four pages. The revised ICIT sources use four IEEE author blocks and 17 cited references. The prose now defines the specific proxy implication, distinguishes seed-family recurrence from historical contrasts, and reports prior unmet criteria in statistical terms. Source and numerical checks passed. The revised PDF awaits the user’s Overleaf layout check.

## 29 November 2026: standalone Overleaf source

`ASFL-IoT-Research/paper/icit2027_standalone.tex` contains the full focused manuscript and all 12 cited bibliography entries. Source equivalence to the modular entry point and citation coverage were checked. The Overleaf page and layout check remains pending.

## 27 November 2026: focused proxy replication COMPLETE

See PROXY_FOCUS_REPORT.md and PROXY_CONFIRMATION_PROTOCOL.md. All128 freshly frozen cases complete. Family recurrence is11/16 BRAE and9/16 FLTrust; one-sided97.5% lower bounds .413379/.298777 both exceed the frozen .10 reference (>=95% joint lower-bound coverage under IID seed draws conditional on fixed data). Each rule has15/384 strict-margin counterexamples. All-case audit of92160 horizon/101376 event rows and123648 RNG plans plus two preselected exact replays passes. No new people, general mean-amplification or security claim. New72-cell retrospective robustness audit passes; direct161280-row membership check finds23 strict historical BRAE counterexamples despite identical later whole-cohort membership, with no corresponding FLTrust whole-cohort pattern. Numerical boundary cases/first attempts retained.

Focused checkpoints1–4 COMPLETE within this empirical scope: one question, margin/identity checks, prospective replication and source integration/audits. Checkpoint5 (human Overleaf six-page/layout, current CMT rules and author approval) remains pending. Current ICIT title: “Testing Rejection as a Proxy for Client Utility in Robust Federated Learning.” Costs/calibration/donor/architecture investigations remain in the detailed source record rather than competing main contributions. The older failed decisions remain unchanged. This supports an author-review candidate, not guaranteed acceptance or first-ever algorithmic novelty. No GPU, local TeX build, upload or push.


## 27 November 2026: focused proxy-validity paper (current work)

User requested one coherent question and targeted scientific strengthening before ICIT. Current question: does omission-induced rejection sensitivity reliably indicate the same honest client's accuracy cost? Title: “Testing Rejection as a Proxy for Client Utility in Robust Federated Learning.” The compact paper drops audit-cost/calibration methods and detailed historical donor/architecture investigations from its contribution narrative; all archives/results remain preserved. Historical failed confirmation is retained with its different endpoint in limitations, not converted into a positive outcome.

| Focused checkpoint | Status/evidence |
|---|---|
|1. One question and traceable scope|DONE; compact source now concerns proxy validity, with crossed continuation as an attribution control|
|2. Margin/identity/learning-quality robustness|DONE; 72-grid retrospective analysis; independent11520-horizon-row reconstruction passes. Strict .02 boundary leaves33 BRAE/18 FLTrust counterexamples; high-reference-accuracy strata retain4/13. First numerical-format attempt preserved|
|3. Fresh prospective recurrence replication|RUNNING; frozen16fresh seed families/rule, four existing cohorts,128cases, no replacement/extensions. PROXY_CONFIRMATION_PROTOCOL.md and source/config freeze. Not new people|
|4. Integrate checked results and final source/integrity review|PENDING complete replication and independent audit/two preselected exact replays; no assumed successful outcome|
|5. Human Overleaf and submission review|PENDING; <=6-page PDF, readability, current venue instructions and author approval. No local build/upload/push|

This focused replication is explicitly authorized by the latest user request; it is not an extension of any failed old grid or an attempt to establish algorithmic novelty through run counts.


## 27 November 2026: ICIT 2027 source candidate

User selected ICIT2027 via its call poster. Official call/dates confirm14 December2026 submission and six-page IEEE two-column PDF; FL is in scope. See ICIT2027_READINESS.md. New paper/icit2027.tex is the compact self-contained candidate; main.tex preserves the detailed diagnostic draft. Added cost derivations/accounting to the source supplement and inspected generic accuracy-approximation/selective-prediction prior work. Both long and compact source/evidence checks pass; initial checker/editorial failures remain logged. No new training or result changes. Venue targeting is resolved, but layout/page count awaits user Overleaf, blind/supplement rules are unspecified, contribution adequacy and human approval remain open. No acceptance declaration, local build, new research ZIP, push or upload. The original uniform gate remains NO-GO and the new service passes only its stated engineering scope.


## 26 November 2026: alternative-method execution complete

See [ANOTHER_METHOD_REPORT.md](ANOTHER_METHOD_REPORT.md), the frozen TRIAGE_AUDIT_PROTOCOL_V2.md and TRIAGE_AUDIT_GUARANTEE.md. Two separate prospective studies complete 476 fresh seed/cohort queries on the same known people: prefix forecasting v1 fails BRAE's cost gate; forecast-or-exact triage v2 passes its separately frozen overall-query service engineering gate in both rules. BRAE covers60/60 queries with25% expected/15% observed continuation saving; FLTrust covers59/60 with75% expected/63.3% observed saving. The FLTrust miss and false below-.02 decision remain visible. These are prediction intervals over the specified IID future-query mixture, not uniform casewise or forecast-mode-only95% certificates. Exact modes pay all12 continuations. Calibration, development acquisition and oracle validation costs are reported.

Eight targeted tests, both complete238-case audits and ten selected exact replays pass. Exact fork merging and pooled-scale alternatives did not solve BRAE's cost problem. A post-hoc simpler globally calibrated fallback matches BRAE and saves more FLTrust continuations; superiority and methodological novelty are unestablished. The original half-budget uniform gate remains NO-GO, including its information-bound qualifications. Step3's new service feasibility component passes; contribution adequacy remains OPEN. Steps4–6 are not automatically launched. No new-person or larger-client validation, general exclusion mechanism or submission readiness is established. Original baseline, archived results and paper remain unchanged; CPU suffices. No GPU, TeX build, push or upload.


Updated: 26 November 2026 (Asia/Karachi). Owner of technical execution: research assistant; final submission approval: the four human authors. This is the current tracker; `ASFL-IoT-Research/analysis/PILOT_REPORT.md` retains the detailed history.

## Where we are

**RC6 diagnostic revision and transfer completed:** [DIAGNOSTIC_REVISION_REPORT.md](DIAGNOSTIC_REVISION_REPORT.md). Main question/title now concern diagnostic validity; decision table and historical supplement preserve both failed confirmation decisions. Existing BRAE post-hoc attribution counts61/286 and6/57 are independently checked. A prospectively fixed FLTrust aggregation-core study adds eight development trajectories and64 external cases on16 fresh seed families, reusing the24 evaluation people. Three new tests, all59136 branch/92160 warm-up rows and four exact replays pass. New finite counterexamples transfer (79/384 positive-T/nonpositive-U;18/384 operational costs without positive T;22/171 positive-U/nonpositive-G); all32 operational costs have positive G, a retained non-transfer boundary. Mean G=.00068917, conservative CI[-2,2], uninformative. Clean root data/numerical adaptations/no-op rounds are explicit. No old criterion is rescued or sample extended. RC1–RC5 and18058 earlier scientific payloads verify unchanged. CPU sufficed; no further batch is pending. Novelty/significance, selected-venue fit, Overleaf and human submission approval remain open; no acceptance guarantee.


**RC5 external utility follow-up completed:** [GAP_CLOSURE_REPORT.md](GAP_CLOSURE_REPORT.md) records official UCI-HAR source/rebuild verification, six development participants and24 evaluation participants, a validation-selected temporal CNN,128 crossed cases and seven exact selected replays. All cases/audits and three targeted tests pass. Rejection/accuracy contrasts disagree in the fixed panel, including35 pairs with at least.02 accuracy cost without positive rejection sensitivity. Mean G=.001337 has wide conservative bounds[-1.319968,1.322642]; no positive general amplification claim. Both old512-seed decisions remain failed. [FUTURE_WORK_AUDIT.md](FUTURE_WORK_AUDIT.md) separates existing solutions, candidate questions and genuine extensions. Current uncertainty/finite-data/uneven-learning limits are not relabeled future work. Contribution/venue adequacy and human/Overleaf submission checks remain open. CPU sufficed; no GPU needed.


**RC4 strict follow-up:** [STRICT_ACCEPTANCE_REVIEW.md](STRICT_ACCEPTANCE_REVIEW.md) fixes a non-lenient rubric and records144 new architecture/local-budget cases on16 paired seed families. All cases/trace audits and9 exact first-seed replays pass;3 new tests pass. Coverage improves but no stable positive architectural asymmetry, new participant population or utility-harm claim is established. Failed tooling and official dataset404 acquisition attempts remain preserved. Both earlier512-seed criteria remain failed. **Strict full-conference recommendation remains weak reject, not submission approval.** Contribution significance and external-validation gates remain open; no automatic new grid is pending. CPU sufficed; no GPU intervention needed.


**RC3 reviewer revision completed.** A simulated skeptical review and comment-by-comment response are in `CONFERENCE_REVIEW_RC2.md` and `REVIEW_RESPONSE_RC3.md`. Avoidable clarity/control-interpretation issues were corrected; contribution adequacy, population/architecture validation and failed primary criteria remain open. This is not an external peer review.

**Scientific strengthening is complete, with mixed results. Neither new balanced-confirmation criterion passed. The paper remains a bounded audit for critique, not an established general exclusion mechanism or approved submission.** See `STRENGTHENING_REPORT.md` for current evidence; earlier checkpoint updates below retain their historical scope.

The accepted implementation remains at `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563` on the preserved reference, with research on `codex/model-mediated-exclusion`. Twenty-one experiment batches now contain **2,096 configurations/runs**, including eight new development trajectories and128 external forked cases, with reused seeds, speakers and participants. This is not 2,096 independent people or replications. The FLTrust follow-up adds eight development trajectories and64 cases on existing evaluation people. Separate exhaustive donor and filter-input analyses revisit earlier cases and are not added as independent replications.

The original29-seed precision non-pass and later160-seed conditional width pass remain unchanged. A new fixed512-seed grid across both domains gives FSDD mean .12484, conservative joint interval[-.01135,.26104], and WISDM mean .01406, interval[-.09858,.12670]. The FSDD positive-mean and WISDM±.10 equivalence decisions both fail. No extra seeds or narrower post-hoc primary interval was substituted. The study has stronger controls and broader known-participant data, but statistical and population claims remain limited.

Current title: **Rejection and Utility Can Diverge: A Counterfactual Audit of ASFL-IoT**. The candidate contribution is an implementation-specific measurement/falsification study, including exact control-mixture and cohort-relative filter-input diagnostics. Generic client influence and rare-client exclusion are prior work. No persistent trust, threshold change, new defense, delayed-upload deployment, demographic fairness or formal privacy claim is introduced.

## Checkpoint register

| ID | Checkpoint | Status | Evidence or next pass condition |
|---|---|---|---|
| P00 | Preserve source, branch and archived results | PASS, recovery-tested | Git integrity and frozen backup hashes verified; all60 tracked payloads recovered from bundle and checked against tar; accepted code/tests/results unchanged |
| P01 | Inspect machine/environment, execute original tests and reproduce a canonical baseline | PASS, scoped | Recovered-source canonical replay exactly matches20 histories, data, partitions and tensors; final strengthened suite40passed; all33 dependencies compatible. Bundled pandas provenance qualification remains P11 |
| P02 | Audit manuscript against implementation | PASS, behavior-checked | Source discrepancy register plus10 semantic contracts for BRAE/DATT/staleness/SADP/PFL/preprocessing and initialization. Audit pass does not repair or validate manuscript claims |
| P03 | Validate passive logging and paired-state controls | PASS, expanded boundaries | Quorum-reason metadata regression fixed in research logger; heads/data/RNG boundary checks and canonical200-row/20-round trace match exactly; original policy unchanged |
| P04 | Execute controlled digits experiments and follow-ups | PASS, exhaustive artifact audit | All260 cases:146400 branch +10660 warm-up rows checked; provenance/schedules/geometry/weights/ages/contrasts verified; two exact replays and copied-corruption detection. No general equivalence claim |
| P05 | Execute donor/trigger sensitivity and random-exclusion controls | PASS, artifact-audited | All138 digit/speaker control cases audited:137 triggered/one no-trigger; exact assignments, budgets, weights, shams and outcome links; no threshold changes |
| P06 | Execute natural-client benchmark with identifiable clients | PASS, limited known-participant scope | FSDD plus WISDM:20 eligible smartphone users from36 source IDs;3885 unique blocked windows and exact rebuild. Pilots and fixed512-case/domain confirmation fully audited. Not unseen-person or deployment validation |
| P07 | Establish a defensible contribution and novelty boundary | PARTIAL; boundary audited, contribution adequacy open | Fed-Influence already defines earlier-round client removal effects; FedVal/ConTaFL and robust-tail work overlap. Scope is a reproducible implementation audit; no generic novelty or acceptance claim |
| P08 | Match population, domain and asynchronous claims to evidence | PASS, bounded audit route | Working title and manuscript narrowed to controlled ASFL-IoT audit, round-based participation and known-speaker utterances; no wearable/deployment, delayed-upload, demographic-fairness or formal privacy claim. Broader validity is not asserted |
| P09 | Establish statistical precision and a fixed confirmation decision | MIXED; new confirmation criteria not met | Earlier conditional width pass remains. New512-seed/domain balanced study: FSDD CI[-.01135,.26104], WISDM CI[-.09858,.12670]; both frozen decisions fail. All outcomes retained, no optional expansion. See STRENGTHENING_REPORT.md |
| P10 | Evaluate appropriate published comparators faithfully | PASS, scoped aggregation-core transfer | Separate frozen FLTrust64-case matched-omission/continuation study, source contract, three tests, all-case audit/four exact replays. Not published-score reproduction, knowledge-matched defense ranking or population replication; old50-run context remains |
| P11 | Replay from a clean environment and prepare a versioned artifact | PASS, clean replay verified | Official PyPI hash lock;33 packages/23779 hashed RECORD entries verify with zero discrepancies. Canonical and selected positive speaker case exact;16 clean tests passed. Versioned local archive identifies research code separately from baseline HEAD |
| P12 | Finalize manuscript for a selected venue and obtain author review | PARTIAL; RC6 diagnostic main and supplement revised | Simulated review/response complete, primary results first, estimands and focal-role exposure precise, no untested cycle diagram. Novelty/validation gaps, venue/page/rendering checks, proceedings metadata and human approval remain |

A PASS applies only to the stated scope. Reopen it if subsequent evidence invalidates its checks. An absence of positive effects is not a failed execution checkpoint; an unsupported scientific claim cannot pass a claim checkpoint.

## Evidence already crossed

| Batch | Cases | Main result | Location under repository |
|---|---:|---|---|
| Digits exploratory v1/v2/v3 | 120 | No horizon-10 inclusion/swap difference; sparse mixed transient effects | `experiments/results/pilot_v{1,2,3}/` |
| Digits new-seed extension | 120 | All 240 horizon-10 contrasts zero | `experiments/results/heldout_cpu_v1/` |
| Longer digits follow-up | 20 | All 40 horizon-50 contrasts zero; target rejection near saturation | `experiments/results/long_horizon_cpu_v1/` |
| Standard local-model operators | 40 | Utility/attack tradeoff; operator adaptations, not full-paper reproductions | `experiments/results/operator_cpu_v1/` |
| Donor/trigger/random omission on digits | 30 | All 150 endpoint contrasts zero; exact shams and budgets | `experiments/results/sensitivity_cpu_v1/` |
| Natural speakers, initial | 30 | Two positive inclusion endpoints, both seed107/uniform; donor effects | `experiments/results/natural_fsdd_v1/` |
| Natural speakers, new seeds/longer follow-up | 20 | All 100 contrasts zero at both horizons 10 and 30; 30 positive/four negative transient contrasts | `experiments/results/natural_fsdd_v2/` |

Source/config/split/intervention checks: `ASFL-IoT-Research/analysis/sensitivity_controls_complete_v1/final_audit.json`. Original tests: `evidence/tests/pytest.log`. The 16 research/control checks and two natural-data checks passed in their latest relevant runs. Do not rerun unchanged original tests for documentation alone.

## Next actions, in execution order

### 1. Finish a scoped precision assessment (P09)

Before additional outcomes are inspected, freeze `experiments/configs/natural_fsdd_precision_v1.json`: 29 new pseudorandom seeds, both weighting modes, trigger-search start 10, search end 20, horizon 30, same data/grouping/features/training/BRAE and seven arms. This produces 58 cases. Reuse the validated harness; do not retune the data or model.

For each seed define one event: **any nonzero horizon-30 target rejection contrast** among the five non-sham comparisons and two weighting modes. The experimental unit is the seed, not its ten contrasts or its rounds. Count positive and negative contrasts as events. Keep no-trigger cases visible; do not count an unobserved contrast as zero. If any required seed/condition has no trigger or missing output, the planned complete-case precision decision does not pass.

Use a one-sided 95% exact binomial upper bound on this event probability, under an explicitly stated independent seed-replication assumption conditional on the fixed six-speaker dataset, selected minority speaker, code and protocol. If all 29 independent seed events are zero, the bound is `1 - 0.05^(1/29)`, below .10. Since absolute per-seed mean rejection contrast is bounded by the indicator of any contrast changing, this also gives a conservative conditional bound for each prespecified endpoint contrast. It does **not** bound other horizons, patients, devices, datasets or trigger rules.

If this conservative event-based criterion fails, do not interpret that failure as proof that the mean inclusion effect exceeds .10. It means this particular sufficient precision bound was not achieved. Do not switch to a more favorable arm, horizon or confidence rule after seeing results.

The .10 margin was already recorded in the earlier experiments; this new event-based test is a separately specified, stronger sufficient criterion, not a retroactive declaration that prior experiments proved equivalence. Report the bound even if it exceeds .10. There is no automatic sample enlargement after the result. Report seed-level means/dispersion and all continuous-margin/utility changes separately. If endpoint events recur, retain their trajectories and investigate without changing the primary decision rule.

Expected resource budget: about five minutes of CPU, under 0.5 GiB process RAM based on measured runs. No GPU or Kaggle needed. This step can resolve a conditional precision question; P07/P08/P10/P11/P12 remain separate.

### 2. Resolve the contribution and scope together (P07/P08)

Read the closest relevant full papers and map each proposed claim to an inspected source and a measured result. A static false-rejection observation or a general fairness mechanism already described in prior work is not a new contribution. Treat the finite-state audit, controlled intervention protocol and bounded negative findings as candidate contributions requiring justification, not established novelty.

Choose explicitly between a bounded simulator/measurement paper and a broader asynchronous-IoT mechanism paper. The broader route needs actual wearable/device clients, population-sensitive evaluation and a separately labeled delayed-upload model; existing contribution-age weights do not satisfy it. The bounded route must narrow its title, claims and limitations rather than imply deployment evidence. Do not implement a new queue model solely to preserve an overstated title.

### 3. Complete targeted comparator evaluation (P10)

Select methods from the full-text scope review. Fix compatible data, preprocessing, models, budgets, participation and attacks before outcomes. Include no-attack utility and honest false rejection, not only overall accuracy. Label every adaptation. Do not claim reproduction of incompatible gradient guarantees from local-model averaging. Record excluded methods with concrete incompatibilities rather than silently omitting them.

### 4. Complete clean replay and artifact audit (P11)

Create a separate environment; preserve the accepted environment and its archived payload. Install verified compatible packages and record exact hashes/versions. Replay one preselected logged reference and one natural-client intervention case, with fixed acceptance criteria. If exact equality is inappropriate across versions, report the reason and predeclared tolerances; do not conceal differences. Record all failures. Add a research version/commit or immutable source archive so the accepted SHA is not mistaken for the full research implementation.

### 5. Freeze claims and prepare the submission package (P12)

Reconcile every numerical claim to raw output, distinguish exploratory from prospective batches, and remove internal planning language from the submission manuscript. Confirm related-work metadata, dataset credit/licenses, author names/emails/affiliation, anonymization if required, page limits and required disclosures. Keep the working sources newer than old PDF builds clearly identified. The user performs Overleaf compilation and visual checks. No push or submission without explicit authorization.

## Inputs and stopping rules

- No routine supervisor sign-off is needed; proceed with authorized technical work.
- Target venue/deadline and original paper DOI/proceedings identifier remain unprovided. Continue general IEEE-oriented work; only venue-specific finalization depends on them. Do not repeatedly ask for the same missing preference.
- No external compute is currently needed. Request GPU access only after a particular workload demonstrates a resource need.
- HAR and Arabic source retries are incomplete and unused. The batteryless-wearable archive has anonymized trials without reliable person mapping and was excluded. A new dataset must have a valid archive, source/license, natural client mapping and leakage audit before experiments.
- Do not equate completed checklists with guaranteed acceptance. If novelty or scope remains insufficient, report that finding and revise the project instead of declaring the paper publishable.
- Before starting a batch, write its config, endpoint, seed set, exclusions, precision/decision criterion and resource budget. After it ends, record exit status, immutable evidence, outcome and the specific checkpoint status. Preserve negative and failed outcomes.

## Update log

- 25 November 2026: created this tracker from existing source audits and nine completed experiment batches. P00–P06 passed within stated scope; P07–P12 remain open/partial. Next executed action: frozen conditional precision audit for P09 (now completed; outcome recorded below). No manuscript compilation authorized.

### Source-review progress for P07/P10

- [Karimireddy et al., ICLR 2022](https://openreview.net/references/pdf?id=rIcCLMA0W5): inspected the primary PDF's setup and Algorithms 1–2. Bucketing mixes randomly grouped inputs before robust aggregation; the optimization algorithm aggregates persistent worker momentum. A local-model bucket wrapper alone would not reproduce that full algorithm. Numerical comparison remains unexecuted; this does not pass P10.
- [Singh et al., 2023 publisher page](https://link.springer.com/article/10.1007/s10618-022-00912-6): verified the minority-exclusion overlap from the abstract and metadata. The publisher route initially exposed only a preview and the PMC browser route presented a challenge. A later download from the public Europe PMC full-text API succeeded after a retained timeout. XML title/DOI validated; microaggregation, GMM/EM and DBSCAN method sections inspected. Microaggregation uses protected-attribute grouping, while the other methods use update-density structure. The journal is now available for detailed reproduction review; numerical comparison remains unexecuted. Raw text/hash/provenance are under `evidence/literature/`.


## Latest executed checkpoint update: P09

The frozen precision batch completed on CPU with exit 0: **29 new seeds, 58 cases, 57 eligible triggers and one retained no-trigger condition** (`seed366273169`, uniform weights). Among 285 observed endpoint contrasts, 29 are positive and 256 zero. Inclusion has five positive contrasts from three seeds; both complete-weight positive inclusion seeds also have matched-swap effects. These are measured conditional contrasts in the fixed simulator, not population validation or a demonstrated new defense.

Seven of the 28 complete seed families contain a nonzero endpoint contrast. The remaining seed has only one eligible weighting condition. Per the frozen rule, **no full-protocol binomial upper bound is asserted and the precision criterion does not pass**. The missing condition is not a zero and was not replaced. This does not prove that mean inclusion effects exceed .10; it leaves the planned bound unestablished. The sample was not enlarged after the outcome.

Artifacts under the repository:

- Frozen protocol: `experiments/configs/natural_fsdd_precision_v1.json`; SHA-256 `a68214633086b5a6e22ac7f7716989ccf1514f0f6900ea532703a3bcafebd358`.
- Raw run/source snapshots: `experiments/results/natural_fsdd_precision_v1/`; full log/resources alongside it.
- Authoritative precision analysis: `analysis/natural_fsdd_precision_v1_checked/summary.json`, `seed_events.csv`, `primary_pairs.csv`, `seed_means.csv`, `seed_summary.csv` and validation records.
- Trajectory/arm analysis: `analysis/natural_fsdd_precision_v1_trajectories/`.
- The first analysis is retained in `analysis/natural_fsdd_precision_v1/`. It already flagged the missing-condition failure; its descriptive seed means averaged available conditions. The checked version marks incomplete families and excludes them from complete-family descriptive summaries. It does not alter raw results or the frozen decision.

Commands actually executed from the repository root:

```sh
/usr/bin/time -l .venv/bin/python -u experiments/pilot/sensitivity.py --config experiments/configs/natural_fsdd_precision_v1.json --out experiments/results/natural_fsdd_precision_v1
.venv/bin/python analysis/analyze_precision.py
.venv/bin/python analysis/analyze_precision.py --out analysis/natural_fsdd_precision_v1_checked
.venv/bin/python analysis/analyze_sensitivity.py --batches natural_fsdd_precision_v1 --out analysis/natural_fsdd_precision_v1_trajectories
```

The exact-bound calculation was checked on ten binomial-CDF/sidedness cases against SciPy; the zero-event formula gives .25887 for n=10 and .09814 for n=29. These are formula checks, not confidence limits for this incomplete outcome. Runtime was **295.77 seconds**, peak RSS **359.9 MiB**, zero process swaps. Source/config snapshots and matched/sham checks passed. Existing original tests were not rerun. No GPU, push, manuscript compilation or PDF rendering was used.

### What happens next

1. **P07/P08 next:** complete the closest-work claim matrix and decide the bounded measurement scope using all positive, negative, transient and no-trigger results. Do not present the newest findings as a general null. The positive fixed-data cases deserve a trace-level causal interpretation, not a new mitigation.
2. **P10:** select compatible comparisons from that review; do not start a large untargeted grid or claim a full algorithm reproduction from an operator wrapper.
3. **P11:** perform the clean replay and versioned-artifact work. It can proceed independently of venue selection.
4. **P09 remains partial:** any new precision design must address trigger availability and the target population prospectively. Do not rerun this audit with replacement seeds or silently redefine its endpoint.
5. **P12 last:** finalize only after the evidence/claim checks and author review, with rendering checked by the user in Overleaf.

Seven foundation/execution checkpoints remain passed; six substantive/submission checkpoints remain open or partial. No claim of final publication readiness is made.


## P00–P04 strengthened re-audit

At the user’s request, P00–P04 were revisited rather than merely inheriting their previous PASS labels. See **[P00_P04_REAUDIT.md](P00_P04_REAUDIT.md)** for the checkpoint table, tests, canonical recovered-source replay, all260-case audit, one repaired research-only logging label and retained failed attempts. Final combined tests:40passed. P01 keeps its explicit environment provenance caveat; P09 and the remaining publication gates are not upgraded by these checks. No manuscript build occurred.


## P04–P08 follow-up, 25 November 2026

**Current count: eight scoped checkpoints passed, five open/partial.** The user-requested phase reused the completed P04 evidence, exhaustively checked P05/P06, advanced P07 and completed P08's explicitly allowed narrowing route.

- P04 remains supported by the all260-case/157060-event audit; unchanged tests were not rerun for another pass.
- P05/P06 now have all138-case checks,137214 branch rows/8706 warm-up rows, raw3000-file hash/duplicate checks and an exact feature rebuild. Two positive and one no-trigger natural cases replay exactly.
- All seven positive inclusion cases were inspected. Four uniform cases retain nonzero model changes while an age-only perturbation leaves the next model identical. Staleness-weighted cases are classified as joint paths, not model-only effects.
- **P07 is not declared passed:** [CLAIM_EVIDENCE_MATRIX.md](CLAIM_EVIDENCE_MATRIX.md) records candidate claims, prior overlap, source review levels and unsupported statements. The source/method comparison has advanced, but full ConTaFL access is still blocked and publication novelty is unestablished.
- **P08 passed by scope alignment, not by acquiring deployment evidence.** The working title is now “Auditing Model-Mediated Rejection of Honest Minority Clients in ASFL-IoT.” The paper explicitly concerns the simulator and fixed data. The original provisional title and historical citations remain in the record.
- A third bounded official HAR download attempt timed out (exit28 at180seconds;651185bytes; invalid ZIP). The partial archive and logs remain unused. This does not create wearable evidence; no additional GPU is needed for the validated workloads.

Current evidence: `ASFL-IoT-Research/analysis/p05_p06_reaudit_v1/summary.json`, `positive_inclusion_forensics.csv`, exact replay directories, and the claim matrix. Primary PDFs for History2021, Bucketing2022 and DeMoA2026 are now saved/validated/hashed under `evidence/literature/`; the fair-detection journal XML is also available. ConTaFL institution/Crossref metadata is verified, but publisher attempts returned418 and the author PDF403. No access control was bypassed.

Next unresolved work is P07/P10-compatible comparison selection and the remaining full-method review, alongside P11 clean replay. P09's prior non-pass is unchanged. Do not repeat its seed sample or turn the scope decision into an equivalence/novelty claim. No mitigation, accepted-source change, push or LaTeX build occurred.


## P09–P12 current execution update

See **P09_P12_REVIEW.md** for the authoritative current evidence and retained failures. The old chronological next-action lists above document the decisions made before those outcomes; they are not instructions to repeat completed batches.

- P07: legitimate full ConTaFL download and methods review resolved the access gap. The claim matrix states prior overlap and the bounded audit contribution without asserting first-ever novelty.
- P09: a distinct prospective availability-aware160-seed uniform-weight protocol met its width criterion. Old29-seed criterion stays non-pass. Positive model-path effects do not establish minority-specific benefit over random omission; the paired exploratory policy interval crosses zero.
- P10:50 common-gradient runs completed with formula and hash/budget checks. Published algorithm cores and adaptation boundaries are explicit. The clipping attack failure is retained.
- P11: separate official-source hash-locked environment installation is underway; its first network timeout is preserved. No clean replay pass is assumed yet.
- P12: source-only checked IEEE draft, generated tables and descriptive trajectories are prepared. No manuscript build or upload. Final submission approval and venue/rendering checks remain human-author steps.

No automatic follow-up grid is authorized by a desire for a higher readiness score. Freeze the current evidence for critique before choosing new populations or protocols.


### Clean replay and final technical package

Official-source installation succeeded on retry. All33 installed distributions and23779 hashed RECORD entries verify without discrepancies. Recovered-source canonical tensors/data/partitions/20 non-timing history rows match exactly (accuracy .92, macro-F1 .9183967673). Preselected seed1833088583/uniform speaker case matches all warm-up/branch/outcome records, fork tensors and final hashes exactly. Clean suite16passed in2.56seconds. All four recorded acceptance exits are0. The historical environment remains preserved and qualified; the new clean replay resolves the current-artifact provenance caveat without inventing the historical archive's package versions.

P11 passes for the checked official-source environment and versioned local archive. P12 is **technical draft ready for critique**, with final rendering/page limits, venue/anonymization, author verification/approval and original proceedings identifier still pending. No additional statistical batch is required for the bounded claims currently drafted. Broader minority-specific, population, delayed-upload or defense claims would require new research; they are not silently treated as administrative checks.

Local packages: `research_docs/submission_review_rc1/overleaf_rc1.zip` and `research_artifact_rc1.zip`; sibling checksums and package manifest verify identity. These are local review materials, not a public release. No push, upload, submission or local LaTeX build occurred.


## Authoritative strengthening completion

Read `STRENGTHENING_PLAN.md` and `STRENGTHENING_REPORT.md`. RC1 remains immutable; RC2 contains the updated source and evidence. Exhaustive765-donor and1232-input-combination audits strengthen control/mechanism interpretation. New symmetric pilots and fixed confirmation add72+1024 configurations. Full audits cover1365426 new client-round records and exact selected replays. These are dependent traces, not independent samples. Seven new unique formula/control tests pass.

The two new confirmation criteria did not pass. The structural distinct-seed confidence correction was documented before outcome analysis and only widens intervals; both nominal and corrected decisions fail. Do not switch to a favorable one-sided/normal/bootstrap primary interval or extend this sample after seeing failure. Primary data, original criteria and earlier failures remain intact.

No automatic next grid is pending. A materially new scientific phase would need a new frozen question, such as independently held-out participant populations or architecture/local-budget sensitivity. This is not a way to retroactively repair the completed trial. No GPU or routine supervisor intervention is currently needed. Final contribution/venue fit and human-author review remain open rather than being converted into a higher readiness score.


## Reviewer revision, 26 November 2026

RC2 was assessed as a simulated weak-reject review for an unspecified general research conference, based on contribution adequacy, ambiguity and limited validation rather than negative results alone. RC3 addresses R2/R3/R5/R6/R8/R9 within existing evidence. R1's novelty/utility, R4's failed sufficient criteria, R7's broader validation and R10's submission inputs remain explicitly open. The same assistant reviewed and revised the work; this is not independent external validation.

A post-review descriptive audit finds one FSDD focal identity in512 cases and18 WISDM focal identities among20 observed users, maximum120 focal roles. The exact record-weighted centroid selection and temporal outcome definitions are now in the method. Main results lead with fixed confirmation. The full untuned gradient context, including clipping failure, is in `paper/supplement.tex`. No primary result, frozen config, threshold or learning source changed; no new model training or seed extension.

Review source and response: `CONFERENCE_REVIEW_RC2.md`, `REVIEW_RESPONSE_RC3.md`. RC3 source/evidence packages: `submission_review_rc3/`. Do not promote these editorial/interpretation fixes into confirmation or submission approval. No local manuscript build, upload or push.

## Balanced RC5 assessment and next action

Read `CURRENT_PAPER_ASSESSMENT.md`. Internal overall judgment is approximately6.5/10, borderline weak reject for an unspecified full research conference: execution is strong, contribution significance/focus remains the main gate. A new post-hoc descriptive review of existing checked utility data finds61/286 positive BRAE omission-cost pairs with nonpositive continuation interaction G (including6/57 at the frozen descriptive.02 reference). These dependent finite-panel observations quantify an inference the crossed control changes; they are not prevalence/error-rate estimates or another confirmation. Outputs: `analysis/diagnostic_attribution_review_v1/` under the repository. No new training, parameter/threshold change or source-manuscript revision occurred; RC5 remains immutable. The immediate next action is a contribution-focused revision and diagnostic-decision table using existing evidence. Only if venue scope requires transfer should a second compatible published filtering pipeline be selected/frozen for a new audit. No automatic extra seed grid or mitigation is pending.

## RC6 completed follow-up,26 November2026

- Applied the assessment's diagnostic framing and title; added decision-facing table and checked retrospective attribution interpretation. Historical experimental detail moved to supplement while failed primary decisions remain in the main text.
- Completed the prospective published-method transfer described above; no new population/mean-amplification claim. Unregistered helper t-output remains raw/descriptive; conservative bound is not replaced. No-op/shadow rows and post-hoc descriptive strata remain distinct.
- Source/environment/tests/audits/resources/failures and the immutable local RC6 review package are linked in DIAGNOSTIC_REVISION_REPORT.md. Old criteria and outputs remain unchanged. No additional automatic experiment grid is pending.
- Next action: human-author critique and selected venue/page/anonymization/metadata/Overleaf checks. A substantive contribution decision remains; passing execution checks alone does not establish conference acceptance. No GPU, mitigation, persistent trust, baseline change, push or local TeX build.

## Cleanup and complementary research angle,26 November2026

User-authorized cleanup removed a redundant failed-package container and disposable caches: net319864454 logical bytes (305.05MiB), while preserving every16976 failed-package payload through finalRC4 plus an eight-file delta. Receipts/integrity checks: evidence/cleanup_v1/. Accepted implementation/raw results/populated environments and successfulRC1–RC6 archives remain intact. Historical failed-package manifests describe its retired container; read its CLEANUP_README.md rather than assuming corruption.

Current novelty assessment/recommendation is in CURRENT_PAPER_ASSESSMENT.md, final section. Red teaming was only the user's analogy. Candidate addition is a budgeted/calibrated counterfactual audit drawing on statistical sampling and measurement validation. Full prior-method review and a falsifiable cost/coverage pilot are required before implementation/novelty claims. No batch is launched and no success checkpoint is added. Existing failed criteria and mean uncertainty remain; RC6 stays immutable. Live planning documents now contain post-RC6 updates.

## Budgeted audit: authorized first two steps executed,26 November2026

User requested a substantive plan and execution of its first two steps. See BUDGETED_AUDIT_PLAN.md (six checkpoints), BUDGETED_AUDIT_DERIVATION.md and BUDGETED_AUDIT_STEP12_REPORT.md. Step1's mathematical/observation contract and three targeted tests pass. Step2 completes exact offline sampling enumeration for192 historical cases,2880 case/budget/method summaries and21888 paired point/interval rows; independent raw-matrix audit and960 uncoupled variance identities pass. No model training, original-test rerun or manuscript change.

The within-client kernel candidate at50% nominal branch saving has pooled design RMSE .009273/.007521 on BRAE96-case/FLTrust64-case evaluation panels, with approximately91.02%/89.35% MSE reduction against paired columns. This is a standard U-statistic construction applied to the specific target, not established novelty. The certified expected halfwidth is1.0; no evaluation case meets .02 precision. The frozen conjunction FAILS in both panels despite100% design coverage and promising point error. The uncertified t comparator undercovers and is not substituted. No advancement or submission-readiness claim.

Steps1–2 are COMPLETE execution checkpoints; steps3–6 remain pending. Next is resolving useful uncertainty/method distinctness, not launching larger training or extending old grids. Old failed decisions, baseline and RC1–RC6 remain intact. CPU sufficed; no GPU/intervention, push/upload/TeX build/new archive. This live status supersedes prior “no pilot launched” planning notes without rewriting their history.

## Budgeted audit step3 completed as NO-GO,26 November2026

User authorized meticulous step3 and other methods. BUDGETED_AUDIT_STEP3_REPORT.md records four frozen numerical alternatives across192 cases/15360 intervals, grouped conformal and exact-census checks,192 LP certificates, four passing tests and independent audit. No unchanged original gate passes. Bootstrap is narrow but undercovers; jackknife misses casewise coverage; valid bounds remain wide; conformal's original eight seed groups cannot supply a finite95% quantile and its promise differs; census uses full cost.

BUDGETED_AUDIT_INFORMATION_LIMIT.md gives an explicit necessary mean-halfwidth floor .133333 at half budget in the range-only bounded-matrix information model; checked LP floors .291731–.313409 under the fixed design are stronger. No first-ever proof technique or universal impossibility for native FL training is claimed. Generic jackknife/conformal/matrix-completion overlap is established from inspected primary sources; methodological novelty is not established by this candidate.

Step3 execution/decision is complete, scientific advancement NO-GO. Do not launch step4 to force a pass. Retain exact audits as primary; further model-structure certificates or marginal-calibration objectives need separately frozen evidence and explicit guarantee distinctions. Accepted code/results/paper and RC1–RC6 unchanged; no GPU, training, original-test rerun, TeX build, push/upload or archive churn.

## Annotated mentor and peer review revision, 29 November 2026

The comments in this section came from mentors and peers. They are not an official ICIT program-committee review.

### Second round, 30 November 2026

See \`MENTOR_PEER_ROUND2_RESPONSE.md\` for all 30 annotation dispositions and the
artifact instructions under \`evidence/icit_round2_v1/REPRODUCE.md\`. The fixed
four-stage all-honest pilot completed all 32 seed–cohort cases. At fork 121
there were 13 missed costs out of 20 qualifying costs and three mixed-label
trace groups. Only five of 32 cases met the validation stability diagnostic
at that fork. Paired telemetry resampling retains the observed ranking gain
and magnitude error tradeoff under joint holdout. The original conservative
continuation intervals and scientific decisions stay in force. The author
source compiled in the editor. Adversarial validation and transfer to a third
rule remain open. Confirm CMT requirements, pagination, and author approval
before submission.

\`ANNOTATED_REVIEW_RESPONSE.md\` records the response to all 40 annotations and the open study requests. Revised \`ASFL-IoT-Research/paper/icit2027_standalone.tex\` compiles in the editor. The retrospective analyses check 160 archived trace cases and 192 historical telemetry cases. Exact-one natural BRAE rejection is compared against matched-budget inclusion using logged fork decisions and complete omission arms. Continuous telemetry improves average precision in the measured panels and increases magnitude MAE under joint seed and cohort holdout. Complete-trace mixed-label groups remain specific to the UCI-HAR BRAE panel. Original recurrence and conservative interaction decisions are unchanged. Overleaf pagination, CMT requirements, and author approval remain open.
