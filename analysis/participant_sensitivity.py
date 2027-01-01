"""Rescore saved joint-holdout predictions after excluding each participant in turn.

Run from the repository root with python3 analysis/participant_sensitivity.py.
The optional input is the original supplement ZIP or its extracted statistics
directory. Outputs JSON, including each exclusion. No models are refitted.
"""

import argparse
import csv
import gzip
import io
import json
import math
from itertools import groupby
from pathlib import Path
from zipfile import ZipFile

EVIDENCE = Path("research_docs/evidence/icit_round2_v1")
DEFAULT = Path(__file__).resolve().parents[1] / EVIDENCE / "icit_round2_supplement.zip"


def read_predictions(source, rule, n_seeds):
    filename = f"{rule}_seed_and_cohort_predictions.csv.gz"
    if source.is_dir():
        data = (source / filename).read_bytes()
    else:
        with ZipFile(source) as archive:
            data = archive.read((EVIDENCE / "statistics" / filename).as_posix())
    rows = []
    keys = set()
    for row in csv.DictReader(io.StringIO(gzip.decompress(data).decode("utf-8"))):
        key = int(row["seed"]), int(row["participant"])
        positive = float(row["cost"]) >= 0.02 + 1e-12
        scores = float(row["binary_label"]), float(row["scores_label"])
        if (key in keys or row["rule"] != rule or row["split"] != "seed_and_cohort"
                or row["positive"] != str(positive) or not all(map(math.isfinite, scores))):
            raise ValueError(f"Invalid prediction row in {filename} for {key}")
        keys.add(key)
        rows.append((key[1], positive, *scores))
    if (len(keys) != 24 * n_seeds or len({s for s, _ in keys}) != n_seeds
            or len({p for _, p in keys}) != 24):
        raise ValueError(f"Incomplete participant-by-seed panel in {filename}")
    return rows


def average_precision(rows, column):
    """Count tied scores together at each distinct prediction threshold."""
    def score(row):
        return row[column]

    hits = seen = 0
    weighted_precision = 0.0
    for _, group in groupby(sorted(rows, key=score, reverse=True), key=score):
        labels = [row[1] for row in group]
        added = sum(labels)
        hits += added
        seen += len(labels)
        weighted_precision += added * hits / seen
    if hits == 0:
        raise ValueError("Average precision is undefined without positives")
    return weighted_precision / hits


def summarize(rows):
    binary = average_precision(rows, 2)
    continuous = average_precision(rows, 3)
    return dict(n=len(rows), qualifying=sum(r[1] for r in rows), bits_ap=binary,
                bits_plus_scores_ap=continuous, gain=continuous - binary)


def analyze(rows):
    full = summarize(rows)
    exclusions = {}
    for participant in sorted({r[0] for r in rows}):
        result = summarize([r for r in rows if r[0] != participant])
        result["excluded_qualifying"] = full["qualifying"] - result["qualifying"]
        exclusions[participant] = result
    gains = [item["gain"] for item in exclusions.values()]
    return dict(full=full, min_gain=min(gains), max_gain=max(gains),
                positive_gains=sum(g > 0 for g in gains), exclusions=exclusions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, default=DEFAULT)
    source = parser.parse_args().source
    print(json.dumps({rule: analyze(read_predictions(source, rule, seeds))
                      for rule, seeds in [("brae", 32), ("fltrust", 16)]}, indent=2))
