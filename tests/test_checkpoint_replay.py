from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from hemoplm.checkpoints import predict_arrays
from hemoplm.data import FeatureDataset
from hemoplm.metrics import classification_metrics, regression_metrics


ROOT = Path(__file__).resolve().parents[1]


class CheckpointReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = FeatureDataset.from_repository(ROOT / "data", "test")

    def test_classification_seed42_replay(self):
        prediction = predict_arrays(
            self.dataset.features,
            ROOT / "checkpoints" / "hemoplm_classification_seed42.pt",
            "classification",
            "cpu",
        )
        archived = pd.read_csv(
            ROOT / "results" / "predictions" / "classification_seed42.csv"
        ).probability.to_numpy()
        self.assertLess(np.max(np.abs(prediction - archived)), 2e-6)
        values = classification_metrics(self.dataset.classification_target, prediction)
        self.assertAlmostEqual(values["ACC"], 0.8341968911917098)
        self.assertAlmostEqual(values["MCC"], 0.6666607854856638)
        self.assertAlmostEqual(values["AUROC"], 0.8939357137073922)

    def test_regression_seed42_replay(self):
        prediction = predict_arrays(
            self.dataset.features,
            ROOT / "checkpoints" / "hemoplm_regression_seed42.pt",
            "regression",
            "cpu",
        )
        archived = pd.read_csv(
            ROOT / "results" / "predictions" / "regression_seed42.csv"
        ).y_pred.to_numpy()
        self.assertLess(np.max(np.abs(prediction - archived)), 2e-6)
        values = regression_metrics(self.dataset.regression_target, prediction)
        self.assertAlmostEqual(values["R"], 0.7546010884034521, delta=2e-6)
        self.assertAlmostEqual(values["R2"], 0.56777138620404, delta=2e-6)
        self.assertAlmostEqual(values["MSE"], 0.9288156145703317, delta=2e-6)
