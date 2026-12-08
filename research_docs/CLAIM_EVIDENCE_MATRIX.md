# Claim, evidence and prior-work boundary

Updated: 25 November 2026. Applies to the bounded ASFL-IoT audit manuscript. This is a claim audit, not a declaration of publication novelty or superiority.

## Scope decision for P08

**Selected route: a controlled audit of a particular implementation and simulator.**

Working title: **Auditing Model-Mediated Rejection of Honest Minority Clients in ASFL-IoT**.

The accepted source and archives remain frozen. The corrected causal simulator is separately labeled: current-global local initialization, round-based participation, uniform or contribution-age weights, no delayed-upload queue. The empirical domains are constructed digit clients and six known FSDD speakers. Speaker evaluation holds out utterances, not people. Statistical minority means predeclared label-distribution or training-feature atypicality, not protected demographic membership.

This route does not claim wearable deployment, measured communication latency, genuinely delayed model uploads, unseen-speaker generalization, a complete five-module private system, or a new mitigation. Those require different evidence. Narrowing the scope does not remove P09 precision, P10 comparator or P11 clean-replay requirements. It is not a new definition of success for the failed precision audit.

## Claim register

| ID | Proposed statement | Evidence and qualification | Decision |
|---|---|---|---|
| C01 | The accepted orchestrator has no persistent BRAE-to-client-trust feedback | Original source audit and behavioral tests; trust/anomaly telemetry is resampled, with only fleet scalars retained | Supported for the recorded SHA; not a claim that arbitrary FL systems lack feedback |
| C02 | BRAE can reject honest atypical clients in the tested data | Complete client traces and static rejection statistics; entrants/offline/admission exclusions distinguished | Supported in tested constructions; already anticipated by prior work, not a new generic finding |
| C03 | One-round exclusion can affect later rejection through the shared model in some fixed states | Four positive uniform-weight speaker cases across three seeds; all seven positive inclusion cases inspected. Immediate model differences are nonzero; age-only perturbation leaves the next uniform-weight model identical. Matched swaps preserve participant count | Supported as a controlled simulator effect. Does not establish its prevalence across people, devices, parameters or attacks |
| C04 | All staleness-weighted contrasts isolate the model pathway | Age counters and shared parameters both change after intervention; three positive inclusion cases use staleness weights | Unsupported. Label these joint model/contribution-age contrasts |
| C05 | The results prove general absence of amplification | Early grids contain zero endpoints, but later fixed seeds yield positive contrasts; one condition has no trigger | Unsupported. No general-null or population-equivalence claim |
| C06 | A .10 full-protocol precision bound has been established | P09 has one incomplete seed family and nonzero events; frozen missing-condition criterion fails | Unsupported. Retain the non-pass and do not add replacement seeds |
| C07 | The experiment distinguishes budget and random omission effects completely | Inclusion changes count; swaps/random omission match count; limited donor policies tested, and random omission can omit the target itself | Partly supported. Prespecified controls are audited; they do not exhaust donors or every possible selection mechanism |
| C08 | The proposal is a new causal inference theory or a new robust defense | Shared-randomness interventions and implementation auditing are standard experimental tools; no mitigation implemented | Unsupported. The candidate contribution is an implementation-specific empirical characterization and reusable evidence artifact |
| C09 | The method outperforms modern heterogeneous-robustness algorithms | Only basic local-model operator adaptations evaluated, with a limited attack family | Unsupported. No SOTA, defense-superiority or convergence-guarantee claim |
| C10 | This is a fully asynchronous, private IoT deployment study | No message queues/timestamps/delayed model generation; no physical deployment or formal privacy accounting | Unsupported. The ASFL-IoT name identifies the audited framework, not validated deployment semantics |
| C11 | The source/environment is completely independent and pristine | Accepted code is preserved and exact recovery replay succeeds; bundled pandas provenance remains qualified | Partly supported. Distinguish source integrity from upstream binary provenance and independent replay |

## Closest-work matrix

Only the facts below have been checked at the indicated level. Algorithm and dataset differences are not excuses for claiming superiority without comparison.

| Work and inspected location | Established overlap | Consequence for this paper | Review status |
|---|---|---|---|
| [Singh et al., 2023](https://doi.org/10.1007/s10618-022-00912-6), fair-detection method sections and experimental discussion | Protects legitimate minority updates using microaggregation, GMM/EM or DBSCAN; reports minority-update rejection | Static minority exclusion and clustering-based defenses are prior work. Our paired state diagnostic is a different measured quantity, not evidence that this problem was undiscovered | Full journal XML acquired; method/evaluation sections inspected. Not numerically reproduced |
| [Karimireddy et al., ICML2021](https://proceedings.mlr.press/v139/karimireddy21a.html), Sec.3/Fig.1 and Algorithms1–2 | Robust rules can miss tail classes; studies temporal attacks and uses clipping/momentum | Cannot claim first observation of tail neglect or temporal failure. We measure a particular honest-client intervention, not their gradient guarantees | Primary nine-page PDF acquired; mechanisms, algorithms and experiment setup inspected |
| [Karimireddy et al., ICLR2022](https://openreview.net/references/pdf?id=rIcCLMA0W5), Sec.3/Table1, Algorithms1–2 and Sec.6 | Heterogeneous robust aggregation can neglect workers; bucketing and worker momentum address this | Generic non-IID exclusion and a new participation floor are insufficient novelty. A local-model bucket wrapper is an adaptation | Primary29-page PDF acquired; methods and experiment setup inspected; no faithful numerical comparison yet |
| [Otsuka et al., ICML2026](https://proceedings.mlr.press/v306/otsuka26a.html), Sec.3/Algorithm1 and experimental appendix | Aggregates fresh/cached client momentum under partial participation | Contribution-age-weighted fresh local models are not this delayed-momentum algorithm. No delayed-upload or performance equivalence claim | Primary31-page PDF acquired; algorithm and setup inspected |
| [Yin et al., ICML2018](https://proceedings.mlr.press/v80/yin18a.html), Definitions1–2 | Coordinate median/trimmed mean aggregation | Existing operators are reference adaptations to multi-epoch local models; no faithful theory/attack reproduction claim | Definitions inspected previously; adaptation status retained |
| [ConTaFL, 2026](https://researchers.mq.edu.au/en/publications/federated-learning-with-noisy-and-imbalanced-data-a-contrastive-r/), institutional abstract; Crossref DOI10.1109/OJCOMS.2026.3733565 | Describes reliability/tail-aware selection and client rehabilitation | Strong overlap with proposed retention/rehabilitation defenses; cannot claim priority or outperform it | Metadata/abstract verified. Publisher PDF returned418 and author PDF403; full-method review remains incomplete |

The first five rows establish substantial overlap; none establishes that our exact empirical assay has priority. ConTaFL's unavailable full methods are a remaining novelty-review gap, not an implemented comparison.

## Defensible candidate contribution

The paper can present an implementation-grounded case study that separates retained-contribution age, fresh telemetry and full-model filtering; supplies a reproducible paired intervention assay; and documents conditional model-path effects together with zero, transient and no-trigger outcomes. Its strongest current positive statement is an existence result for particular fixed simulator states with shared exogenous streams and matched counts. It is not an estimate of how frequently real clients experience exclusion.

This is a candidate empirical contribution, **not established publication novelty**. P07 stays partial pending the closest-method gap, compatible comparisons and a reviewer-facing justification of why this bounded characterization adds enough beyond existing work. P08 can pass because claims now match the selected bounded route; that does not pass P07 or later submission gates.

## Evidence locations

- P04 exhaustive audit: `../ASFL-IoT-Research/analysis/p00_p04_reaudit_v4/`.
- P05/P06 audit: `../ASFL-IoT-Research/analysis/p05_p06_reaudit_v1/` (138 cases,137 triggered/one no-trigger; all audio hashes and feature rebuild).
- Uniform/joint-path diagnostics: its `positive_inclusion_forensics.csv` (all seven positive inclusion cases; age-only invariance checked in four uniform cases).
- Source documents/hashes: `evidence/literature/p07_source_manifest.json`, `singh2023_source.json`, saved institutional/Crossref metadata and retained acquisition logs.
- P09 authoritative non-pass: `../ASFL-IoT-Research/analysis/natural_fsdd_precision_v1_checked/summary.json`.

## Completion conditions still open

1. Obtain a legitimate full ConTaFL copy or explicitly bound the related-work claim after author/venue review; do not substitute its abstract for its algorithm.
2. Specify/execute compatible published comparator tests or justify substantive exclusions (P10).
3. Resolve statistical design/precision and trigger availability prospectively (P09); no retroactive repair of its fixed rule.
4. Complete clean replay/versioned artifact and final venue/author review (P11/P12).

No new defense, threshold change, trust state, source-baseline edit, public upload or LaTeX build accompanies this scope decision.

## P09–P12 update (authoritative over earlier open conditions)

The full ConTaFL publisher-version PDF was obtained through the institution's ordinary public download link, which resolves to `research-management.mq.edu.au/ws/portalfiles/portal/551514414/550933692.pdf`. PDF title/DOI/pages were checked. Section IV A–E, equations1–14, Algorithm1 and Section V's data/proxy/noise setup were inspected. The initial403/418/timeouts remain logged. Full-method access is **resolved**; this does not establish priority.

ConTaFL requires an unlabeled auxiliary proxy dataset, Monte Carlo dropout uncertainty, representation divergence, reliable-model averaging, distillation and a persistent rehabilitation score with a pseudo-label-loss condition. Numerically reproducing it would introduce a new defense and persistent state contrary to current scope. Singh2023's protected-attribute grouping/density defenses also answer a mitigation question, rather than the present one-round assay. DeMoA requires fresh/cached momentum and a partial-participation protocol absent from the accepted simulator. They are substantive related-work comparisons, not silently omitted competitors and not methods we claim to outperform.

P10 now contains a distinct common-gradient benchmark: History2021 Algorithms1–2 (centered clipping/worker momentum), Bucketing2022 Algorithms1–2 (bucketed coordinate median/worker momentum), mean/median references and an explicitly labeled full-model BRAE adapter. Five seeds, two threats, five methods,100steps,600client gradients per run. Same batches/initial states and budgets verified. Formula checks4passed; all50 final hashes/trajectories checked. This instantiates algorithm cores on FSDD, not their published scores or heterogeneous convergence guarantees. Fixed-radius clipping fails the chosen attack and that failure is retained. No SOTA claim.

C03 is strengthened by a prospectively frozen, availability-aware uniform-weight follow-up:160freshseeds,154triggers/sixno-trigger outcomes. Primary matched random-swap mean .14935, conservative95% interval [.06289,.22541], width .16252≤.20. All23positive primary cases have immediate model differences and age-only next-model invariance; exact shams and a selected positive replay pass. These are conditional fixed-cohort seed effects. C06's **old full-protocol .10 criterion remains unsupported/non-pass**; the new estimand does not replace it. C09 remains unsupported as a general superiority claim.

The defensible contribution is a reproducible, implementation-specific distinction between repeated rejection and a paired model-path effect, with available-trigger inference and negative evidence. Generic minority exclusion, rehabilitation and temporal robustness failures are already prior work. P07's bounded claim/source-review task can pass; acceptance-level novelty remains for external review.

Random-control qualification: the exploratory paired random-swap minus random-omission mean is .03896, with conservative95% interval [-.01574,.08984]. Inclusion minus random omission has mean zero, interval [-.07195,.07195], with five positive and five negative cases. Thus a positive primary contrast does **not** establish minority-target specificity beyond generic omission effects. This qualification is in the abstract, results, limitations and conclusion. No new scientific batch was added after this comparison.

## Strengthening-phase claim boundaries

Fed-Influence (AAAI2021, Xue et al.) explicitly formulates later effects of client removal at an earlier round. The new primary full text and hash are recorded. Generic one-round removal/influence is prior work; the candidate contribution must concern the inspected implementation and filtering endpoints, not invent a new influence framework.

The original all-honest random-omission control is a known mixture of rejection and donor swaps at each fork. Exhaustive enumeration verifies this for765 donor branches. It therefore cannot independently establish minority specificity. A new balanced all-client omission diagnostic uses equal five-client aggregation arms and no trigger conditioning. Its contrast compares own-omission sensitivity of the training-atypical focal client with that of all other clients. Focal identity is observational, not randomized demographic status.

WISDM adds controlled smartphone-user data with20 eligible participants from36 source participants, blocked raw-record splits and exact feature rebuilding. It is not physical deployment evidence or unseen-person evaluation. The FSDD/WISDM protocol comparison also changes feature dimension, label count and local training count; it does not isolate modality as the cause of a domain difference. Pilots and fresh confirmation are separately labeled, with fixed family-adjusted inference and no optional enlargement.

Further primary-method review: FedVal (USENIX Security2023), Sections3.1–3.2 and AppendixB Algorithm1, uses label-wise server validation scoring with adaptive bias weighting. Its fairness/robustness problem overlap is explicit. We do not implement it or claim superiority in this fixed-BRAE diagnostic study. Touat–Bouchenak's EuroMLSys2023 program abstract also describes rare benign-client filtering; its full paper has not been inspected here, so no algorithm-specific claim is drawn from it. These searches strengthen the prior-work boundary rather than establish priority.


## RC4 strict follow-up,26 November2026

Current verdict/evidence: STRICT_ACCEPTANCE_REVIEW.md. Separately frozen144-case/16-seed-family sensitivity adds linear and48/24,96/48,192/96 MLPs with matched60-record inputs and a nested FSDD100-record reference. Complete audits and9 exact first-seed replays pass. Descriptive FSDD mean Z ranges[-.0025,.1250],WISDM[-.0525,-.0050]. This is conditional protocol sensitivity, not a stable positive architecture-wide effect,population null or repair of failed512-seed decisions. Learning quality differs and budget also changes optimizer steps. Post-hoc utility descriptions do not establish harm.

Representation-level monitoring (arXiv2605.22266v1 SectionsIII-IV) and historical availability correction (doi10.3390/electronics15204746 Sections3-5/Algorithm1) are additional inspected prior work. The current study does not introduce/evaluate either method. Official UCI287 source acquisition failed404;no new cohort claimed. Acceptance-level contribution significance,independent-person transfer and venue/human approval remain open. No mitigation,trust or accepted-policy change.


## RC5 external utility and future-work update

Current evidence: GAP_CLOSURE_REPORT.md; source/later-work boundaries: FUTURE_WORK_AUDIT.md. Official UCI-HAR used input payloads and derived arrays verify exactly;24 participants excluded from six-person development support a temporal-CNN test. All128cases,32 shared seed families,four disjoint cohorts and14 arms/case are retained. Time-averaged rejection and paired accuracy-cost signs disagree:26/768 positive rejection without positive cost;241/768 positive cost without positive rejection,including35 at the operational.02reference. Seven selected complete cases replay exactly. These are dependent finite-panel counterexamples,not prevalence or demographic harm.

Mean crossed utility interaction G=.001337,primary conservative bounds[-1.319968,1.322642]; the secondary paired-t interval also crosses zero. General positive amplification remains unestablished; no new confirmation rule or sample extension. Entire-continuation full-reference accuracy differences are separate from the omission interaction and do not rank deployable defenses. Per-person performance near.178 remains visible. Source provenance and an additional collection/model/utility endpoint improve validation; acceptance-level significance/priority is not guaranteed.

Chang–Shokri2023 already studies shared-model bias propagation and per-round leave-one-client-out fairness influence. FBP2024,FLUX2025,ARC2025,CBDF2025 and PrivFairFL overlap broad future-work leads. None is claimed invented here. Physical queued arrivals, private diagnostic access, demographic data or a deployable mitigation are distinct extensions; current uncertainty and weak outcomes stay in limitations. No accepted-policy change,trust/threshold update,push or TeX build.
