# Binary-trace reviewer supplement

Extract the existing `reviewer_artifact_proxy_v2.zip` and this ZIP into the same new directory. The two archives have disjoint paths. This supplement uses existing archived inputs from that base package. `current_manuscript/` has the current one-file source. The older manuscript in the base archive records the previous revision.

From the extraction root, run `python verify_artifact.py` to verify the base archive and `python verify_binary_trace.py` to verify the supplement and reconstruct the fresh run's checksum-matched source snapshot. Follow the base archive's environment instructions. From `ASFL-IoT-Research/`, run the commands below into new directories.

```
python -B analysis/binary_trace_ambiguity.py --holdout --out analysis/binary_trace_reviewer
```

Compare `analysis/binary_trace_reviewer/summary.json` to `analysis/binary_trace_checked_v1/summary.json`. `experiments/verification/audit_binary_trace.py --out analysis/binary_trace_reviewer_audit` checks provenance and independently computes the counts, then replays the two archived witnesses and first fresh case. It reads the bundled authoritative result in `analysis/binary_trace_checked_v1/`.
