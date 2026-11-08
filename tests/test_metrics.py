import numpy as np
import unittest

from hemoplm.metrics import classification_metrics, regression_metrics


class MetricTests(unittest.TestCase):
    def test_classification_metric_definitions(self):
        values = classification_metrics(
            np.array([0, 0, 1, 1]), np.array([0.1, 0.8, 0.9, 0.2])
        )
        self.assertEqual(values["ACC"], 0.5)
        self.assertEqual(values["TP"], 1)
        self.assertEqual(values["TN"], 1)
        self.assertEqual(values["FP"], 1)
        self.assertEqual(values["FN"], 1)
        self.assertEqual(values["Sn"], 0.5)
        self.assertEqual(values["Sp"], 0.5)

    def test_regression_metric_definitions(self):
        values = regression_metrics(
            np.array([1.0, 2.0, 3.0]), np.array([1.0, 2.0, 4.0])
        )
        self.assertAlmostEqual(values["MSE"], 1 / 3)
        self.assertAlmostEqual(values["RMSE"], np.sqrt(1 / 3))
        self.assertAlmostEqual(values["MAE"], 1 / 3)
