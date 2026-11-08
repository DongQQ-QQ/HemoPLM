"""Leakage-safe branch-wise standardization, PCA, and RMS scaling."""

from collections.abc import Mapping, Sequence

import numpy as np
import torch
from sklearn.decomposition import PCA

from .constants import PLMS


def fit_preprocessor(
    features: Mapping[str, np.ndarray],
    rows: Sequence[int],
    seed: int,
    pca_dim: int = 256,
    target: np.ndarray | None = None,
    sample_ids: Sequence[str] | None = None,
) -> dict:
    indices = np.asarray(rows, dtype=np.int64)
    result: dict = {
        "fit_rows": indices.tolist(),
        "fit_ids": [sample_ids[i] for i in indices] if sample_ids is not None else [],
        "groups": {},
        "pca_seed": int(seed),
    }
    for name in PLMS:
        x = np.asarray(features[name][indices])
        mean = x.mean(axis=0, dtype=np.float64).astype(np.float32)
        sd = x.std(axis=0, dtype=np.float64)
        scale = np.where(sd < 1e-6, 1.0, sd).astype(np.float32)
        standardized = (x - mean) / scale
        pca = PCA(n_components=pca_dim, svd_solver="randomized", random_state=seed)
        projected = pca.fit_transform(standardized)
        rms = max(float(np.sqrt(np.square(projected, dtype=np.float64).mean())), 1e-6)
        result["groups"][name] = {
            "mean": mean,
            "scale": scale,
            "pca_mean": pca.mean_,
            "components": pca.components_,
            "rms": rms,
            "explained_variance": float(pca.explained_variance_ratio_.sum()),
        }
    if target is not None:
        values = np.asarray(target, dtype=np.float64)[indices]
        result["target_mean"] = float(values.mean())
        result["target_sd"] = max(float(values.std()), 1e-6)
    return result


def transform_features(
    features: Mapping[str, np.ndarray], preprocessor: Mapping, device: torch.device
) -> dict[str, torch.Tensor]:
    result: dict[str, torch.Tensor] = {}
    for name in PLMS:
        group = preprocessor["groups"][name]
        array = (features[name] - group["mean"]) / group["scale"]
        array = (array - group["pca_mean"]) @ group["components"].T
        array = (array / group["rms"]).astype(np.float32)
        result[name] = torch.as_tensor(array, device=device)
    return result

