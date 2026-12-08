# VFAST journal development pilot

8 December 2026. **J02 decision: no-go for the frozen development protocol.**
The development run completed, and the independent verification reproduced
the gate decision. Neither evaluation cohort was trained or evaluated.
There are no prospective telemetry comparison results from this run.

## Dataset and protocol

The two official WISDM 2019 endpoints did not deliver a complete archive
within their acquisition limits. The transfer logs and incomplete files
are retained. Before model evaluation, we used the planned MotionSense
fallback. The official accelerometer ZIP matched the Git blob at
`261cb0d60611a049ab38127738e42cc510ed50f4` and passed an archive integrity
check. The committed source notice and README are stored locally alongside
the archive. [MotionSense source](https://github.com/mmalekzadeh/motion-sense/tree/261cb0d60611a049ab38127738e42cc510ed50f4)

The split and preprocessing produced 22,000 nonoverlapping windows and
21 eligible participants out of 24. Each participant needed at least
10 training, six validation, and 10 test windows per activity. The
latest trial of each activity was held out for test. Validation used
an earlier trial or a separated chronological block of the only earlier
trial. An independent check verified disjoint sample offsets and unique
retained half-window hashes. One six-person cohort was assigned to
development, two disjoint six-person cohorts to evaluation, and three
eligible participants to reserve. No participant was reassigned after the
pilot. Model and gate evaluation used development validation records.

The frozen configuration used eight seeds, a 60-round warm-up and a
10-round continuation after each of six matched omission interventions.
It reused the native BRAE implementation and thresholds. The CNN input
was adapted from nine input channels to three accelerometer axes.
The first launcher failed before training because a worker tuple omitted
its mode. The retry changed that argument and used the same frozen seeds,
configuration and gates in a fresh output directory. The first case
reproduced its fork state, minibatch plan hashes, all outcomes, and all
final model hashes when the omission arms ran in reverse order.

## Development measurements

| Quantity | Frozen requirement | Observed |
| --- | ---: | ---: |
| Completed development cases | 8 | 8 |
| Mean pre-fork validation accuracy | At least 60% | 73.27% |
| Client observations with qualifying cost | At least 6 | 4 of 48 |
| Cases with at least one qualifying cost | At least 3 | 4 of 8 |
| Branch-order replay | Exact | Exact |

A qualifying cost is the ten-round mean matched omission cost of
at least two percentage points plus the numerical buffer. The four
costs above the threshold were 2.61, 3.19, 4.79, and 17.44 percentage
points. The observed count and the frozen minimum determine the no-go.
The result describes this development cohort and configuration.

The eight warm-ups and complete reference replays took 25.00 seconds
of combined batch wall time on the Apple M2, using four workers with
one PyTorch thread each. The separate reverse-order check took 7.27
seconds. Maximum measured worker RSS was approximately 375 MiB, and
development output totaled 5.42 MB. Training and verification used
the local CPU.

A separate historical witness audit verified 8,640 native binary
decisions and 10,224 minibatch plan hashes and replayed both archived
witnesses and the first fresh case exactly. The accepted source and
tracked baseline results match the original commit. The independent
MotionSense gate audit reconstructed all 48 costs from saved accuracy
records and verified that they used development validation data.

## Evidence and status

- Frozen config: `ASFL-IoT-Research/experiments/configs/journal_motionsense_dev_v1.json`.
- Raw successful run: `ASFL-IoT-Research/experiments/results/journal_motionsense_dev_v1_retry1/`.
- Failed launcher: `ASFL-IoT-Research/experiments/results/journal_motionsense_dev_v1/`.
- Commands, exits, source hashes, acquisition logs and independent audit:
  `research_docs/evidence/vfast_journal_v1/`.

J00 and J01 prepared the estimand and independent dataset. J02 completed
with a no-go. J03–J06 remain open. Before another confirmatory launch, a
separately frozen feasibility study must determine which independent panel
can support the planned comparison. Preserve the original threshold,
pilot, and decision. The current timings support local CPU execution.
