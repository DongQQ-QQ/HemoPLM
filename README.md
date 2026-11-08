# HemoPLM

HemoPLM is a reproducibility-first framework for hemolytic peptide classification and HC50 regression. It combines frozen mean-pooled representations from three pre-trained protein language models (PLMs): ESM2-t33, ProtT5-XL, and ESM2-t12. Each branch is standardized, reduced by PCA, RMS-scaled, and passed through an independent multilayer perceptron (MLP). The final predictions are obtained by averaging the three branch predictions.

This repository provides the fixed HemoPI2-2025 split, six pre-computed train/test feature matrices, source code, registered configurations, final models for five random seeds, per-sample predictions, aggregate result tables, and tests. Every released final checkpoint can be replayed on CPU without downloading or running the multi-billion-parameter PLMs.

![Branch and fusion performance](results/figures/Figure_1_branch_and_fusion_performance.png)

## 1.Introduction

HemoPLM aims to provide a reproducible computational framework for identifying hemolytic peptides and predicting their hemolytic activity.

By integrating complementary representations from three pre-trained protein language models, HemoPLM captures different aspects of peptide sequence information through independent prediction branches and probability-level fusion.

The framework supports two prediction tasks:

**Binary classification:** Predicts whether a peptide belongs to the hemolytic or low-hemolytic activity class based on an HC50 threshold of 100 µM.

**HC50 regression:** Predicts the continuous hemolytic activity using the transformed target −ln(HC50/µM).

The model was evaluated using five random seeds and a fixed independent test set to assess predictive performance and reproducibility.

## 2.Requirements

Python 3.11 is the verified environment. The package metadata supports Python 3.10–3.12.

The following package versions correspond to the verified CPU replay environment:

```text
numpy==2.3.3
pandas==2.3.3
scikit-learn==1.7.2
scipy==1.16.2
threadpoolctl==3.6.0
torch==2.9.0
```

Install the verified dependencies:

```bash
python -m pip install -r requirements-verified-cpu.txt
python -m pip install -e . --no-deps
```

For PLM feature extraction from FASTA sequences, install the optional dependencies:

```bash
python -m pip install -e ".[features]"
```

GPU acceleration is recommended for regenerating PLM features and conducting large-scale training experiments.

## 3.Usage

All commands should be executed from the repository root directory.

### 3.1 Classification

Evaluate the released classification checkpoint on the independent test set:

```bash
hemoplm evaluate \
  --task classification \
  --data-dir data \
  --checkpoint checkpoints/hemoplm_classification_seed42.pt
```

### 3.2 HC50 regression

Evaluate the released regression checkpoint on the independent test set:

```bash
hemoplm evaluate \
  --task regression \
  --data-dir data \
  --checkpoint checkpoints/hemoplm_regression_seed42.pt
```

### 3.3 Replay all random seeds

Replay all ten released checkpoints and compare the predictions with the archived results:

```bash
python scripts/replay_all_seeds.py
```

Verify the integrity of the repository:

```bash
python scripts/verify_repository.py
```

### 3.4 Model training

Train the classification model:

```bash
hemoplm train \
  --data-dir data \
  --config configs/classification.json \
  --seed 42 \
  --output runs/classification_seed42 \
  --device auto
```

Train the HC50 regression model:

```bash
hemoplm train \
  --data-dir data \
  --config configs/regression.json \
  --seed 42 \
  --output runs/regression_seed42 \
  --device auto
```

To reproduce the five-seed experiments, use random seeds 40, 41, 42, 43, and 44.

### 3.5 Prediction of new peptide sequences

Install the optional feature extraction dependencies:

```bash
python -m pip install -e ".[features]"
```

Extract PLM features from a FASTA file:

```bash
hemoplm extract \
  --fasta query.fasta \
  --output-dir query_features \
  --prefix query \
  --device cuda
```

Perform classification prediction:

```bash
hemoplm predict \
  --task classification \
  --feature-dir query_features \
  --prefix query \
  --checkpoint checkpoints/hemoplm_classification_seed42.pt \
  --output query_classification.csv
```

