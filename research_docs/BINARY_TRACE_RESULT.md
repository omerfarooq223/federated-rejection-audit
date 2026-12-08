# Binary rejection traces and accuracy costs

29 November 2026. The revised ICIT title is **Identical Rejection Traces Can Conceal Different Client Accuracy Costs**. This study responds to the remaining significance objection by testing what any summary of the specified full binary observation can recover. The existing positive-contrast and absolute-frequency comparisons remain as empirical context.

The observation consists of the ordered cohort identities, target client slot, held-out sample count for the target, and all 360 native BRAE rejection decisions across six clients, six omission arms, and ten later rounds. Archived label groups use exact equality of that observation. For two measured costs on the same group, a deterministic estimate must incur absolute error at least half their gap on one run. A threshold classifier must assign the same label to both. On the fixed archive, the minimum classification error count is the sum of minority label counts across groups. These are elementary indistinguishability arguments applied to realized simulator records. Seeds, model states, continuous scores, and extra telemetry lie outside this observation channel.

| Evidence | Measured result |
|---|---|
| Archived UCI-HAR BRAE panel | 64 cases, 384 observations, four mixed-label groups, 12 minimum classification errors on the fixed archive |
| Largest archived witness gap | Participant 21, cohort 2, seed families 1 and 2, 39 test windows, costs 1.23 and 21.64 percentage points |
| Pair-specific lower bound | 10.21 percentage points maximum absolute error for any deterministic estimator limited to this observation |
| Fresh fixed protocol | Six new seeds crossed with all four fixed cohorts, 24 cases, 288 continuation branches, 144 client observations |
| Fresh matches | 13 cases and 78 client observations match an archived trace. Eleven cases and 66 client observations have no match |
| Opposite-label matches | 15 fresh observations in ten cases and all six seed families. Four fresh labels are above the threshold and 11 below |

The witness was selected retrospectively by largest cost gap. The fresh comparison was specified before training. It compares exactly the frozen archive and fresh cohorts under the same settings. The event is a descriptive match count, with no new success cutoff or population confidence claim. The distinct FLTrust, FSDD and WISDM results concern summary misses. They do not establish complete-trace ambiguity for those settings.

## Reviewer reassessment

The prior question about significance is now answerable with a full-trace counterexample on the same held-out records and a fresh recurrence check. The strongest empirical claim applies to BRAE on a fixed UCI-HAR panel and to the declared observation channel. The simple mathematical argument gives a concrete consequence of the measured pair. It does not supply a new aggregation algorithm or a full theoretical model. A strict internal reviewer can recommend **Accept for ICIT as a scoped measurement paper**. A Strong Accept assessment remains difficult to justify where the reviewer prioritizes methodological novelty, validation on new participants, or trace-level replication under other aggregation rules. The extra runs address new training seeds and leave those dimensions open. Author approval, reviewer delivery, and the new PDF layout are separate from this assessment.

## Storage cleanup

Removed 5,979 source-backed Python cache files, totaling 157,908,317 logical bytes and an estimated 171,532,288 allocated bytes (about 164 MiB). The verifier skipped tracked and RC6-manifest files and did not follow symlinks. The active research environment imported Torch, NumPy, SciPy and pandas after cleanup. Prior experiment outputs, installed package sources, datasets and reviewer archives remain available. The reviewer update is a supplement to the existing base archive, avoiding another full copy of earlier results. The new experiment contributes its own evidence and occupies additional space.

## Verification and delivery

All 24 fresh cases completed in 291.51 seconds on CPU. The independent audit verified 8,640 fresh native rejection decisions and 10,224 minibatch plan hashes, and reproduced both archived witnesses and the preselected first fresh case exactly. Witness held-out indices agree. The fresh shell log is empty, so the recorded manifest and per-case progress supply the execution receipt. All 18,632 prior RC6 scientific payloads match their hashes. The Overleaf ZIP passes content checks. The new 3.2 MiB reviewer supplement combines with the existing base reviewer archive and reproduces the result after extraction. New PDF layout and external artifact delivery remain pending.
