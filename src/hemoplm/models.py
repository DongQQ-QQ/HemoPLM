"""Neural heads used after the three frozen PLM representations."""

from collections.abc import Mapping

import torch
from torch import nn

from .constants import PLMS


def _head(input_dim: int, width: int, second_hidden: int, dropout: float) -> nn.Sequential:
    return nn.Sequential(
        nn.Linear(input_dim, width),
        nn.GELU(),
        nn.Dropout(dropout),
        nn.Linear(width, second_hidden),
        nn.GELU(),
        nn.Dropout(dropout),
        nn.Linear(second_hidden, 1),
    )


class _ClassificationBranch(nn.Module):
    """Wrapper retained to match the released classification checkpoint keys."""

    def __init__(self, input_dim: int, width: int, second_hidden: int, dropout: float):
        super().__init__()
        self.head = _head(input_dim, width, second_hidden, dropout)


class ClassificationHemoPLM(nn.Module):
    """Three independent MLP heads with equal-weight probability averaging."""

    def __init__(
        self, input_dim: int = 256, width: int = 77, second_hidden: int = 64,
        dropout: float = 0.3, seed: int | None = None
    ):
        super().__init__()
        branches = []
        for _ in PLMS:
            with torch.random.fork_rng(devices=[]):
                if seed is not None:
                    torch.random.default_generator.manual_seed(seed)
                branches.append(_ClassificationBranch(input_dim, width, second_hidden, dropout))
        self.branches = nn.ModuleList(branches)

    def forward(self, arrays: Mapping[str, torch.Tensor]) -> dict[str, torch.Tensor]:
        logits = torch.stack(
            [branch.head(arrays[name]).squeeze(-1) for name, branch in zip(PLMS, self.branches)],
            dim=1,
        )
        return {"branch_logits": logits, "prediction": logits.sigmoid().mean(dim=1)}


class RegressionHemoPLM(nn.Module):
    """Three independent MLP heads with equal-weight continuous output averaging."""

    def __init__(
        self, input_dim: int = 256, width: int = 77, second_hidden: int = 64,
        dropout: float = 0.3, seed: int | None = None
    ):
        super().__init__()
        branches = []
        for _ in PLMS:
            with torch.random.fork_rng(devices=[]):
                if seed is not None:
                    torch.random.default_generator.manual_seed(seed)
                branches.append(_head(input_dim, width, second_hidden, dropout))
        self.branches = nn.ModuleList(branches)

    def forward(self, arrays: Mapping[str, torch.Tensor]) -> dict[str, torch.Tensor]:
        values = torch.stack(
            [branch(arrays[name]).squeeze(-1) for name, branch in zip(PLMS, self.branches)],
            dim=1,
        )
        return {"branch_outputs": values, "prediction": values.mean(dim=1)}


def build_model(
    task: str, config: Mapping[str, float | int], seed: int | None = None
) -> nn.Module:
    kwargs = {
        "input_dim": int(config.get("pca_dim", 256)),
        "width": int(config.get("width", 77)),
        "second_hidden": int(config.get("second_hidden", 64)),
        "dropout": float(config.get("dropout", 0.3)),
        "seed": seed,
    }
    if task == "classification":
        return ClassificationHemoPLM(**kwargs)
    if task == "regression":
        return RegressionHemoPLM(**kwargs)
    raise ValueError(f"Unknown task: {task}")
