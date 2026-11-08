# Reproducibility guide

## Reproducibility levels

The repository supports three levels with different hardware costs.

### Level 1: final-model replay (CPU, minutes)

Install the core package and replay all ten final checkpoints:

```bash
python -m pip install -e .
python scripts/replay_all_seeds.py
```

This reloads the released preprocessing arrays and neural weights, predicts all 386 test samples, recomputes task metrics, and compares each prediction with the archived per-sample CSV. CPU/GPU floating-point differences up to `2e-6` are accepted; classifications and reported rounded metrics must agree.

### Level 2: downstream retraining (GPU optional, hours)

Use the included mean-pooled features to repeat five-fold validation and full refit:

```bash
for seed in 40 41 42 43 44; do
  hemoplm train --data-dir data --config configs/classification.json \
    --seed "$seed" --output "runs/classification_seed${seed}" --device cuda
done

for seed in 40 41 42 43 44; do
  hemoplm train --data-dir data --config configs/regression.json \
    --seed "$seed" --output "runs/regression_seed${seed}" --device cuda
done
```

CPU training is supported but slower. The implementation fixes Python, NumPy, PyTorch, PCA, fold, initialization, and minibatch random streams. Exact floating-point identity across different CUDA, BLAS, PyTorch, or scikit-learn versions is not promised; metric agreement within normal numerical tolerance is expected.

### Level 3: PLM feature regeneration (GPU recommended, large downloads)

```bash
python -m pip install -e ".[features]"
hemoplm extract --fasta data/benchmarks/HemoPI2-2025_original.fasta \
  --output-dir regenerated --prefix hemopi2 --device cuda
```

This downloads ESM2-t33 (650M), ProtT5-XL, and ESM2-t12 (35M) through their official libraries. Storage, network, RAM, and GPU requirements are much larger than downstream training. The script processes one model at a time to limit accelerator memory.

## Environment

`environment.yml`, `requirements.txt`, and `pyproject.toml` document the supported software ranges. The released checkpoints contain plain tensors, numeric arrays, and dictionaries. They were verified under Python 3.11, PyTorch 2.9 CPU, NumPy 2.3, pandas 2.3, and scikit-learn 1.7; the declared ranges also cover the original Python 3.10-oriented environment.

Because `torch.load(..., weights_only=False)` is necessary for NumPy preprocessing arrays, load only the trusted checkpoints shipped in this repository and verify `MANIFEST.sha256` first.

## Integrity and tests

```bash
python scripts/verify_repository.py
python -m unittest discover -s tests -v
```

The manifest covers source, configuration, data, feature, checkpoint, prediction, table, figure, and documentation artifacts. Standard-library `unittest` tests validate data alignment, metric definitions, model output shape, checkpoint replay, and saved-prediction agreement.

## Expected seed42 replay

| Task | Metric | Expected |
|---|---|---:|
| Classification | ACC | 0.8341968912 |
| Classification | MCC | 0.6666607855 |
| Classification | AUROC | 0.8939357137 |
| Regression | R | 0.7546010884 |
| Regression | R² | 0.5677713862 |
| Regression | MSE | 0.9288156146 |

## Protocol boundaries

- The 324-candidate hyperparameter search used seed42. Only the five validation-ranked candidates were confirmed under all five seeds.
- Direct CV was used, not nested CV. Validation values are model-selection scores and can be optimistically biased.
- The public test set had historical exposure. It was not used by the released training code for epoch selection, but test claims must remain benchmark claims.
- The five seed runs share one test set, so their SD describes training stochasticity, not uncertainty over independent biological cohorts.
