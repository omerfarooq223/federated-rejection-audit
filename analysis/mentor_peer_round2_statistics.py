"""Audit continuation bounds and score saved telemetry with paired resampling."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

from mentor_peer_telemetry_audit import PANELS, ROOT, THRESHOLD, metrics, ridge


def predictions(frame, rule, fields):
    fold_by_seed = {seed: i % 4 for i, seed in enumerate(sorted(frame.seed.unique()))}
    folds = frame.seed.map(fold_by_seed)
    base = [f"bit_{i}" for i in range(10)]
    features = {"intercept": [], "frequency": ["rejected"], "binary": base,
                "scores": base + [f"{key}_{stat}" for key in fields for stat in ("mean", "std")]}
    target = frame.assign(positive=frame.cost >= THRESHOLD)
    for split in ("seed", "seed_and_cohort"):
        out = target[["seed", "cohort", "participant", "cost", "positive"]].copy()
        out["rule"], out["split"] = rule, split
        seen = np.zeros(len(frame), dtype=int)
        for fold in range(4):
            for cohort in sorted(frame.cohort.unique()) if split == "seed_and_cohort" else [None]:
                train, test = folds != fold, folds == fold
                if cohort is not None:
                    train &= frame.cohort != cohort
                    test &= frame.cohort == cohort
                    assert not set(frame.loc[train, "participant"]) & set(frame.loc[test, "participant"])
                seen[test] += 1
                assert not set(frame.loc[train, "seed"]) & set(frame.loc[test, "seed"])
                for name, columns in features.items():
                    out.loc[test, name + "_pred"] = ridge(target.loc[train], target.loc[test], columns, "cost")
                    out.loc[test, name + "_label"] = ridge(target.loc[train], target.loc[test], columns, "positive")
        assert (seen == 1).all() and not out.isna().any().any()
        yield out


def score(out, rng):
    y = out.cost.to_numpy()
    results = {}
    for name in ("intercept", "frequency", "binary", "scores"):
        p = out[name + "_label"]
        hits = 0.0
        for _, case in out.groupby(["seed", "cohort"]):
            candidates = case[case[name + "_label"] == case[name + "_label"].max()]
            hits += candidates.positive.mean()
        results[name] = metrics(y, out[name + "_pred"], p)
        results[name].update(precision_at_one=hits / out.groupby(["seed", "cohort"]).ngroups,
                             recall_at_one=hits / out.positive.sum())
    clusters = list(out.groupby("seed").indices.values())
    draws = rng.integers(len(clusters), size=(10000, len(clusters)))
    ap_diff, mae_diff = [], []
    bit, score_bit, estimate, score_estimate = (
        out[x].to_numpy() for x in ("binary_pred", "binary_label", "scores_pred", "scores_label")
    )
    for draw in draws:
        ids = np.concatenate([clusters[i] for i in draw])
        mae_diff.append(100 * (np.abs(y[ids] - estimate[ids]).mean() - np.abs(y[ids] - bit[ids]).mean()))
        if (y[ids] >= THRESHOLD).any():
            ap_diff.append(metrics(y[ids], estimate[ids], score_estimate[ids])["average_precision"]
                           - metrics(y[ids], bit[ids], score_bit[ids])["average_precision"])
    return dict(models=results, ap_difference_ci=np.quantile(ap_diff, [.025, .975]).tolist(),
                mae_difference_ci_pp=np.quantile(mae_diff, [.025, .975]).tolist(),
                ap_defined=len(ap_diff), mae_defined=len(mae_diff))


def interaction(rule, rng):
    path = ROOT / "analysis" / ("har_utility_external_v2" if rule == "brae" else "fltrust_transfer_v1")
    x = pd.read_csv(path / "seed_families.csv", float_precision="round_trip").G.to_numpy()
    old = json.loads((path / "summary.json").read_text())
    previous = old["primary_G_time_average"]
    n = len(x)
    if rule == "brae":
        q = old["seed_conditioning_amendment"]["distinct_probability"]
    else:
        config = json.loads((ROOT / "experiments/configs/fltrust_transfer_external_v1.json").read_text())
        q = config["seed_sampling"]["distinct_probability"]
    L = np.log(80 / q)
    mean, sd = x.mean(), x.std(ddof=1)
    half = np.sqrt(2 * sd**2 * L/n) + 28 * L / (3 * (n-1))
    assert np.isclose(half, previous["primary_halfwidth"], atol=1e-12, rtol=0)
    bound = np.clip([mean - half, mean + half], -2, 2)
    assert np.allclose(bound, [previous["primary_empirical_bernstein_lower"],
                               previous["primary_empirical_bernstein_upper"]], rtol=0, atol=1e-12)
    boots = x[rng.integers(n, size=(10000,n))].mean(axis=1)
    return dict(mean_pp=100*mean, sd_pp=100*sd, conservative_pp=(100*bound).tolist(),
                bootstrap_pp=(100*np.quantile(boots,[.025,.975])).tolist(),
                t_pp=(100*(mean+np.array([-1,1])*t.ppf(.975,n-1)*sd/np.sqrt(n))).tolist(),
                observed_range_pp=(100*np.array([x.min(),x.max()])).tolist(),
                family_values_pp=(100*x).tolist())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    rng = np.random.default_rng(2026113002)
    report = {}
    for rule, (_, _, fields) in PANELS.items():
        data = pd.read_csv(args.inputs / f"{rule}_client_rows.csv", float_precision="round_trip")
        loss = data.loss_cost
        report[rule] = {
            "interaction": interaction(rule, rng),
            "loss_all": dict(mean=loss.mean(), median=loss.median(),
                             range=[loss.min(), loss.max()], signs=[int((loss > 1e-12).sum()),
                             int((abs(loss) <= 1e-12).sum()), int((loss < -1e-12).sum())]),
        }
        for table in predictions(data, rule, fields):
            name = table.split.iloc[0]
            table.to_csv(args.out / f"{rule}_{name}_predictions.csv.gz", index=False)
            report[rule][name] = score(table, rng)
    (args.out / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
