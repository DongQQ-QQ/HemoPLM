"""Metric definitions used in the paper-facing result tables."""

import numpy as np
from scipy.stats import pearsonr
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    roc_auc_score,
)

from .constants import CLASSIFICATION_THRESHOLD


def classification_metrics(
    labels: np.ndarray, probabilities: np.ndarray, threshold: float = CLASSIFICATION_THRESHOLD
) -> dict[str, float | int]:
    y = np.asarray(labels, dtype=np.int64)
    p = np.asarray(probabilities, dtype=np.float64)
    if y.ndim != 1 or p.ndim != 1 or y.shape != p.shape:
        raise ValueError("Labels and probabilities must be aligned 1D arrays")
    if set(np.unique(y)) != {0, 1}:
        raise ValueError("Evaluation labels must contain both classes")
    if not np.isfinite(p).all() or ((p < 0) | (p > 1)).any():
        raise ValueError("Probabilities must be finite and within [0, 1]")
    prediction = (p >= threshold).astype(np.int64)
    tn, fp, fn, tp = confusion_matrix(y, prediction, labels=[0, 1]).ravel()
    return {
        "n": len(y),
        "ACC": float(accuracy_score(y, prediction)),
        "MCC": float(matthews_corrcoef(y, prediction)),
        "AUROC": float(roc_auc_score(y, p)),
        "Sn": float(tp / (tp + fn)),
        "Sp": float(tn / (tn + fp)),
        "Precision": float(precision_score(y, prediction, zero_division=0)),
        "F1": float(f1_score(y, prediction, zero_division=0)),
        "AP": float(average_precision_score(y, p)),
        "TP": int(tp),
        "TN": int(tn),
        "FP": int(fp),
        "FN": int(fn),
    }


def regression_metrics(target: np.ndarray, prediction: np.ndarray) -> dict[str, float]:
    y = np.asarray(target, dtype=np.float64)
    p = np.asarray(prediction, dtype=np.float64)
    if y.ndim != 1 or p.ndim != 1 or y.shape != p.shape:
        raise ValueError("Targets and predictions must be aligned 1D arrays")
    if not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError("Regression inputs must be finite")
    mse = float(mean_squared_error(y, p))
    return {
        "n": len(y),
        "R": float(pearsonr(y, p).statistic),
        "R2": float(r2_score(y, p)),
        "MAE": float(mean_absolute_error(y, p)),
        "MSE": mse,
        "RMSE": float(np.sqrt(mse)),
    }

