"""Safe, explicit replay of the released paper checkpoints."""

from pathlib import Path
from typing import Mapping

import numpy as np
import torch

from .constants import PLMS
from .models import build_model
from .preprocessing import transform_features


def load_checkpoint(
    checkpoint_path: str | Path, task: str, device: str | torch.device = "cpu"
) -> tuple[torch.nn.Module, dict, dict, torch.device]:
    """Load a trusted local HemoPLM checkpoint and reconstruct its neural head."""

    resolved_device = torch.device(device)
    # These repository checkpoints contain NumPy arrays as well as tensors, so
    # weights_only=False is required. Never use this on an untrusted file.
    checkpoint = torch.load(
        Path(checkpoint_path), map_location="cpu", weights_only=False
    )
    config = dict(checkpoint["config"])
    model = build_model(task, config)
    state = checkpoint["model"] if task == "classification" else checkpoint["state_dict"]
    model.load_state_dict(state, strict=True)
    model.to(resolved_device).eval()
    return model, checkpoint["preprocessor"], checkpoint, resolved_device


def predict_arrays(
    features: Mapping[str, np.ndarray],
    checkpoint_path: str | Path,
    task: str,
    device: str | torch.device = "cpu",
    batch_size: int = 128,
) -> np.ndarray:
    model, preprocessor, _, resolved_device = load_checkpoint(checkpoint_path, task, device)
    arrays = transform_features(features, preprocessor, resolved_device)
    n = len(next(iter(features.values())))
    chunks: list[np.ndarray] = []
    with torch.inference_mode():
        for start in range(0, n, batch_size):
            rows = slice(start, min(start + batch_size, n))
            output = model({name: arrays[name][rows] for name in PLMS})["prediction"]
            chunks.append(output.detach().cpu().numpy())
    prediction = np.concatenate(chunks).astype(np.float64)
    if task == "regression":
        prediction = (
            prediction * float(preprocessor["target_sd"])
            + float(preprocessor["target_mean"])
        )
    return prediction

