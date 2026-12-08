# Mentor and peer supplement for the ICIT 2027 manuscript

These notes record a second round of comments from mentors and peers. They are
not an official ICIT program-committee review. This local supplement adds that
analysis and CPU pilot. Extract
these three files into the same empty directory in order:

1. \`reviewer_artifact_proxy_v2.zip\`
2. \`reviewer_binary_trace_supplement.zip\`
3. \`icit_round2_supplement.zip\`

Run \`python verify_artifact.py\` and \`python verify_binary_trace.py\` from the
extraction root as described in the earlier artifact notes. The new
\`icit_round2_sha256.txt\` lists the added file hashes (verify with
\`shasum -a 256 -c icit_round2_sha256.txt\`). Use the supplied Python 3.12
analysis requirements or training lock. Run the commands below from the
extraction root with that environment. Output directories must be new.

    python -B ASFL-IoT-Research/analysis/mentor_peer_telemetry_audit.py \
        --out reproduced_telemetry
    python -B ASFL-IoT-Research/analysis/mentor_peer_trace_audit.py \
        --out reproduced_traces
    python -B ASFL-IoT-Research/analysis/mentor_peer_round2_statistics.py \
        --inputs reproduced_telemetry --out reproduced_statistics
    python -B ASFL-IoT-Research/analysis/mentor_peer_convergence_summary.py \
        --run ASFL-IoT-Research/experiments/results/icit_reviewer_convergence_v1 \
        --out reproduced_convergence_summary

To retrain the four-fork pilot on CPU:

    python -B ASFL-IoT-Research/experiments/pilot/mentor_peer_convergence.py \
        --config ASFL-IoT-Research/experiments/configs/mentor_peer_convergence_v1.json \
        --out reproduced_convergence_training

For the original trace witness from the six-arm protocol, run from
\`ASFL-IoT-Research/\`:

    python -B analysis/binary_trace_ambiguity.py --holdout --out analysis/reviewer_trace_rebuilt
    python -B experiments/verification/audit_binary_trace.py --out analysis/reviewer_exact_replay

\`research_docs/evidence/icit_round2_v1/\` holds the original command logs,
prediction outputs, frozen-source hashes, summaries and the successful first-case
replay. The distribution plot shows seed-family mean interactions (circles and
squares) and descriptive paired t intervals (horizontal bars). The manuscript
reports the original conservative intervals as well.

This local author-review package contains identity-bearing metadata and
dataset notices. Check CMT instructions and the dataset notices before sharing.
