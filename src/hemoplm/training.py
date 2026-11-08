"""Five-fold validation and full-training refit used by HemoPLM."""

import json
from copy import deepcopy
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.model_selection import StratifiedKFold

from .constants import CLASSIFICATION_THRESHOLD, PLMS
from .data import FeatureDataset
from .metrics import classification_metrics, regression_metrics
from .models import build_model
from .preprocessing import fit_preprocessor, transform_features
from .utils import seed_everything, write_json


def _predict_model(
    model: torch.nn.Module,
    arrays: dict[str, torch.Tensor],
    rows: np.ndarray,
    task: str,
    preprocessor: dict,
    batch_size: int = 128,
) -> np.ndarray:
    model.eval()
    chunks = []
    with torch.inference_mode():
        for start in range(0, len(rows), batch_size):
            index = rows[start : start + batch_size]
            value = model({name: arrays[name][index] for name in PLMS})["prediction"]
            chunks.append(value.detach().cpu().numpy())
    result = np.concatenate(chunks).astype(np.float64)
    if task == "regression":
        result = result * preprocessor["target_sd"] + preprocessor["target_mean"]
    return result


def _metric_values(task: str, target: np.ndarray, prediction: np.ndarray) -> dict:
    return (
        classification_metrics(target, prediction)
        if task == "classification"
        else regression_metrics(target, prediction)
    )


def _save_predictions(
    path: Path,
    dataset: FeatureDataset,
    rows: np.ndarray,
    task: str,
    prediction: np.ndarray,
) -> None:
    frame = dataset.metadata.iloc[rows][["row", "sample_id", "sequence"]].copy()
    if task == "classification":
        frame["label"] = dataset.classification_target[rows]
        frame["probability"] = prediction
        frame["prediction"] = (prediction >= CLASSIFICATION_THRESHOLD).astype(int)
    else:
        frame["hc50_um"] = dataset.metadata["hc50_um"].to_numpy()[rows]
        frame["y_true"] = dataset.regression_target[rows]
        frame["y_pred"] = prediction
        frame["hc50_pred_um"] = np.exp(-prediction)
    frame.to_csv(path, index=False, float_format="%.17g")


def _fit_one(
    dataset: FeatureDataset,
    rows: np.ndarray,
    valid: np.ndarray | None,
    task: str,
    config: dict,
    seed: int,
    device: torch.device,
    directory: Path,
    fixed_epochs: int | None = None,
) -> tuple[torch.nn.Module, dict, np.ndarray | None, dict | None]:
    directory.mkdir(parents=True, exist_ok=False)
    target = (
        dataset.classification_target
        if task == "classification"
        else dataset.regression_target
    )
    preprocessor = fit_preprocessor(
        dataset.features,
        rows,
        seed=seed,
        pca_dim=int(config["pca_dim"]),
        target=target if task == "regression" else None,
        sample_ids=dataset.metadata["sample_id"].tolist(),
    )
    arrays = transform_features(dataset.features, preprocessor, device)
    seed_everything(seed)
    model = build_model(task, config, seed=seed).to(device)
    seed_everything(seed)
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=float(config["lr"]),
        weight_decay=float(config["weight_decay"])
    )
    if task == "classification":
        target_tensor = torch.as_tensor(target.astype(np.float32), device=device)
    else:
        standardized = (target - preprocessor["target_mean"]) / preprocessor["target_sd"]
        target_tensor = torch.as_tensor(standardized.astype(np.float32), device=device)

    rng = np.random.RandomState(seed)
    best_score = (-np.inf, -np.inf) if task == "classification" else np.inf
    best_epoch = 0
    stale = 0
    best_state = None
    history = []
    maximum = fixed_epochs if valid is None else int(config["max_epochs"])
    if maximum is None:
        raise ValueError("fixed_epochs is required for a full-training refit")

    for epoch in range(1, maximum + 1):
        model.train()
        order = rng.permutation(rows)
        total = 0.0
        for start in range(0, len(order), int(config["batch_size"])):
            index = order[start : start + int(config["batch_size"])]
            optimizer.zero_grad(set_to_none=True)
            output = model({name: arrays[name][index] for name in PLMS})
            branches = output.get("branch_logits", output.get("branch_outputs"))
            expanded = target_tensor[index, None].expand_as(branches)
            loss = (
                torch.nn.functional.binary_cross_entropy_with_logits(branches, expanded)
                if task == "classification"
                else torch.nn.functional.mse_loss(branches, expanded)
            )
            if not torch.isfinite(loss):
                raise ValueError("Non-finite training loss")
            loss.backward()
            norm = torch.nn.utils.clip_grad_norm_(model.parameters(), float(config["clip_grad"]))
            if not torch.isfinite(norm):
                raise ValueError("Non-finite gradient norm")
            optimizer.step()
            total += float(loss.detach()) * len(index)
        record: dict[str, float | int] = {"epoch": epoch, "loss": total / len(rows)}

        if valid is not None:
            prediction = _predict_model(model, arrays, valid, task, preprocessor)
            values = _metric_values(task, target[valid], prediction)
            record.update(values)
            if task == "classification":
                score = (float(values["MCC"]), float(values["AUROC"]))
                improved = score > best_score
            else:
                score = float(values["MSE"])
                improved = score < best_score - 1e-12
            if improved:
                best_score = score
                best_epoch = epoch
                stale = 0
                best_state = deepcopy(model.state_dict())
            else:
                stale += 1
        history.append(record)
        if (
            valid is not None
            and epoch >= int(config["min_epochs"])
            and stale >= int(config["patience"])
        ):
            break

    if valid is not None:
        if best_state is None:
            raise RuntimeError("No validation checkpoint was selected")
        model.load_state_dict(best_state)
    else:
        best_epoch = maximum
    pd.DataFrame(history).to_csv(directory / "history.csv", index=False)
    checkpoint = {
        "seed": seed,
        "config": config,
        "preprocessor": preprocessor,
    }
    if task == "classification":
        checkpoint.update(
            epochs=best_epoch,
            model={key: value.detach().cpu() for key, value in model.state_dict().items()},
        )
    else:
        checkpoint.update(
            epoch=best_epoch,
            state_dict={key: value.detach().cpu() for key, value in model.state_dict().items()},
        )
    torch.save(checkpoint, directory / "model.pt")

    prediction = None
    values = None
    if valid is not None:
        prediction = _predict_model(model, arrays, valid, task, preprocessor)
        values = _metric_values(task, target[valid], prediction)
        _save_predictions(directory / "validation_predictions.csv", dataset, valid, task, prediction)
    return model, preprocessor, prediction, values


def run_training(
    data_dir: str | Path,
    output_dir: str | Path,
    config_path: str | Path,
    seed: int,
    device: str = "cpu",
) -> None:
    output = Path(output_dir)
    if output.exists():
        raise FileExistsError(f"Output already exists: {output}")
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    task = config["task"]
    if seed not in config["seeds"]:
        raise ValueError(f"Seed {seed} is outside the registered protocol")
    train = FeatureDataset.from_repository(data_dir, "train")
    test = FeatureDataset.from_repository(data_dir, "test")
    if set(train.metadata["sequence"]) & set(test.metadata["sequence"]):
        raise ValueError("Training and test sets contain overlapping sequences")
    resolved_device = torch.device(device)
    torch.set_num_threads(int(config.get("threads", 4)))
    output.mkdir(parents=True)
    write_json(output / "protocol.json", {**config, "active_seed": seed})

    stratification = train.classification_target
    splitter = StratifiedKFold(
        int(config["folds"]), shuffle=True, random_state=seed
    )
    fold_rows = []
    epochs = []
    for fold, (rows, valid) in enumerate(
        splitter.split(np.zeros(len(stratification)), stratification), start=1
    ):
        _, _, _, values = _fit_one(
            train, rows, valid, task, config, seed, resolved_device,
            output / f"fold_{fold:02d}"
        )
        checkpoint = torch.load(
            output / f"fold_{fold:02d}" / "model.pt", map_location="cpu",
            weights_only=False
        )
        epoch = int(checkpoint["epochs"] if task == "classification" else checkpoint["epoch"])
        epochs.append(epoch)
        fold_rows.append({"fold": fold, "epoch": epoch, **values})
    pd.DataFrame(fold_rows).to_csv(output / "cv_folds.csv", index=False)

    refit_epochs = int(np.median(epochs))
    all_rows = np.arange(len(train.metadata))
    model, preprocessor, _, _ = _fit_one(
        train, all_rows, None, task, config, seed, resolved_device,
        output / "full_train", fixed_epochs=refit_epochs
    )
    test_rows = np.arange(len(test.metadata))
    arrays = transform_features(test.features, preprocessor, resolved_device)
    prediction = _predict_model(model, arrays, test_rows, task, preprocessor)
    target = test.classification_target if task == "classification" else test.regression_target
    values = _metric_values(task, target, prediction)
    _save_predictions(output / "full_train" / "test_predictions.csv", test, test_rows, task, prediction)
    write_json(output / "full_train" / "test_metrics.json", values)

