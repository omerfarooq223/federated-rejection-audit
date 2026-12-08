# Acceptance-gap follow-up: executed evidence and remaining boundaries

26 November 2026, Asia/Karachi. This phase follows the user's authorization to fill feasible research gaps and investigate other papers' future work. It preserves RC1–RC4, the accepted implementation and every prior scientific outcome. This is internal research/review, not independent external peer review or a conference acceptance decision.

## What changed scientifically

The data-access, additional-participant, temporal-model and directly measured utility gaps now have executed evidence. The added study tests whether later rejection sensitivity tracks the accuracy consequence of an honest aggregation omission, and whether continued filtering changes that consequence. It evaluates realizable training trajectories under crossed interventions rather than relying on scalar filter scores or untrained hybrid inputs. The methodological value is an explicit check of what an exclusion measurement can imply about observed utility. Generic client influence, bias propagation, counterfactual explanations and minority outlier rejection remain prior work.

| Gap | Work actually completed | Status |
|---|---|---|
| Separate participant collection | Official UCI-HAR source, 30 explicit IDs; six development participants, 24 evaluation participants in four disjoint cohorts | PASS for a new dataset/participant collection; not random-population sampling or unseen-person prediction |
| Source and split integrity | Complete ZIP/CRC checks, all 22 used input files byte-identical between official source and mirror; official-derived arrays/split tables rebuild exactly | PASS; README versions differ and both remain preserved |
| Model with a learning check | Temporal CNN, fixed development-only rate/horizon grid; no evaluation test predictions for selection | PASS development gate; poor external individual outcomes retained |
| Direct utility and controls | 128 cases, 32 shared seed families, 14 crossed arms/case, all 24 clients evaluated; own omission versus exact average of other omissions; separate full-cohort reference | Executed and fully audited; mean amplification remains uncertain |
| Concrete diagnostic consequence | Fixed-panel disagreements between rejection and paired accuracy-cost signs, including costs above the frozen descriptive .02 reference | Supported finite evaluated counterexamples; not demographic harm or prevalence |
| Prior work/future directions | Read primary methods and future-work sections; traced several directions into later papers | Targeted boundary audit complete; no exhaustive priority proof or first-ever claim |
| Submission readiness | Main and supplement revised; source/number/citation/asset checks pass | Venue/rendering/author approval and acceptance-level contribution judgment remain open |

## Frozen design and source evidence

Protocol: `ASFL-IoT-Research/experiments/configs/har_utility_external_v1.json`; SHA-256 `0b851b49845cf3784a62c512f6bd0d56ecf17acdffd48c7da2be6e6b5bdf3a2d`. Exactly 32 new seed families, four fixed disjoint six-client cohorts, a common naturally filtered 60-round warm-up, fork round 61 and ten later rounds. Each client trains on 60 windows, ten per activity. Local SGD uses rate .05, momentum .9, two epochs and batch size 32. The temporal CNN uses nine signal channels and 128 readings/window, Conv1d widths 16/32 and a pooled linear head. Minibatches are keyed independently of branch/model-constructor RNG consumption. No threshold, trust, privacy, personalization or mitigation change is introduced.

The development grid is frozen separately and uses only IDs 1–6: rates .02/.05, 30/60 rounds and both natural BRAE/all-client aggregation. It selects .05 and 60 rounds, attaining minimum two-policy mean-client validation accuracy **.8795177045** against the predeclared .60 engineering gate. The 24 evaluation IDs are 7–30. Development takes 29.45 seconds. Its original source snapshot is retained; a later evaluation-constructor RNG-scope correction does not change model/training formulas.

Official UCI outer ZIP SHA-256 is `c00b803081a5c797cd5e4b83700a9810b38d53d9d84e01917e090e1fdbc81031`. Complete official retrieval resolves the mirror's initial source qualification: all 18 signal files plus four subject/label files match byte for byte. Only README differs between the 2012 mirror and 2013 official source. No notices are silently reconciled. Derived signals SHA-256 is `7a7e1fad22a63381188e320dd7aee698c87c4668c00d813590bcf652c9f7001f`; all eight arrays and three audit CSVs rebuild exactly from official data.

The source has 10,299 overlapping windows and 30 participants. Conservative shared-half removal quarantines 4,948 windows; after participant/activity source-order 60/20/20 splitting and boundary gaps, 4,991 remain: 3,135 training, 895 validation and 961 test windows. There are no shared 64-sample half-window hashes across splits. Upstream fixed filtering precedes our processing; learned channel normalization uses training windows only. This is known-person disjoint-block evaluation, not the official subject-disjoint accuracy benchmark. It supplies a different data collection without asserting that anonymized cross-dataset identities can be linked.

## Measurements and interpretation

For client i, continuation p and horizon h, U_i(p,h) is mean accuracy under the five other-client omissions minus accuracy under own omission. Positive U_i is an observed paired accuracy cost relative to equal-count omissions, not the full-cohort deletion effect. The primary G averages U_i(BRAE)−U_i(all-client continuation) over ten horizons, clients and cohorts, then summarizes 32 seed families. Future all-client rejection telemetry is a shadow BRAE evaluation; actual membership is recorded separately. The reported rejection/utility cross-tab uses BRAE continuation only.

| Measurement | Result |
|---|---:|
| Mean time-averaged U under BRAE | .0036358127 |
| Mean time-averaged U under all-client continuation | .0022988030 |
| Mean G | **.0013370097** |
| Primary conservative 95% bounds on G | **[-1.3199681, 1.3226421]** |
| Secondary model-based paired-t interval | [-.0000307, .0027047] |
| Endpoint-10 mean G | -.0003525485 |
| Positive/negative primary seed-family means | 19/13 |
| Positive rejection sensitivity without positive paired accuracy cost | **26/768 dependent client–seed pairs** |
| Positive accuracy cost without positive rejection sensitivity | **241/768** |
| Accuracy cost at least .02 without positive rejection sensitivity | **35/768**, among 57 pairs at least .02 |

Signs use a 1e-12 numerical-zero tolerance. The .02 reference was fixed before external outcomes, but is an operational description, not a validated clinical/fairness-harm tolerance. A time-averaged zero can conceal opposite round-level changes; it is not a claim that every round had identical decisions. The counts are dependent finite-panel observations, not independent people or prevalence estimates.

A fully replayed illustrative case (seed 95064109, cohort 0, participant 14) has mean rejection sensitivity zero and paired accuracy cost **.0313333**. It is selected by a transparent smallest-key rule after the complete fixed-panel analysis and is an existence illustration, not a new confirmation test. Two further logical sign counterexamples also replay exactly. The observation supports checking utility directly instead of substituting the sign of a rejection contrast.

From the common full-cohort fork, ten-horizon mean-client accuracy is **.8307501** under BRAE continuation and **.8538591** under all-client continuation, an observed **2.3109-percentage-point** difference; all 32 finite seed-family differences are positive. This changes the whole future policy, does not isolate the single-omission interaction and is not a from-scratch defense ranking or a recommendation to disable filtering against attackers. Under the BRAE full reference, per-person means range **.1780048–.9994643**. All poor outcomes remain in the participant table.

The mean G is not established as positive. The secondary t interval also crosses zero and never replaces the primary bound. A documented structural distinct-seed correction before completed-batch analysis only widens uncertainty: q=.9999997690 and L=log(80/q). Its nominal and corrected forms remain available. There is no new confirmatory positivity rule, optional sample extension or rescue of the old 512-seed rejection criteria. Wide uncertainty is a present limitation, not future-work wording.

## Verification, resources and failures

**Three new targeted tests pass in 7.58 seconds:** CNN ordered-SGD equivalence to accepted training on identical batches; repeatable coupled branches/RNG preservation; and inability of perturbed test values to alter training normalization, selected records or focal identity. The unchanged original test suite is not rerun for another pass.

All 128 cases pass source/data/partition, geometry, age, weight, assignment, endpoint and randomness-plan checks: **118,272 branch and 46,080 warm-up client-event rows**. Four first-seed cohort cases replay exactly. Independent array reconstruction checks every person/horizon accuracy and rejection contrast, all 32 primary family means and confidence arithmetic. Three additional illustrative cases replay exactly, giving **seven selected full-case replays**. These are internal execution checks, not external replication.

The external batch takes **2,285.40 seconds (38.09 minutes)** on the Apple M2 CPU with four torch threads, maximum RSS **439,795,712 bytes (419.42 MiB)** and zero swaps. The laptop has 8 GiB RAM; CUDA/GPU is unused and unnecessary. Timing is a local resource measurement, not a hardware performance comparison.

Preserved failures include the 600-second modern and 120-second legacy source timeouts; a first source-prefix assertion on the genuinely different README; an incomplete first FBP PDF whose parser emitted warnings despite exit 0; and the first utility analysis, where a table variable shadowed a scalar probability. The corrected analysis is `analysis/har_utility_external_v2/`; v1's incomplete outputs/source/error remain. The successful complete source audit resolves provenance without replacing any scientific input or run. No failed scientific case is excluded/replaced.

All 60 tracked reference files were checked: accepted learning sources and archives remain unchanged, with only the existing `.gitignore` difference. **16,555 RC4 scientific payloads** are byte-identical. RC1–RC4 review archives remain preserved. No push, public upload, persistent trust, BRAE threshold change, mitigation or local TeX compilation occurred.

## Literature and genuine future work

`FUTURE_WORK_AUDIT.md` records original future-work leads, inspected primary sources, later work and decisions. Adaptive clipping already has ARC2025; descriptor-based clustering has FLUX2025; coordinated-poisoning detection has CBDF2025; privacy/fairness computation has PrivFairFL; shared-model bias propagation and leave-one-client-out fairness comparisons are already in Chang–Shokri2023. We do not claim these broad ideas as untouched. A targeted search not finding an identical filtering/utility factorial is not proof of priority.

Genuine extensions beyond this audit include physical queued asynchronous arrivals, a deployable defense with an attack–utility evaluation, privacy-preserving access to diagnostic information, and demographic/intersectional data with suitable attributes. These do not conceal the present unresolved average-effect uncertainty, finite data, uneven learning quality or contribution-significance question. Current limitations and future work are separate in the manuscript.

## Manuscript, files and remaining decisions

New modular sources: `paper/sections/external_utility.tex`, `external_utility_details.tex`; tables `external_utility.tex`, `external_participants.tex`; native scientific figure `figures/external_utility.pdf`/`.png`. Abstract, introduction, related work, results, limitations, conclusion, supplement and references are updated with supported claims. Source-only checks pass for 25 distinct cited keys, nine labels and 24 reachable source/assets. No manuscript build or page-count/layout claim is made.

New implementation/analysis entrypoints are under `experiments/pilot/har_external.py`, `har_utility.py`, `experiments/verification/audit_har_*.py`, `test_har_utility.py`, `analysis/analyze_har_utility.py`, `audit_practical_utility.py` and the new historical authoring script. Raw cases/configs, source snapshots, source notices and analysis tables are retained. Exact commands/exits/stdout/stderr/resources are under `research_docs/evidence/gap_closure_v1/`. The local RC5 review packages contain the complete evidence; no public release is implied.

The feasible empirical gaps are substantially narrowed. Acceptance-level novelty/importance remains a judgment against the selected venue, and a general positive exclusion-amplification result remains unestablished. Those cannot honestly be moved into future work while keeping a central claim that depends on them. The supported manuscript is a bounded diagnostic/implementation audit with concrete utility-proxy counterexamples. Venue/page/anonymization requirements, original proceedings identifier (no exact primary record found) and final human-author/Overleaf review remain pending. No routine supervisor or GPU intervention is needed for completed work.
