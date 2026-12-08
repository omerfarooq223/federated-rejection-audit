"""All-honest UCI-HAR matched omission at four prospectively fixed forks."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import platform
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import torch
from experiments.pilot.causal import parameter_digest
from experiments.pilot.har_utility import HARSimulation


def initialize_worker():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)


def run_case(task):
    cfg, seed, cohort, dest = task
    dest.mkdir()
    sim = HARSimulation(cfg["common"], seed, cfg["cohorts"][cohort])
    state = sim.initial.clone()
    records, fork_hashes = [], {}
    for r in range(1, max(cfg["forks"]) + 1):
        prepared = sim.prepare(state)
        if r in cfg["forks"]:
            assert prepared["candidates"] == list(range(6))
            before = parameter_digest(state.params)
            fork_hashes[r] = before
            validation = sim.metrics(state, "validation")
            for omit in range(-1, 6):
                keep = [i for i in range(6) if i != omit]
                branch, intervention = sim.apply(state, prepared, keep)
                assert [i for i, v in enumerate(intervention) if v["retained"]] == keep
                for horizon in range(1, 11):
                    branch, events = sim.apply(branch, sim.prepare(branch))
                    for metric, event in zip(sim.metrics(branch), events, strict=True):
                        i = metric["client_id"]
                        assert i == event["client_id"]
                        records.append(dict(fork=r, omitted=omit, horizon=horizon,
                                            rejected=event["actual_rejected"],
                                            validation_accuracy=validation[i]["accuracy"], **metric))
            assert parameter_digest(state.params) == before
        state, _ = sim.apply(state, prepared)
    assert len(records) == 4 * 7 * 10 * 6
    with gzip.open(dest / "outcomes.csv.gz", "wt") as stream:
        pd.DataFrame(records).to_csv(stream, index=False)
    (dest / "provenance.json").write_text(json.dumps({
        "seed": seed, "cohort": cohort, "fork_parameter_hashes": fork_hashes,
        "minibatch_plan_hashes": sim.minibatch_plan_hashes,
        "data": sim.provenance(),
    }) + "\n")
    return seed, cohort


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    cfg = json.loads(args.config.read_text())
    assert cfg["forks"] == [21, 41, 61, 121]
    (args.out / "config.json").write_bytes(args.config.read_bytes())
    sources = [
        Path(__file__), ROOT / "experiments/pilot/har_utility.py",
        ROOT / "experiments/pilot/causal.py", ROOT / "experiments/pilot/architecture_sensitivity.py",
        ROOT / "asfl_iot/brae.py", ROOT / "asfl_iot/models.py", ROOT / "asfl_iot/federated.py",
    ]
    tasks = [(cfg, seed, cohort, args.out / f"seed{seed}_cohort{cohort}")
             for seed in cfg["seeds"] for cohort in range(len(cfg["cohorts"]))]
    manifest = {
        "status": "running", "command": [sys.executable, *sys.argv],
        "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in sources},
        "config_sha256": hashlib.sha256(args.config.read_bytes()).hexdigest(),
        "platform": platform.platform(), "python": platform.python_version(),
        "torch": torch.__version__, "numpy": np.__version__, "pandas": pd.__version__,
        "workers": 4, "threads_per_worker": 1,
    }
    manifest_path = args.out / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2))
    start = time.perf_counter()
    try:
        with ProcessPoolExecutor(max_workers=4, initializer=initialize_worker) as pool:
            for seed, cohort in pool.map(run_case, tasks):
                print(f"Completed seed={seed} cohort={cohort}", flush=True)
        manifest.update(status="complete", cases=len(tasks), exit_code=0)
    except BaseException:
        manifest.update(status="failed", exit_code=1)
        raise
    finally:
        manifest["wall_seconds"] = time.perf_counter() - start
        manifest_path.write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
