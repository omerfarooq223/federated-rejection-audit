# Research source and evidence guide

This workspace records a follow-up audit of the ASFL-IoT BRAE filter and an adapted
FLTrust continuation. The audit compares held-out accuracy after a client's own
one-round omission with its mean accuracy after omitting each peer in turn. It
also tests what binary rejection records and continuous scores reveal about that
cost.

## Current journal study

Start with the [journal plan](research_docs/VFAST_JOURNAL_EXPERIMENT_PLAN.md)
and [J02 report](research_docs/VFAST_JOURNAL_DEVELOPMENT_REPORT.md). J02
recorded a no-go after four qualifying development observations against six
required. The confirmatory comparison remains open. The
[checkpoint tracker](research_docs/PUBLICATION_PLAN.md) retains earlier
conference and exploratory decisions with their original scope.

## Baseline and scope

- GitHub repository for this workspace: https://github.com/omerfarooq223/blockchain-paper
- `ASFL-IoT-Research/` is a local clone of the public baseline
  https://github.com/omerfarooq223/ASFL-IoT-Research. Its tracked files stay at
  `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`. Do not push that clone and do not
  publish a private copy of it.
- Local manuscript: `ASFL-IoT-Research/paper/icit2027_standalone.tex`. LaTeX is
  gitignored. Comments on that draft came from mentors and peers, not from an
  ICIT program committee.
- The strongest identical-trace example is from BRAE on a fixed UCI-HAR cohort.
  The study uses honest clients and synchronous rounds. It evaluates omission
  costs under controlled replay.

## What to read and run

The research branch stores the supplemental `experiments/` and `analysis/`
source at the repository root. To run it in a fresh working copy, clone the
public baseline separately, check out the pinned commit in detached mode,
and copy the supplemental files into the matching directories of that
checkout. Keep that checkout separate from the research branch. Commands
below run from the baseline checkout. Datasets and raw evidence must be
restored locally before running an experiment.

| Location | Purpose |
| --- | --- |
| `asfl_iot/`, `results/` | Accepted reference implementation and its tracked results. |
| `experiments/pilot/` | Research simulators, dataset preparation, and replay entry points. |
| `experiments/configs/` | Frozen seeds, settings, and input/source fingerprints. |
| `analysis/` | Numerical analyses and manuscript-result checks. |
| `experiments/verification/` | Replay, audit, and invariance checks. |

Use Python 3.12 and the training lock from the local evidence archive for exact
training replays. The archive supplies processed inputs and their hashes. To
rerun the training-stage pilot after restoring those inputs, choose a fresh
output directory:

```sh
python -B experiments/pilot/mentor_peer_convergence.py \
  --config experiments/configs/mentor_peer_convergence_v1.json \
  --out experiments/results/convergence_replay
python -B analysis/mentor_peer_convergence_summary.py \
  --run experiments/results/convergence_replay \
  --out analysis/convergence_replay_summary
```

## Restoring experiment evidence

The source history is complemented by a separate research evidence archive.
It contains downloaded inputs, derived datasets, raw trajectories, run logs,
checkpoints, and supporting reports. The mentor-and-peer bundle consists of
three ZIPs extracted into the same directory in order. The ZIP names are the
names already stored in the local archive:

1. `reviewer_artifact_proxy_v2.zip`
2. `reviewer_binary_trace_supplement.zip`
3. `icit_round2_supplement.zip`

Start with the extracted instructions in
`research_docs/evidence/icit_round2_v1/REPRODUCE.md`. They identify the hash
verifiers and the commands for reproducing the trace, telemetry, and
training-stage summaries. Check the source notices and review requirements
before sharing data or identity-bearing artifacts.
