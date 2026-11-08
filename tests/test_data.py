from pathlib import Path
import unittest

import numpy as np

from hemoplm.constants import PLM_DIMENSIONS
from hemoplm.data import FeatureDataset


ROOT = Path(__file__).resolve().parents[1]


class DataTests(unittest.TestCase):
    def test_primary_split_alignment_and_no_overlap(self):
        train = FeatureDataset.from_repository(ROOT / "data", "train")
        test = FeatureDataset.from_repository(ROOT / "data", "test")
        self.assertEqual(len(train.metadata), 1540)
        self.assertEqual(len(test.metadata), 386)
        self.assertTrue(set(train.metadata.sequence).isdisjoint(set(test.metadata.sequence)))
        self.assertEqual(int(train.classification_target.sum()), 712)
        self.assertEqual(int(test.classification_target.sum()), 179)
        for name, dimension in PLM_DIMENSIONS.items():
            self.assertEqual(train.features[name].shape, (1540, dimension))
            self.assertEqual(test.features[name].shape, (386, dimension))
            self.assertTrue(np.isfinite(train.features[name]).all())
