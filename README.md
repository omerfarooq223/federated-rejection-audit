# Identical Rejection Traces Can Conceal Different Client Accuracy Costs in Federated Learning

[Federated Rejection Audit](https://github.com/omerfarooq223/federated-rejection-audit) contains the code for measuring how omitting one update affects a client's test accuracy. The experiments use [ASFL-IoT v1.0.0](https://github.com/omerfarooq223/ASFL-IoT-Research/tree/v1.0.0) as the BRAE baseline.

## Experiments

- **Baseline reproduction.** The pinned ASFL-IoT CPU run on the digits dataset
  reproduced 92.0% final accuracy and 0.9184 macro-F1 for seed 42. All nine
  upstream tests passed in the recorded run. The separate trust-admission CLI
  run did not reproduce the archived trust summary.
  [Baseline reproduction record](research_docs/BASELINE_REPRODUCTION.md)
- **Matched omission and natural rejection.** The main audit replays a shared
  training state, omitting one contribution per arm. A client's accuracy cost
  is the mean held-out accuracy when each peer is omitted minus its held-out
  accuracy when its own contribution is omitted. A separate audit uses
  equal-budget inclusion swaps at naturally triggered BRAE rejections. The
  study includes BRAE panels on UCI-HAR, FSDD, and WISDM, and an adapted FLTrust
  comparison on UCI-HAR.
  [Experiment protocols and controls](experiments/README.md)
- **Identical-trace evidence.** In the fixed UCI-HAR BRAE panel, two replays
  for the same client and cohort shared all 360 recorded rejection decisions.
  Their measured costs were 1.23 and 21.64 percentage points, a gap of 20.41
  points. Across six held-out seed families, 15 observations matched a
  reference trace with a cost on the other side of the two-point threshold. This result
  concerns complete traces in the fixed UCI-HAR BRAE setting. The other
  panels test what rejection summaries miss.
  [Trace evidence and replay checks](research_docs/BINARY_TRACE_RESULT.md)
- **Follow-up analyses.** The conference archive compares robust and plain
  continuation, evaluates binary and continuous audit signals with seed
  families and cohorts held out jointly, and includes an exploratory CPU
  pilot with four prespecified training stages. Continuous telemetry
  improved ranking by average precision in the reported holdout runs,
  while mean absolute error increased.
  [Analysis and training-stage reproduction guide](research_docs/evidence/icit_round2_v1/REPRODUCE.md)

## Reproducing the experiments

Use a separate checkout of ASFL-IoT v1.0.0 at commit
[`98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`](https://github.com/omerfarooq223/ASFL-IoT-Research/commit/98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563).
This repository supplies experiment runners, frozen configurations, analysis,
and verification scripts. Full replay requires the separately retained
inputs and raw outputs. Manuscript files and submission packages are kept
locally. [Setup and evidence guide](RESEARCH_README.md)

## Participant sensitivity

To check how each participant affects average precision, run the following
command from the repository root with the prediction supplement.

```sh
python3 analysis/participant_sensitivity.py /path/to/icit_round2_supplement.zip
```

The script also accepts the extracted `statistics` directory. It scores the
saved predictions with each participant excluded in turn and writes the
results as JSON to standard output. The models stay fixed. The supplement
is separate from the source release.
