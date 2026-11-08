"""Replay all released final checkpoints and audit saved predictions/summary values."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from hemoplm.checkpoints import predict_arrays  # noqa: E402
from hemoplm.data import FeatureDataset  # noqa: E402
from hemoplm.metrics import classification_metrics, regression_metrics  # noqa: E402


dataset = FeatureDataset.from_repository(ROOT / "data", "test")
records = {"classification": [], "regression": []}

for task in records:
    for seed in range(40, 45):
        checkpoint = ROOT / "checkpoints" / f"hemoplm_{task}_seed{seed}.pt"
        prediction = predict_arrays(dataset.features, checkpoint, task, "cpu")
        archived = pd.read_csv(
            ROOT / "results" / "predictions" / f"{task}_seed{seed}.csv"
        )
        column = "probability" if task == "classification" else "y_pred"
        delta = float(np.max(np.abs(prediction - archived[column].to_numpy())))
        if delta > 2e-6:
            raise AssertionError(f"{task} seed {seed} replay delta {delta} exceeds tolerance")
        metrics = (
            classification_metrics(dataset.classification_target, prediction)
            if task == "classification"
            else regression_metrics(dataset.regression_target, prediction)
        )
        records[task].append({"seed": seed, "max_prediction_delta": delta, **metrics})

classification = pd.DataFrame(records["classification"])
regression = pd.DataFrame(records["regression"])
print("Classification final-test replay")
print(classification[["seed", "ACC", "MCC", "AUROC", "max_prediction_delta"]].to_string(index=False))
print("\nRegression final-test replay")
print(regression[["seed", "R", "R2", "MSE", "max_prediction_delta"]].to_string(index=False))

expected_classification = pd.read_csv(
    ROOT / "results" / "tables" / "hyperparameter_candidates_five_seed.csv"
).query("dataset == 'Test' and model == 'trial_167'").iloc[0]
expected_regression = pd.read_csv(
    ROOT / "results" / "tables" / "regression_candidates_five_seed.csv"
).query("trial == 'trial_071'").iloc[0]

for metric in ("ACC", "MCC", "AUROC"):
    observed = [classification[metric].mean(), classification[metric].std(ddof=1)]
    expected = [expected_classification[f"{metric}_mean"], expected_classification[f"{metric}_sd"]]
    np.testing.assert_allclose(observed, expected, rtol=0, atol=2e-6)
for metric in ("R", "R2", "MSE"):
    observed = [regression[metric].mean(), regression[metric].std(ddof=1)]
    expected = [expected_regression[f"Test_{metric}_mean"], expected_regression[f"Test_{metric}_sd"]]
    np.testing.assert_allclose(observed, expected, rtol=0, atol=2e-6)

print("\nAll 10 checkpoints, saved predictions, and five-seed summaries passed.")

