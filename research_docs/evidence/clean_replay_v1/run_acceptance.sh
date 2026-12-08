#!/bin/zsh
# Run from the ASFL-IoT-Research clone after installation succeeds.
set -u
status_dir=../research_docs/evidence/clean_replay_v1
clean_python=../.venv-research-clean-py312/bin/python
$clean_python experiments/verification/environment_integrity.py "$status_dir/integrity" > "$status_dir/integrity.log" 2>&1
printf '%s\n' "$?" > "$status_dir/integrity.exit"
/usr/bin/time -l $clean_python experiments/verification/replay_reference.py --source-root ../research_docs/evidence/p00_p04_reaudit_v2/recovered_source --config experiments/configs/baseline_cpu.json --reference ../research_docs/evidence/baseline/brae_seed42 --out "$status_dir/canonical" > "$status_dir/canonical.log" 2> "$status_dir/canonical_resources.log"
printf '%s\n' "$?" > "$status_dir/canonical.exit"
/usr/bin/time -l $clean_python experiments/verification/clean_natural_replay.py > "$status_dir/natural.log" 2> "$status_dir/natural_resources.log"
printf '%s\n' "$?" > "$status_dir/natural.exit"
$clean_python -m pytest tests experiments/verification/test_confirmation_stats.py experiments/verification/test_gradient_comparators.py -q --junitxml="$status_dir/pytest.xml" > "$status_dir/pytest.log" 2>&1
printf '%s\n' "$?" > "$status_dir/pytest.exit"
