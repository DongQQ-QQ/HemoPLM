"""Validated loading of metadata and pre-computed mean-pooled PLM features."""

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

import numpy as np
import pandas as pd

from .constants import PLMS, PLM_DIMENSIONS


def _validate_metadata(frame: pd.DataFrame, split: str) -> None:
    required = {
        "sample_id",
        "sequence",
        "label",
        "split",
        "row",
        "length",
        "hc50_um",
        "regression_target",
    }
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Metadata is missing columns: {sorted(missing)}")
    if frame.empty or not frame["sample_id"].is_unique:
        raise ValueError("Metadata must contain non-empty, unique sample IDs")
    if not frame["split"].eq(split).all():
        raise ValueError(f"Metadata split does not match requested split {split!r}")
    if frame["row"].tolist() != list(range(len(frame))):
        raise ValueError("Metadata rows must be consecutive and in feature order")
    sequences = frame["sequence"].astype(str).str.strip().str.upper()
    if (sequences.str.len() != frame["length"].astype(int)).any():
        raise ValueError("Recorded sequence lengths do not match sequences")
    if not frame["label"].astype(int).isin([0, 1]).all():
        raise ValueError("Classification labels must be 0 or 1")
    hc50 = frame["hc50_um"].to_numpy(np.float64)
    if not np.isfinite(hc50).all() or (hc50 <= 0).any():
        raise ValueError("HC50 values must be positive and finite")
    expected = -np.log(hc50)
    observed = frame["regression_target"].to_numpy(np.float64)
    if not np.allclose(observed, expected, rtol=0, atol=1e-12):
        raise ValueError("regression_target must equal -ln(hc50_um)")


def load_feature_arrays(directory: Path, prefix: str) -> dict[str, np.ndarray]:
    """Load and validate one array per PLM from ``directory``."""

    arrays: dict[str, np.ndarray] = {}
    count = None
    for name in PLMS:
        path = directory / f"{prefix}_{name}.npy"
        if not path.is_file():
            raise FileNotFoundError(path)
        array = np.load(path, allow_pickle=False)
        if array.ndim != 2 or array.shape[1] != PLM_DIMENSIONS[name]:
            raise ValueError(
                f"Invalid shape for {path}: {array.shape}; "
                f"expected [N, {PLM_DIMENSIONS[name]}]"
            )
        if not np.isfinite(array).all():
            raise ValueError(f"Non-finite values in {path}")
        count = len(array) if count is None else count
        if len(array) != count:
            raise ValueError("PLM feature arrays contain different sample counts")
        arrays[name] = array
    return arrays


@dataclass(frozen=True)
class FeatureDataset:
    """Aligned metadata and frozen PLM representations."""

    metadata: pd.DataFrame
    features: Mapping[str, np.ndarray]
    split: str

    @classmethod
    def from_repository(cls, data_dir: str | Path, split: str) -> "FeatureDataset":
        root = Path(data_dir)
        metadata = pd.read_csv(root / "metadata" / f"{split}.csv")
        _validate_metadata(metadata, split)
        features = load_feature_arrays(root / "features", split)
        if any(len(array) != len(metadata) for array in features.values()):
            raise ValueError("Metadata and feature counts differ")
        return cls(metadata=metadata, features=features, split=split)

    @property
    def classification_target(self) -> np.ndarray:
        return self.metadata["label"].to_numpy(np.int64)

    @property
    def regression_target(self) -> np.ndarray:
        return -np.log(self.metadata["hc50_um"].to_numpy(np.float64))


def load_query_bundle(
    feature_dir: str | Path, prefix: str, metadata_path: str | Path | None = None
) -> tuple[pd.DataFrame, dict[str, np.ndarray]]:
    directory = Path(feature_dir)
    path = Path(metadata_path) if metadata_path else directory / f"{prefix}_metadata.csv"
    metadata = pd.read_csv(path)
    required = {"sample_id", "sequence"}
    if not required.issubset(metadata.columns) or not metadata["sample_id"].is_unique:
        raise ValueError("Query metadata requires unique sample_id and sequence columns")
    arrays = load_feature_arrays(directory, prefix)
    if any(len(value) != len(metadata) for value in arrays.values()):
        raise ValueError("Query metadata and feature counts differ")
    return metadata, arrays

