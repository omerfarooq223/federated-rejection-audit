"""Read-only reanalysis of complete traces and exact-one natural BRAE rejections."""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PANELS = {
    "uci_brae": ("proxy_confirmation_brae_v1", "family_*", 64),
    "uci_fltrust": ("proxy_confirmation_fltrust_v1", "family_*", 64),
    "fsdd": ("proxy_external_fsdd_v1", "seed*", 16),
    "wisdm": ("proxy_external_wisdm_v1", "seed*", 16),
}
THRESHOLD = 0.02 + 1e-12


def read_table(case, name, compressed, hashes):
    path = case / (f"{name}.csv.gz" if compressed else f"{name}.csv")
    hashes[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    opener = gzip.open if compressed else open
    with opener(path, "rt", newline="") as stream:
        return list(csv.DictReader(stream))


def extract(case, panel, hashes):
    uci = panel.startswith("uci")
    fltrust = panel == "uci_fltrust"
    rule = "fltrust" if fltrust else "brae"
    events = read_table(case, "events", uci, hashes)
    outcomes = read_table(case, "outcomes", uci, hashes)
    if uci:
        events = [row for row in events if row["policy"] == rule]
        outcomes = [row for row in outcomes if row["policy"] == rule]

    def key(row):
        return (int(row["client_id"]),
                int(row["omitted"] if uci else row["arm"].removeprefix("omit")),
                int(row["horizon"]))

    decision = {key(row): (float(row["score"]) == 0 if fltrust else
                           row["actual_rejected"] == "True")
                for row in events if int(row["horizon"]) > 0}
    accuracy = {key(row): float(row["accuracy" if uci else "client_accuracy"]) for row in outcomes}
    assert len(decision) == len(accuracy) == 360
    if uci:
        identities = tuple(next(int(row["participant"]) for row in outcomes if int(row["client_id"]) == i)
                           for i in range(6))
    else:
        path = case / "provenance.json"
        hashes[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
        identities = tuple(json.loads(path.read_text())["client_speakers" if panel == "fsdd" else "client_subjects"])
    counts = tuple(next(int(row["test_examples"]) for row in outcomes if int(row["client_id"]) == i)
                   for i in range(6))
    trace = bytes(decision[i, j, h] for i in range(6) for j in range(6) for h in range(1, 11))
    costs, contrasts = [], []
    for i in range(6):
        branch = [math.fsum(accuracy[i, j, h] for h in range(1, 11)) / 10 for j in range(6)]
        costs.append(math.fsum(branch[j] for j in range(6) if j != i) / 5 - branch[i])
        rejections = [sum(decision[i, j, h] for h in range(1, 11)) for j in range(6)]
        contrasts.append((6 * rejections[i] - sum(rejections)) / 50)
    natural = []
    if not fltrust:
        fork = [r for r in events if int(r["horizon"]) == 0]
        assert len(fork) == 36 and all(r["entered_brae"] == r["honest"] == "True" for r in fork)
        exclusion_sets = {tuple(sorted(key(r)[0] for r in fork if key(r)[1] == j and
                                      r["actual_rejected"] == "True")) for j in range(6)}
        assert len(exclusion_sets) == 1
        natural = list(exclusion_sets.pop())
        for r in fork:
            i, j, _ = key(r)
            assert (r["retained"] == "True") == (i != j)
            assert math.isclose(float(r["aggregation_weight"]), 0.2 if i != j else 0)
    return identities, counts, trace, costs, contrasts, natural


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    reports = {}
    hashes = {}
    detail = []
    for panel, (directory, glob, count) in PANELS.items():
        groups = defaultdict(list)
        traces = Counter()
        natural_counts = Counter()
        natural_costs = []
        for case in sorted((ROOT / "experiments/results" / directory).glob(glob)):
            identities, counts, trace, costs, contrasts, natural = extract(case, panel, hashes)
            traces[identities, trace] += 1
            for i, cost in enumerate(costs):
                groups[identities, i, counts[i], trace].append(cost)
            if panel != "uci_fltrust":
                natural_counts[len(natural)] += 1
                if len(natural) == 1:
                    natural_costs.append(costs[natural[0]])
            detail.append({"panel": panel, "case": case.name, "clients": identities,
                           "trace_sha256": hashlib.sha256(trace).hexdigest(), "natural_rejected": natural,
                           "accuracy_costs": costs, "rejection_contrasts": contrasts})
        assert sum(traces.values()) == count
        mixed = [costs for costs in groups.values() if min(costs) < THRESHOLD <= max(costs)]
        reports[panel] = {
            "cases": count, "cohort_trace_groups": len(traces),
            "cases_in_repeated_traces": sum(n for n in traces.values() if n > 1),
            "mixed_label_client_groups": len(mixed),
            "mixed_group_ranges_pp": sorted(100 * (max(v) - min(v)) for v in mixed),
            "natural_rejected_count_histogram": dict(natural_counts),
            "natural_exactly_one_mean_pp": (100 * math.fsum(natural_costs) / len(natural_costs)
                                            if natural_costs else None),
            "natural_exactly_one_qualifying": sum(cost >= THRESHOLD for cost in natural_costs),
        }
    (args.out / "case_rows.json").write_text(json.dumps(detail, indent=2) + "\n")
    (args.out / "input_hashes.json").write_text(json.dumps(hashes, indent=2) + "\n")
    (args.out / "summary.json").write_text(json.dumps(reports, indent=2) + "\n")
    print(json.dumps(reports, indent=2))


if __name__ == "__main__":
    main()
