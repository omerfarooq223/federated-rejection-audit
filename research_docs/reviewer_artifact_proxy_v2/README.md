# Mentor and peer artifact for the rejection–utility study

The archive reproduces the focused ICIT manuscript's UCI-HAR, FSDD, and WISDM omission diagnostics from processed data and raw outcomes. The tested training environment is macOS ARM64, Python3.12.13. Model-level exact replays have been checked on that platform. The numerical analyses operate on the supplied outcomes.

## Verify and analyze

1. Extract reviewer_artifact_proxy_v2.zip into a fresh directory.
2. Run `python verify_artifact.py` from its top directory. It checks every packaged hash and restores deduplicated source snapshots from matching central files.
3. Create a Python3.12 environment. Install `requirements-analysis.txt` for numerical analysis, or use `requirements-training.lock` for the tested training package versions/hashes. Package-wheel availability depends on platform.
4. Enter `ASFL-IoT-Research/` and run the following commands with that environment's Python. Every output directory must be new.

```
python -B analysis/analyze_proxy_confirmation.py --out analysis/reviewer_primary
python -B analysis/mentor_peer_response_metrics.py --out analysis/reviewer_costs
python -B analysis/proxy_membership.py --out analysis/reviewer_membership
python -B analysis/proxy_example.py --out analysis/reviewer_example
python -B experiments/verification/audit_mentor_peer_metrics.py --out analysis/reviewer_metric_check
```

The bundled original analyses supply the immutable references for comparison. `analysis/proxy_confirmation_v1/summary.json` has11/16 and9/16 primary seed events. `analysis/reviewer_response_metrics_v1/summary.json` contains the cost denominators, magnitudes, and external studies. Output paths in those records identify their raw inputs.

## Reproduce the revised reporting comparisons

From `ASFL-IoT-Research/` run:

```
python -B analysis/compare_rejection_summaries.py --out analysis/reviewer_round2
python -B experiments/verification/audit_rejection_summaries.py --analysis analysis/reviewer_round2
```

The reference output is `analysis/rejection_summary_comparison_v3/summary.json`. The audit independently reconstructs capture using cutoff tie weights and exact hypergeometric probability masses. The source is the current ICIT draft titled *Binary Rejection and Client Accuracy in Matched Federated Omission Audits*.

## Replay training and audit raw traces

```
python -B experiments/verification/audit_proxy_confirmation.py --out analysis/reviewer_primary_audit
python -B experiments/verification/audit_omission.py --batch experiments/results/proxy_external_fsdd_v1 --out analysis/reviewer_fsdd_audit
python -B experiments/verification/audit_omission.py --batch experiments/results/proxy_external_wisdm_v1 --out analysis/reviewer_wisdm_audit
```

These commands verify complete raw traces and perform first-case replays. To rerun full studies into new directories, use `experiments/pilot/proxy_confirmation.py` with `experiments/configs/proxy_confirmation_v1.json` and `--domain brae` or `--domain fltrust`, or use `experiments/pilot/omission.py --mode balanced` with either new external config. Frozen protocol documents are included under research_docs/.

The exact-reference helper's internal phase name calibration selects all twelve continuation trajectories. Its dummy score is unused by the proxy study. The new external configs retain a legacy frozen_utc field from their base protocol. The new study's client_date and evidence/rejection_response_v1 freeze files record the29November2026 experiment and its pre-training fingerprints.

## Scope and provenance

The UCI-HAR primary replication evaluates24known people, four fixed cohorts,16fresh seed families/rule and128cases. External protocols use16fresh seeds/domain, six fixed FSDD speakers, and six-person WISDM cohorts sampled from20eligible users. Seed-event sizes differ across these protocols. All event frequencies condition on the stated datasets and preprocessing. Historical raw outcomes needed for the membership diagnostic are included separately from the prospective study.

Processed caches, source notices, preparation code, source URLs and hashes are included. Raw source archives can be obtained from the URLs in data manifests for preprocessing reconstruction. No package ownership or data license is inferred from inclusion in this local reviewer archive. The accepted implementation reference is98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563. Research code is identified by the artifact hash manifest.

The archive is prepared locally for author/reviewer delivery. No public identifier has been assigned. Submission-system attachment or author-approved archival delivery remains necessary for reviewer access.
