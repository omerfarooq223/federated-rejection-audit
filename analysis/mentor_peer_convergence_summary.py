"""Check and summarize the fixed four-fork BRAE pilot from saved rows."""

import argparse
from collections import defaultdict
import json
from pathlib import Path

import numpy as np
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    cfg = json.loads((args.run / "config.json").read_text())
    manifest = json.loads((args.run / "manifest.json").read_text())
    expected = {(s, c) for s in cfg["seeds"] for c in range(len(cfg["cohorts"]))}
    assert manifest["status"] == "complete" and manifest["cases"] == len(expected)
    all_rows, groups = [], defaultdict(list)
    for seed, cohort in sorted(expected):
        case = args.run / f"seed{seed}_cohort{cohort}"
        data = pd.read_csv(case / "outcomes.csv.gz", float_precision="round_trip")
        assert len(data) == 1680 and not data.duplicated(["fork", "omitted", "horizon", "client_id"]).any()
        assert data.test_examples.ge(1).all()
        for stage, window in data.groupby("fork"):
            trace_rows = window[window.omitted >= 0].sort_values(["client_id", "omitted", "horizon"])
            trace = bytes(trace_rows.rejected.astype(int))
            assert len(trace) == 360
            for client, rows in window.groupby("client_id"):
                assert rows.test_examples.nunique() == rows.validation_accuracy.nunique() == 1
                mean = rows.groupby("omitted")[["accuracy", "loss", "rejected"]].mean()
                assert set(mean.index) == {-1, *range(6)}
                peers = mean.drop(index=[client, -1]).mean()
                u = peers.accuracy - mean.loc[client, "accuracy"]
                r = mean.loc[client, "rejected"] - peers.rejected
                all_rows.append(dict(seed=seed, cohort=cohort, stage=stage, client=client,
                                     participant=rows.participant.iloc[0],
                                     val_accuracy=rows.validation_accuracy.iloc[0],
                                     ref_accuracy=mean.loc[-1, "accuracy"], cost=u,
                                     loss=mean.loc[client, "loss"] - peers.loss, rejection=r))
                groups[stage, cohort, client, trace].append(u)
    frame = pd.DataFrame(all_rows)
    threshold = cfg["accuracy_threshold"]
    frame["qualifies"] = frame.cost >= threshold
    frame["misses"] = frame.qualifies & (frame.rejection <= cfg["rejection_threshold"])
    frame["val_change"] = frame.groupby(["seed", "cohort", "client"]).val_accuracy.diff().abs()
    args.out.mkdir(exist_ok=False)
    frame.to_csv(args.out / "client_rows.csv", index=False)
    summary = {}
    for stage, panel in frame.groupby("stage"):
        repeated_stages = [v for key, v in groups.items() if key[0] == stage and len(v) > 1]
        stable = panel.groupby(["seed", "cohort"]).val_change.mean().dropna()
        summary[int(stage)] = dict(
            n=len(panel), mean_ref_accuracy=panel.ref_accuracy.mean(), mean_cost_pp=100*panel.cost.mean(),
            mean_loss=panel.loss.mean(), qualifying=int(panel.qualifies.sum()), missed=int(panel.misses.sum()),
            high_ref_n=int((panel.ref_accuracy >= .8).sum()),
            high_ref_missed=int((panel.misses & (panel.ref_accuracy >= .8)).sum()),
            stable_val_cases=int((stable <= .01).sum()), stable_val_eligible=len(stable),
            repeated_client_groups=len(repeated_stages),
            mixed_label_groups=sum(bool(min(v) < threshold <= max(v)) for v in repeated_stages),
        )
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
