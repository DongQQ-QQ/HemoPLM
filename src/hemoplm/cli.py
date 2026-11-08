"""Command-line entry points for replay, prediction, training, and extraction."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from .checkpoints import predict_arrays
from .constants import CLASSIFICATION_THRESHOLD, PLMS
from .data import FeatureDataset, load_query_bundle
from .features import extract_fasta_features
from .metrics import classification_metrics, regression_metrics
from .training import run_training
from .utils import write_json


def _device(value: str) -> str:
    if value == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    return value


def _prediction_frame(
    metadata: pd.DataFrame, prediction: np.ndarray, task: str
) -> pd.DataFrame:
    output = metadata.copy()
    if task == "classification":
        output["probability"] = prediction
        output["prediction"] = (prediction >= CLASSIFICATION_THRESHOLD).astype(int)
    else:
        output["regression_prediction"] = prediction
        output["hc50_pred_um"] = np.exp(-prediction)
    return output


def command_evaluate(args: argparse.Namespace) -> None:
    dataset = FeatureDataset.from_repository(args.data_dir, args.split)
    prediction = predict_arrays(
        dataset.features, args.checkpoint, args.task, _device(args.device)
    )
    if args.task == "classification":
        metrics = classification_metrics(dataset.classification_target, prediction)
    else:
        metrics = regression_metrics(dataset.regression_target, prediction)
    print(json.dumps(metrics, indent=2, ensure_ascii=False, allow_nan=False))
    if args.output:
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        _prediction_frame(dataset.metadata, prediction, args.task).to_csv(
            destination, index=False, float_format="%.17g"
        )
        write_json(destination.with_suffix(".metrics.json"), metrics)


def command_predict(args: argparse.Namespace) -> None:
    metadata, features = load_query_bundle(args.feature_dir, args.prefix, args.metadata)
    prediction = predict_arrays(
        features, args.checkpoint, args.task, _device(args.device)
    )
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    _prediction_frame(metadata, prediction, args.task).to_csv(
        destination, index=False, float_format="%.17g"
    )


def command_extract(args: argparse.Namespace) -> None:
    extract_fasta_features(
        args.fasta,
        args.output_dir,
        args.prefix,
        models=args.models,
        device=_device(args.device),
    )


def command_train(args: argparse.Namespace) -> None:
    run_training(
        args.data_dir,
        args.output,
        args.config,
        args.seed,
        _device(args.device),
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hemoplm")
    subparsers = parser.add_subparsers(dest="command", required=True)

    evaluate = subparsers.add_parser("evaluate", help="Replay a checkpoint on a labeled split")
    evaluate.add_argument("--task", choices=["classification", "regression"], required=True)
    evaluate.add_argument("--data-dir", default="data")
    evaluate.add_argument("--split", choices=["train", "test"], default="test")
    evaluate.add_argument("--checkpoint", required=True)
    evaluate.add_argument("--device", default="auto")
    evaluate.add_argument("--output")
    evaluate.set_defaults(function=command_evaluate)

    predict = subparsers.add_parser("predict", help="Predict from pre-computed PLM features")
    predict.add_argument("--task", choices=["classification", "regression"], required=True)
    predict.add_argument("--feature-dir", required=True)
    predict.add_argument("--prefix", required=True)
    predict.add_argument("--metadata")
    predict.add_argument("--checkpoint", required=True)
    predict.add_argument("--output", required=True)
    predict.add_argument("--device", default="auto")
    predict.set_defaults(function=command_predict)

    extract = subparsers.add_parser("extract", help="Extract mean-pooled PLM features from FASTA")
    extract.add_argument("--fasta", required=True)
    extract.add_argument("--output-dir", required=True)
    extract.add_argument("--prefix", default="query")
    extract.add_argument("--models", nargs="+", choices=PLMS, default=list(PLMS))
    extract.add_argument("--device", default="auto")
    extract.set_defaults(function=command_extract)

    train = subparsers.add_parser("train", help="Run five-fold validation and full refit")
    train.add_argument("--data-dir", default="data")
    train.add_argument("--config", required=True)
    train.add_argument("--seed", type=int, default=42)
    train.add_argument("--output", required=True)
    train.add_argument("--device", default="auto")
    train.set_defaults(function=command_train)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    args.function(args)


if __name__ == "__main__":
    main()

