import torch
import unittest

from hemoplm.constants import PLMS
from hemoplm.models import ClassificationHemoPLM, RegressionHemoPLM


class ModelTests(unittest.TestCase):
    def test_model_output_shapes_and_ranges(self):
        arrays = {name: torch.randn(4, 256) for name in PLMS}
        classification = ClassificationHemoPLM(seed=42)(arrays)
        regression = RegressionHemoPLM(seed=42)(arrays)
        self.assertEqual(classification["branch_logits"].shape, (4, 3))
        self.assertEqual(classification["prediction"].shape, (4,))
        self.assertTrue(
            bool(torch.all((classification["prediction"] >= 0) & (classification["prediction"] <= 1)))
        )
        self.assertEqual(regression["branch_outputs"].shape, (4, 3))
        self.assertEqual(regression["prediction"].shape, (4,))
