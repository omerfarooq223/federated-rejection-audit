# Strict acceptance review and fixed improvement protocol

26 November 2026, Asia/Karachi. This is a simulated skeptical review by the authoring assistant, not an independent external conference review. An accept verdict is an evidence-based judgment, not a requested output. Venue unspecified; the bar below assumes a full research conference. Negative results alone are not disqualifying.

## Rubric fixed before the new study

Scores:1 = seriously deficient;2 = major weakness;3 = credible but materially limited;4 = convincing within declared scope;5 = exceptional. A proper accept requires contribution/significance and technical/inferential validity each≥4, no unsupported central claim, adequate validation for the chosen scope, reproducible evidence, and complete submission checks. A weighted average cannot conceal a failed critical gate. “Easy accept” additionally requires no unresolved major scientific objection and cannot be guaranteed by internal review.

| Gate | RC3 assessment before new results | Score |
|---|---|---:|
| Contribution beyond prior work | Generic influence, minority rejection and simple mixture algebra are prior/elementary; the importance of this particular audit is not yet compelling |2|
| Technical correctness and causal interpretation | Finite-state diagnostics and restricted input recombinations are explicit; no natural mediation claim |4|
| Statistical validity | Frozen decisions/failures retained; bounds valid under stated seed model; mean uncertainty does not establish the proposed broad mechanism |4|
| Validation and transfer | One MLP family, fixed participant pools, one focal FSDD speaker; no architecture sensitivity or untouched cohort yet |2|
| Reproducibility | Baseline preservation, clean replay, raw logs and complete trace audits are strong; public archive/independent lab reproduction absent |4|
| Focus, presentation and submission | RC3 clarifies estimands; final rendering, venue fit and metadata remain unverified |3|

**Pre-study recommendation: weak reject.** This recommendation is not caused merely by failed positive/equivalence criteria. It reflects unresolved contribution significance and limited transfer. Scores will not be changed to meet a desired verdict.

## New material question, not a repair of the completed trial

Execute an explicitly exploratory architecture/local-budget sensitivity study. Fix16 unused seed families, both existing datasets, and all listed model variants before outcomes. Common-budget models: a linear softmax classifier and MLPs with hidden widths48/24,96/48 and192/96, each with60 training records/client. Add an FSDD96/48,100-record reference, preserving class balance (six versus ten records per label). This gives144 configurations if both existing datasets pass input checks.

Data/cohorts, train/test split, preprocessing and focal rule remain fixed across architectures within each seed/dataset. Minibatch order must be precomputed independently of model-constructor RNG consumption; record and compare its hashes. Same-budget cases share actual selected records and all local index permutations. The60-record FSDD set is a class-balanced subset of its100-record reference; WISDM uses a fixed subset of its64-record selection. Initialization differs across architecture shapes; only the two same-shape FSDD budget cases can share exact initial parameters.

Use fixed round10, horizon30, six equal-budget omission arms and unchanged BRAE thresholds; all clients honest, uniform weights, no DATT/PFL/noise. Primary sensitivity quantity is the paired per-seed change in Z between each listed variant and the96/48,60-record reference, reported descriptively with signs/ranges and no confirmatory pass criterion. Retain all variants, including adverse or zero responses. No tuning or sample expansion. These outcomes cannot replace the completed512-seed criteria or establish a population effect.

Verify the new isolated local trainer against accepted SGD on identical batches and prove index-plan agreement across widths before training. Use a separate experimental process/module; do not edit accepted source files or frozen prior experiment code. Expected CPU budget15minutes and below0.5GiB process RSS, no GPU.

## Other acceptance objections

Investigate whether an official, untouched participant dataset is accessible and has auditable identities/splits. No model training may use an incomplete/invalid archive or assumed participant order. A failed acquisition remains a blocker, not evidence of external validation.

A separate analytic functional-equivalence audit may test what full-parameter rejection means, using the known softmax common-logit-shift symmetry. If tested, freeze its inputs before outcomes, label it a constructed filter-input certificate rather than naturally occurring honest behavior, cite primary sources and do not claim the underlying symmetry or parameter nonidentifiability is novel. Do not implement a mitigation.

No further seed extension of the old confirmation, primary-interval substitution, persistent trust, threshold change, upload, push or local TeX build is allowed. The final review must retain unresolved critical gates even if the additional experiments execute successfully.

## Executed study and post-improvement review

The fixed protocol completed **144 configurations on16 fresh paired seed families**, excluding808 earlier configured seeds before outcomes. Config SHA-256:`d350d7b656eaf1d1f3d81fa72444b7cfe5163c532908c7711612cf34b84f632a`. This is a new exploratory architecture/local-budget question on existing people, not a repair or extension of the old512-seed confirmation. All variants are retained; no new confirmatory p-value or population interval is asserted.

| Variant | Mean Z | Positive/zero/negative | Paired mean difference from same-domain MLP96/60 |
|---|---:|---|---:|
| fsdd_linear_n60 | 0.1250 | 3/11/2 | 0.1250 |
| fsdd_mlp48_n60 | -0.0025 | 0/15/1 | -0.0025 |
| fsdd_mlp96_n60 | 0.0000 | 1/14/1 | 0.0000 |
| fsdd_mlp192_n60 | -0.0025 | 0/15/1 | -0.0025 |
| wisdm_linear_n60 | -0.0050 | 0/15/1 | 0.0025 |
| wisdm_mlp48_n60 | -0.0525 | 0/14/2 | -0.0450 |
| wisdm_mlp96_n60 | -0.0075 | 0/14/2 | 0.0000 |
| wisdm_mlp192_n60 | -0.0175 | 0/13/3 | -0.0100 |
| fsdd_mlp96_n100 | 0.0575 | 1/14/1 | 0.0575 |

Same-budget partitions, training-only transforms, test records and actual local minibatch permutations match across architectures within seed/domain. The60-record FSDD partitions are class-balanced subsets of the100-record partitions; same-shape budget conditions share exact initialization. Different widths cannot share identical parameter tensors. Changing the local record count also changes optimizer-step count; the budget comparison does not isolate sample count or match FLOPs. Learning quality differs: mean focal held-out accuracy is .531875 for FSDD linear/60 and .190625 for MLP96/60. These are fixed hyperparameters, not tuned performance competitors.

Post-hoc descriptive focal own-omission accuracy minus average other-client omission accuracy has FSDD variant means[-.04575,-.00075], WISDM[-.0010,numerical zero]. These are not comparisons with full-cohort training, have no registered harm decision and do not make rejection a utility-loss or demographic-harm measure.

**Checks actually executed:**3 new targeted tests passed in7.99seconds, including bitwise equivalence to accepted SGD on identical minibatches, cross-width/index coupling and nested balanced budgets/initialization. Complete audits validate160704 branch and7776 warm-up client-event rows, all144 endpoint matrices, source/data/partition hashes, geometry, assignments, contribution ages, weights and outcome links. The first configured seed of each of9 variants replays exactly, including final parameter hashes. Dependent trace rows are not independent experimental units; internal replay is not external replication.

The first audit failed during replay metadata serialization because its caller retained a transient simulation object. The failed output/log remains in `analysis/architecture_sensitivity_audit_v1/`. Clearing the audit caller's transient state fixed the checker without changing training source, raw results or frozen configuration. The full successful audit is `analysis/architecture_sensitivity_audit_v2/`.

A later review-document generation attempt failed on an absent CSV field before saving any documentation. A shell continuation started packaging too early. The resulting first package is preserved as `submission_review_rc4_attempt1_incomplete/`; it is not the final review package. The corrected review uses the actual variant-name field and a new immutable final RC4 directory. These tooling failures do not remove or replace scientific cases.

**Resources:** Apple M2 CPU,4torch threads,8GiB laptop RAM. Process wall time307.53seconds; internal timer302.88seconds; maximum RSS377831424bytes (360.33MiB),zero swaps. CUDA/GPU not used or needed. This is a local timing measurement, not a cross-machine speed comparison.

**Untouched cohort:** the official UCI287 page lists a zero-byte download; the static ZIP and legacy directory returned404. No valid archive or new participant records were acquired/trained on. Failed acquisition logs are under `data/chest_accel/`. Official source: https://archive.ics.uci.edu/dataset/287/activity%2Brecognition%2Bfrom%2Bsingle%2Bchest%2Bmounted%2Baccelerometer. This gap is not an external-validation pass; a GPU would not resolve source access/identity validity. Other earlier failed downloads remain unused.

**Prior-work check:** inspected primary full HTML for Pérez-Corral et al., arXiv2605.22266v1 SectionsIII-IV (activation-affinity client monitoring) and Ma et al., doi10.3390/electronics15204746 Sections3-5/Algorithm1 (historical availability correction and robust aggregation). Related work/bibliography now state the method overlap and non-evaluation boundary. Review metadata: `evidence/strict_review_v1/primary_source_review.json`. An abstract-only CVPR lead and browser-challenged OpenReview lead were not used for inaccessible algorithm claims. This targeted search is not an exhaustive novelty proof. No new detector/defense or persistent state was implemented. The optional constructed symmetry certificate was not executed and has no claimed result.

## Verdict against the unchanged strict rubric

| Gate | Score/5 | Assessment after executed improvements |
|---|---:|---|
| Contribution/significance |2| The control/source audit is credible, but an acceptance-level scientific consequence beyond known client influence and outlier rejection remains unestablished. Experiment count cannot establish this. |
| Technical correctness |4| Estimands, temporal ordering and recorded-input limitations are checked; no universal exclusion claim. |
| Statistical validity |4| Frozen failures, conditioning and dependence retained. New small sensitivity study is descriptive. This assesses valid interpretation, not successful confirmation. |
| Validation/transfer |3| Linear/three MLP widths and nested budget improve coverage; existing people/features, unequal learning quality and no new cohort still limit transfer. No CNN, sequence or real delayed-upload validation. |
| Reproducibility |4| Clean source/environment provenance, complete checks,9 new exact replays and preserved failures. No external lab replication/public identifier. |
| Presentation/submission |3| Supported main/supplement revisions and numeric/citation checks completed. Venue requirements, Overleaf rendering and final author approval unresolved. |

**Recommendation remains weak reject for an unspecified full research conference, not a proper or easy accept.** The unchanged contribution/significance gate requires≥4 and adequate validation. Neither execution success nor a requested verdict can meet it. Negative outcomes alone are not rejection reasons, and failed sufficient criteria are not proof of a null. This remains an internal simulated skeptical review by the same authoring assistant, not independent external peer review.

Remaining acceptance-critical work, in order:

1. Establish why this particular audit changes an important scientific or evaluation decision beyond prior client-influence/outlier work. The exact control-mixture and recorded-input findings are candidate value, not guaranteed conference-level sufficiency. Select a venue against the resulting contribution; stronger wording is not evidence.
2. For a broader empirical claim, obtain an untouched participant cohort with audited identities, splits and licensing; freeze a new adequately powered target and realistic model protocol before training. Reusing current participants or enlarging the old seed study cannot satisfy that gate.
3. Any meaningful harm/tolerance claim needs a justified utility endpoint and margin. Current utility summaries remain post-hoc descriptions; later rejection alone does not supply this.
4. Finalize venue/page/anonymization/disclosure, original proceedings metadata, author verification and Overleaf rendering. Human authors retain submission approval. No supervisor sign-off, GPU or local TeX build is needed for completed work.

## Reproduction and preservation

From `ASFL-IoT-Research/`, run the frozen config with `experiments/pilot/architecture_sensitivity.py --config experiments/configs/architecture_sensitivity_v1.json --out NEW_OUTPUT_DIRECTORY` using the clean environment. Raw outputs: `experiments/results/architecture_sensitivity_v1/`; descriptive analysis: `analysis/architecture_sensitivity_v1/`; auditor: `experiments/verification/audit_architecture_sensitivity.py`; all-case checks/replays: `analysis/architecture_sensitivity_audit_v2/`; tests: `experiments/verification/test_architecture_sensitivity.py`. Exact commands/exits/stdout/stderr/resources are in workspace `research_docs/evidence/strict_review_v1/`. `analysis/write_architecture_section.py` is a historical authoring record; do not rerun it over future reviewed sources.

Source checks pass for18 distinct cited keys,6 labels and21 reachable sources/assets; no TeX engine was invoked. All60 tracked reference files were checked, with only the pre-existing`.gitignore` difference. Accepted code/archives and15166 RC3 scientific payloads remain byte-identical. Both old512-seed confirmation criteria remain failed. RC1-RC3 archives are preserved. RC4 is a local review snapshot, not a submission/public release. No push/upload, mitigation, persistent trust, BRAE threshold change, primary-interval substitution or further seed extension occurred. No automatic new grid is pending to chase a desired verdict.


## RC5 subsequent evidence,26 November2026

The earlier RC4 scores/verdict above are historical. GAP_CLOSURE_REPORT.md records the new independently developed UCI-HAR temporal-CNN protocol,24 external participants,128 fully audited cases and seven exact replays. The source/model/direct-utility gaps have executed evidence; validation improves within the bounded scope. Fixed-panel proxy counterexamples add a concrete measurement consequence. Mean-interaction uncertainty and uneven per-user learning remain; neither old512-seed decision is repaired. No acceptance verdict is manufactured. Contribution significance/priority versus prior influence,bias and behavior work and venue-specific finalization remain open. Current limitations are not hidden as future work; FUTURE_WORK_AUDIT.md traces the genuine extensions and existing solutions.
