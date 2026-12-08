# Response and revision record: RC3

26 November 2026, Asia/Karachi. Review source: `CONFERENCE_REVIEW_RC2.md`. The same assistant performed a simulated skeptical review and authored the revision. No external review, independent reviewer or conference decision is claimed.

The pre-revision recommendation was **weak reject for an unspecified general research conference**. A negative result alone is not a rejection reason. The substantive risks concern contribution sufficiency, the distinction between estimands and limited validation. Editing cannot establish missing novelty or generalization.

| Comment | Action actually completed | Status and evidence |
|---|---|---|
| R1: contribution | Rewrote the introduction around implementation evidence, control validity and recorded-input sensitivity. Generic client influence remains prior work. Removed the project-history framing from the main contribution. | Wording addressed; publication-level novelty/utility **still open**. `paper/sections/introduction.tex` |
| R2: experiments/estimands | Added a design table distinguishing natural-trigger, donor, input-cube, balanced omission and contextual studies. Defined aggregation-only omission, the fixed fork, rejection before later aggregation and utility after it. Stated that $T_i$ compares own omission with other-client omissions, not full-cohort aggregation. | Addressed in scope. `tables/experiment_map.tex`, `sections/methodology.tex` |
| R3: focal selection | Added the exact record-weighted training-centroid rule, pre-subsampling training pool and tie-break. Audited all confirmation provenance: FSDD has six observed speakers but one focal identity in all512 cases; WISDM has20 observed participants,18 focal identities, with a maximum120 focal roles. Added component means and the distinction between a positive Z and positive focal self-response. | Addressed definition/coverage; new-person validity **not established**. `analysis/reviewer_descriptives_v1/` |
| R4: uncertainty/criteria | Retained all frozen means, intervals, failed decisions, sample sizes and margins. Described .10 as an operational reference, not a validated fairness/harm tolerance. Explained conditional seed/cohort inference and why no extra seeds or favorable primary analysis is used. | Interpretation addressed; both scientific confirmation criteria **remain unmet**. |
| R5: mediation | Restricted joint-substitution language to recorded branch inputs and preserved the caveat that hybrid cohorts need not be realizable trajectories. No natural indirect effect or general necessity is claimed. | Addressed in scope. Main abstract/results/limitations retain qualifications. |
| R6: benchmark relevance | Moved the full50-run gradient protocol, numerical table and clipping failure to `supplement.tex` through `sections/contextual_benchmark.tex`. Added dataset, architecture, exact seeds and median-convention details. Main text explicitly points to the supplement and denies primary-endpoint/defense-ranking relevance. | Addressed without suppressing unfavorable outputs. No new comparator training. |
| R7: external validity | Made fixed-pool, role imbalance, training-record weighting, attrition, source-order evaluation, architecture and local-budget limitations explicit. Existing data/quarantine evidence is retained. | Scope/reporting addressed; independent-participant and architecture validation **remain new research**. |
| R8: figure | Removed the untested feedback-cycle arrow. Replaced it with intervention-to-shared-model dataflow, separate focal/peer upload paths and a later-reference path. General exclusion hypothesis remains labeled UNVERIFIED. No increasing-risk direction is drawn. | Source corrected; visual rendering remains for Overleaf. |
| R9: presentation/reproducibility | Led results with the main confirmation; moved legacy chronology later. Corrected thousands separators and DATT/orchestrator attribution. Replaced prospective acceptance wording with completed clean-replay evidence and a distinct RC3 research-snapshot identifier. | Addressed at source level. Source/citation/number checks run for paper and supplement; no TeX build. |
| R10: submission | Prepared RC3 main and supplementary source, reviewer comments, response matrix, hashes and replay guidance. Preserved prior review archives. | Package prepared; venue/page/anonymization requirements, author approval, original proceedings identifier and Overleaf rendering **remain open**. |

## New executed analysis and checks

Only an additive post-review descriptive audit was needed; no model training, seed extension, new confirmation decision or statistical rescue was performed. It reads the512 recorded provenance files per dataset and checks role/exposure totals and component-mean identities. The output CSVs identify each participant's cohort and focal-role counts; they are not additional inferential tests.

```sh
../.venv-research-clean-py312/bin/python -m analysis.reviewer_descriptives
../.venv-research-clean-py312/bin/python experiments/verification/check_paper_source.py ../research_docs/evidence/reviewer_revision_v1/paper_source_checks_final.json
../.venv-research-clean-py312/bin/python experiments/verification/package_review.py --revision rc3
```

Source checks include all reachable main/supplement sources, citations, labels, graphics, braces, frozen-result numbers, failed-decision statements, primary-results ordering, role-count assertions and malformed thousands separators. They cannot validate final page count, typography or complete TeX compilation. The original pytest suite was not repeated because accepted code and dependencies did not change.

## Honest post-revision assessment

The avoidable interpretation and presentation problems are corrected. The revision is a clearer, reproducible **bounded measurement/falsification case study**. I would not upgrade it to submission-ready for a general conference solely because these edits are complete. Its key remaining risks are novelty/utility beyond prior influence work, one architecture/fixed data pools and the unmet confirmation criteria. Failed sufficient criteria are not proof of no effect; selecting a narrower post-hoc primary interval would not resolve this review. A suitable venue and external scientific critique can assess whether the audit/control findings are a sufficient contribution. Those are not resolved by an internal review or a supervisor label.

Any next experimental phase should define a materially new question and freeze its design. It must not retrospectively replace the completed primary decisions. No mitigation, persistent trust, BRAE threshold change, push, upload or local manuscript compilation occurred.
