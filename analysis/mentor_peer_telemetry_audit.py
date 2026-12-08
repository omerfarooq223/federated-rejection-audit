"""Retrospective, grouped validation of pre-omission telemetry on UCI-HAR."""

import argparse
import hashlib
import json
from pathlib import Path
import platform

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
THRESHOLD = 0.02 + 1e-12
PANELS = {
    "brae": ("har_utility_external_v1", 128, ["actual_distance", "actual_cosine", "aggregation_weight"]),
    "fltrust": ("fltrust_transfer_external_v1", 64, ["cosine", "score", "aggregation_weight", "gradient_norm"]),
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_panel(rule, directory, expected_cases, continuous):
    rows = []
    hashes = {}
    for case in sorted(directory.glob("seed*_cohort*")):
        seed, cohort = map(int, case.name.removeprefix("seed").split("_cohort"))
        warm_file, outcome_file = (case / name for name in ("warmup_events.csv", "outcomes.csv"))
        for path in (warm_file, outcome_file):
            hashes[str(path.relative_to(ROOT))] = sha256(path)
        warm = pd.read_csv(warm_file)
        recent = warm[warm["round"] > warm["round"].max() - 10].sort_values("round")
        outcomes = pd.read_csv(outcome_file)
        outcomes = outcomes[(outcomes["policy"] == rule) & outcomes["horizon"].between(1, 10)]
        assert len(recent) == 60 and len(outcomes) == 420
        assert not recent.duplicated(["client_id", "round"]).any()
        assert not outcomes.duplicated(["client_id", "omitted", "horizon"]).any()
        for client, observations in outcomes.groupby("client_id"):
            history = recent[recent["client_id"] == client]
            assert len(history) == 10 and observations["participant"].nunique() == 1
            rejection = 1 - history["retained"].astype(int).to_numpy()
            means = observations.groupby("omitted")[["accuracy", "loss"]].mean()
            assert set(means.index) == {-1, *range(6)}
            peers = means.drop(index=[-1, client]).mean()
            row = {
                "seed": seed, "cohort": cohort, "participant": int(observations["participant"].iloc[0]),
                "cost": peers["accuracy"] - means.loc[client, "accuracy"],
                "loss_cost": means.loc[client, "loss"] - peers["loss"],
                "full_accuracy": means.loc[-1, "accuracy"],
                "full_minus_own": means.loc[-1, "accuracy"] - means.loc[client, "accuracy"],
                "rejected": rejection.mean(),
            }
            row.update({f"bit_{i}": bit for i, bit in enumerate(rejection)})
            for feature in continuous:
                values = history[feature].to_numpy()
                assert np.isfinite(values).all(), (rule, case.name, feature)
                row[f"{feature}_mean"] = values.mean()
                row[f"{feature}_std"] = values.std()
            rows.append(row)
    assert len(rows) == expected_cases * 6
    return pd.DataFrame(rows), hashes


def ridge(train, test, features, response):
    y = train[response].to_numpy()
    if not features:
        return np.full(len(test), y.mean())
    x = train[features].to_numpy()
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-12] = 1
    standardized = (x - center) / scale
    penalty = 10 * np.eye(len(features))
    slope = np.linalg.solve(standardized.T @ standardized + penalty, standardized.T @ (y - y.mean()))
    return y.mean() + (test[features].to_numpy() - center) / scale @ slope


def metrics(y, pred, probability):
    positive = y >= THRESHOLD
    ranking = np.argsort(-probability, kind="stable")
    sorted_labels = positive[ranking]
    ends = np.r_[np.flatnonzero(np.diff(probability[ranking]) != 0), len(y) - 1]
    cumulative = np.cumsum(sorted_labels)[ends]
    average_precision = (np.diff(np.r_[0, cumulative]) * cumulative / (ends + 1)).sum() / positive.sum()
    return {
        "mae_pp": 100 * float(np.abs(pred - y).mean()),
        "rmse_pp": 100 * float(np.square(pred - y).mean() ** 0.5),
        "average_precision": float(average_precision),
        "positive_fraction": float(positive.mean()),
    }


def evaluate(panel, feature_sets, heldout_cohort):
    seed_folds = {seed: i % 4 for i, seed in enumerate(sorted(panel["seed"].unique()))}
    folds = panel["seed"].map(seed_folds)
    results = {}
    for label, features in feature_sets.items():
        predicted = np.full(len(panel), np.nan)
        scores = np.full(len(panel), np.nan)
        for fold in range(4):
            for cohort in sorted(panel["cohort"].unique()) if heldout_cohort else [None]:
                test = folds == fold
                train = folds != fold
                if cohort is not None:
                    test &= panel["cohort"] == cohort
                    train &= panel["cohort"] != cohort
                    assert not set(panel.loc[test, "participant"]) & set(panel.loc[train, "participant"])
                assert not set(panel.loc[test, "seed"]) & set(panel.loc[train, "seed"])
                frame = panel.loc[train].assign(positive=lambda f: f["cost"] >= THRESHOLD)
                predicted[test] = ridge(frame, panel.loc[test], features, "cost")
                scores[test] = ridge(frame, panel.loc[test], features, "positive")
        assert np.isfinite(predicted).all() and np.isfinite(scores).all()
        results[label] = metrics(panel["cost"].to_numpy(), predicted, scores)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    report = {}
    input_hashes = {}
    for rule, (directory, count, continuous) in PANELS.items():
        panel, hashes = load_panel(rule, ROOT / "experiments/results" / directory, count, continuous)
        input_hashes.update(hashes)
        log_features = [f"bit_{i}" for i in range(10)]
        scores = [f"{name}_{stat}" for name in continuous for stat in ("mean", "std")]
        features = {"intercept": [], "frequency": ["rejected"], "binary": log_features,
                    "binary_plus_scores": log_features + scores}
        quality = panel["full_accuracy"] >= 0.8
        report[rule] = {
            "cases": count, "seeds": panel["seed"].nunique(),
            "seed_holdout": evaluate(panel, features, False),
            "seed_and_cohort_holdout": evaluate(panel, features, True),
            "full_minus_own_mean_pp": 100 * float(panel["full_minus_own"].mean()),
            "accuracy_qualifying_with_positive_loss_cost": int(
                ((panel["cost"] >= THRESHOLD) & (panel["loss_cost"] > 0)).sum()
            ),
            "qualifying_n": int((panel["cost"] >= THRESHOLD).sum()),
            "high_accuracy_n": int(quality.sum()),
            "high_accuracy_qualifying_n": int((quality & (panel["cost"] >= THRESHOLD)).sum()),
        }
        panel.to_csv(args.out / f"{rule}_client_rows.csv", index=False)
    (args.out / "provenance.json").write_text(json.dumps({
        "input_sha256": input_hashes, "analysis_sha256": sha256(Path(__file__)),
        "python": platform.python_version(), "platform": platform.platform(),
        "numpy": np.__version__, "pandas": pd.__version__,
    }, indent=2) + "\n")
    (args.out / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
