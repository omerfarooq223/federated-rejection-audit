"""Record executed RC4 evidence; manuscript authoring is already complete."""
from pathlib import Path
import pandas as pd
ws=Path(__file__).resolve().parents[3];repo=ws/'ASFL-IoT-Research';docs=ws/'research_docs'
p=docs/'STRICT_ACCEPTANCE_REVIEW.md';s=p.read_text()
s+='''
## Executed study and post-improvement review

The fixed protocol completed **144 configurations on16 fresh paired seed families**, excluding808 earlier configured seeds before outcomes. Config SHA-256:`d350d7b656eaf1d1f3d81fa72444b7cfe5163c532908c7711612cf34b84f632a`. This is a new exploratory architecture/local-budget question on existing people, not a repair or extension of the old512-seed confirmation. All variants are retained; no new confirmatory p-value or population interval is asserted.

| Variant | Mean Z | Positive/zero/negative | Paired mean difference from same-domain MLP96/60 |
|---|---:|---|---:|
'''
f=pd.read_csv(repo/'analysis/architecture_sensitivity_v1/variants.csv')
for r in f.itertuples():s+=f'| {r.variant} | {r.mean_Z:.4f} | {r.positive}/{r.zero}/{r.negative} | {r.mean_paired_delta_Z:.4f} |\n'
s+='''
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
'''
p.write_text(s)
p=docs/'PUBLICATION_PLAN.md';s=p.read_text();marker='## Where we are\n';i=s.index(marker)+len(marker)
s=s[:i]+'''
**RC4 strict follow-up:** [STRICT_ACCEPTANCE_REVIEW.md](STRICT_ACCEPTANCE_REVIEW.md) fixes a non-lenient rubric and records144 new architecture/local-budget cases on16 paired seed families. All cases/trace audits and9 exact first-seed replays pass;3 new tests pass. Coverage improves but no stable positive architectural asymmetry, new participant population or utility-harm claim is established. Failed tooling and official dataset404 acquisition attempts remain preserved. Both earlier512-seed criteria remain failed. **Strict full-conference recommendation remains weak reject, not submission approval.** Contribution significance and external-validation gates remain open; no automatic new grid is pending. CPU sufficed; no GPU intervention needed.

'''+s[i:]
s=s.replace('Sixteen primary experiment batches now contain **1,744 configurations/runs**','Seventeen primary experiment batches now contain **1,888 configurations/runs**').replace('This is not 1,744 independent people or replications.','This is not 1,888 independent people or replications.');p.write_text(s)
p=docs/'CLAIM_EVIDENCE_MATRIX.md';s=p.read_text()+'''

## RC4 strict follow-up,26 November2026

Current verdict/evidence: STRICT_ACCEPTANCE_REVIEW.md. Separately frozen144-case/16-seed-family sensitivity adds linear and48/24,96/48,192/96 MLPs with matched60-record inputs and a nested FSDD100-record reference. Complete audits and9 exact first-seed replays pass. Descriptive FSDD mean Z ranges[-.0025,.1250],WISDM[-.0525,-.0050]. This is conditional protocol sensitivity, not a stable positive architecture-wide effect,population null or repair of failed512-seed decisions. Learning quality differs and budget also changes optimizer steps. Post-hoc utility descriptions do not establish harm.

Representation-level monitoring (arXiv2605.22266v1 SectionsIII-IV) and historical availability correction (doi10.3390/electronics15204746 Sections3-5/Algorithm1) are additional inspected prior work. The current study does not introduce/evaluate either method. Official UCI287 source acquisition failed404;no new cohort claimed. Acceptance-level contribution significance,independent-person transfer and venue/human approval remain open. No mitigation,trust or accepted-policy change.
''';p.write_text(s)
p=docs/'RESEARCH_LOG.md';s=p.read_text()+'''

## Strict review and architecture sensitivity,26 November2026

Froze a strict rubric and a separate144-case/16-new-seed-family architecture/local-budget study. CPU run completed in307.53seconds,360.33MiB RSS,zero swaps. Three new tests passed. Full audit validates160704branch+7776warm-up rows and9 first-seed exact replays. The initial audit caller failed transient-object serialization; retained and corrected only caller reset. A document generator then failed before writes; shell continuation packaged prematurely. That first package is retained as submission_review_rc4_attempt1_incomplete;corrected final review uses a new RC4 directory. No scientific case/source/config was replaced.

Descriptive architecture responses vary;post-hoc utility analysis is labeled. Main/supplement sources and18citation/6label/21asset checks updated without compiling. Inspected new primary representation-monitoring/availability-correction methods. UCI287 static/legacy404 logs retained,no new cohort. All60 reference files checked,only prior.gitignore difference;15166 RC3 scientific payloads unchanged. Strict acceptance-critical contribution/transfer gates remain open. See STRICT_ACCEPTANCE_REVIEW.md and evidence/strict_review_v1/commands.json. No upload,push,mitigation,trust/threshold change or statistical rescue.
''';p.write_text(s)
for p in [ws/'AGENTS.md',repo/'AGENTS.md']:
    with p.open('a') as f:f.write('\n- RC4 strict follow-up (26 November2026): read parent research_docs/STRICT_ACCEPTANCE_REVIEW.md/current tracker. Separate144-case/16-new-seed-family architecture/local-budget study completed;3 new tests pass,full160704branch+7776warm-up audit and9 first-seed exact replays pass. Failed audit-caller/document-generation/early-package attempts and UCI287404 acquisitions remain preserved. Descriptive responses vary;no stable positive architectural effect,new participant cohort or utility-harm criterion established. Both old512-seed criteria stay failed. Strict internal full-conference recommendation remains weak reject:contribution significance/transfer open. RC1-RC3 archives and15166 prior scientific payloads unchanged;RC4 local review only. No authoring-script rerun over reviewed sources or automatic grid to chase acceptance. No GPU needed,no local TeX build/upload/push/mitigation/trust/threshold change.\n')
