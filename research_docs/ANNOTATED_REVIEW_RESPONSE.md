# Mentor and peer response to annotated comments on the ICIT 2027 draft

29 November 2026. These comments came from mentors and peers, not from an ICIT
program committee. The author-facing revision is the self-contained
\`ASFL-IoT-Research/paper/icit2027_standalone.tex\`. This response covers the 40
comments in \`Blockchain_Project_Annotated_Review.pdf\`, in page order. It records
the status of the comment, including requests that require a separate scientific
study.

| Comments | Disposition |
|---|---|
| 1–7, framing and novelty | Title, abstract, and introduction distinguish the offline six-arm trace from a single factual history. The 20.41-point gap is the largest archived gap. Both fresh denominators and the fixed archive are stated. Added the matched natural-rejection diagnostic and Chen et al.'s verified PVLDB contribution-estimation comparison. The audit interface is a defined stress test. |
| 8–14, related work and intervention | Related work separates coalition valuation, later influence, and client-specific matched costs. Methodology states the exact fork weights, bypass of native selection at the controlled fork, shared keyed minibatches, and evaluation-only held-out data. It identifies the 64-case archive separately from the 128 historical BRAE cases and reports the full-cohort contrast. Precursor replay and forked simulator verification are distinct. Existing source snapshots, manifests, clone-hash checks, and replay evidence are retained. Native BRAE geometry is unchanged. Separate component and delta-geometry studies, new participant data, and extra clone/order tests remain open. |
| 15–21, methods and inference | FLTrust sign, root data, clipping, normalization, and all-zero outcome are explicit. Seed counts, with-replacement sampling and fixed panel are stated. The archive analysis now reports repeated-trace coverage and the ranges for mixed groups. FSDD and WISDM use fixed-corpus inference and distinct event units. New single-run predictions directly test whether continuous signals add useful information to binary histories. A native FLTrust fork and application-level cost calibration remain open. |
| 22–28, results | The witness has 55 rejected decisions out of 60 for the focal client and zero out of 300 for peers. Its seed IDs and trace hash are in the archived summary. The 12/384 minimum error is in-sample. Fresh matches, direction counts, and all four panel denominators are explicit. A family-cluster bootstrap supplements the seed-family recurrence bounds. Matched-budget comparisons remain descriptive. Robust and plain estimates and original intervals are now in the main paper. Paired inference on ranking differences and a reporting precision analysis remain open. |
| 29–35, sensitivity and reproducibility | The paper gives both qualifying and total denominators in the high-reference-accuracy stratum and reports cross-entropy as a second outcome. The repeated-record caveat and the concentration of FSDD misses are explicit. Full-trace equality, target-only equality, and nonpositive rejection contrast have separate meanings. The manuscript reports the fresh run's CPU wall time and bounds the privacy and computation claims. New recording/session sets, controlled convergence comparisons, per-client class performance, communication/memory benchmarks, and reviewer-facing artifact hosting remain open. |
| 36–40, provenance and prior work | Main text names the reference BRAE module and distinguishes the audit simulator. The new analyses have exact input and source hashes. Added the published Chen et al. article and clarified Fed-Influence. Numerical reproduction of contribution-valuation baselines remains open. The ASFL-IoT reference retains its author-provided accepted status pending proceedings verification. The artifact stays local. Final CMT anonymity and supplemental-material instructions must be checked in the submission form. |

## Executed analysis

- **Trace and natural actions.** \`analysis/mentor_peer_trace_audit.py\` checks 160
  existing UCI-HAR, FSDD and WISDM cases. Each complete trace contains 360 bits.
  Cases are grouped by ordered cohort, target position, sample count, and exact
  trace. Case IDs and trace hashes are in
  \`evidence/reviewer_trace_v1/results/case_rows.json\`. The exact-one BRAE
  diagnostic conditions on all six honest updates being present and exactly one
  being rejected at the native gate. It verifies uniform weights for every
  forced arm at the fork. Trigger and qualifying counts are 39/64 and 7/39 for
  UCI-HAR, 13/16 and 13/13 for FSDD, and 8/16 and 1/8 for WISDM. No-trigger and
  multiple-rejection cases remain in the denominator and the trace audit.
- **Single-run telemetry.** \`analysis/mentor_peer_telemetry_audit.py\` uses ten
  pre-fork rounds on 128 historical BRAE and 64 historical FLTrust cases.
  Targets and feature histories come from separate portions of the record.
  Regression and label scoring standardize features using only training rows
  in each split. Seed and joint cohort holdouts are subsets of the same public
  corpus. Intercepts, binary frequency and ordered decisions, continuous-score
  variants, pooled MAE, RMSE, AP, and base rates are in
  \`evidence/reviewer_telemetry_v1/results/summary.json\`. This is a retrospective
  comparison. The results support further testing of score-based ranking.
  They provide no prospective prediction or magnitude guarantee.
- **Uncertainty.** \`evidence/reviewer_trace_v1/seed_bootstrap.py\` resamples
  recorded seed clusters, preserving each cluster's cases and client rows.
  All 10,000 resamples per panel had nonzero qualifying counts. The results
  are descriptive intervals and leave the original prespecified recurrence
  decisions intact.

The run directories record commands, exit status, stdout and stderr. Input
hash verification passed for 384 telemetry inputs and 352 trace inputs.
See \`BINARY_TRACE_RESULT.md\`, \`GAP_CLOSURE_REPORT.md\`, and
\`DIAGNOSTIC_REVISION_REPORT.md\` for the historical protocols, exact replays,
and original robust-versus-plain intervals. Source files for the two new
analyses are in the research checkout's \`analysis/\` directory. Each command
in its run receipt requires the archived inputs at their recorded paths and
a fresh output directory.

## Submission boundary

This revision supports the fixed-panel empirical audit. Complete-trace
ambiguity with different cost labels is established for the archived UCI-HAR
BRAE protocol. Cross-filter scope concerns rejection-summary misses and
single-run ranking. Exact ambiguity across new filters, new populations,
longer horizons, and adversarial participation are still outside the measured
scope. The recommendation for a larger algorithm, convergence, and cohort
grid remains a separate research program.

The current self-contained source compiled successfully in the desktop editor.
The public [ICIT instructions](https://icit.nu.edu.pk/cfp) require an IEEE
two-column PDF of at most six pages. Final Overleaf pagination, CMT review-mode
and artifact requirements, and coauthor approval remain submission checks.
