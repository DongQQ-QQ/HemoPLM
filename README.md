# HemoPLM

HemoPLM is a reproducibility-first framework for hemolytic peptide classification and HC50 regression. It combines frozen mean-pooled representations from three pre-trained protein language models (PLMs): ESM2-t33, ProtT5-XL, and ESM2-t12. Each branch is standardized, reduced by PCA, RMS-scaled, and passed through an independent multilayer perceptron (MLP). The final predictions are obtained by averaging the three branch predictions.

This repository provides the fixed HemoPI2-2025 split, six pre-computed train/test feature matrices, source code, registered configurations, final models for five random seeds, per-sample predictions, aggregate result tables, and tests. Every released final checkpoint can be replayed on CPU without downloading or running the multi-billion-parameter PLMs.

![Branch and fusion performance](results/figures/Figure_1_branch_and_fusion_performance.png)

## 1. Introduction

HemoPLM aims to provide a reproducible computational framework for identifying hemolytic peptides and predicting their hemolytic activity. By integrating complementary representations from three pre-trained protein language models, HemoPLM captures different aspects of peptide sequence information through independent prediction branches and probability-level fusion.

### 1.1 Main Results

All values are reported as mean ± sample standard deviation (SD) across five random seeds (40–44). Each seed uses direct stratified five-fold validation on the 1,540-sequence training set, selects epochs only on the validation fold, refits from scratch on all training data, and evaluates the fixed 386-sequence test set once.

| Task | Split | Main metrics |
|---|---|---|
| Classification | Five-fold validation | ACC 0.8148 ± 0.0023; MCC 0.6284 ± 0.0041; AUROC 0.8721 ± 0.0037 |
| Classification | Fixed test | ACC 0.8306 ± 0.0051; MCC 0.6591 ± 0.0103; AUROC 0.8891 ± 0.0043 |
| HC50 regression | Five-fold validation | R 0.7387 ± 0.0027; R² 0.5437 ± 0.0043; MSE 1.0469 ± 0.0085 |
| HC50 regression | Fixed test | R 0.7528 ± 0.0044; R² 0.5654 ± 0.0073; MSE 0.9339 ± 0.0157 |

Classification uses a fixed probability threshold of 0.5. Regression predicts `−ln(HC50/µM)`.

See [results/README.md](results/README.md) for complete metrics, ablation studies, fusion comparisons, low-similarity analysis, significance tests, cross-dataset experiments, and figures.

### 1.2 Experimental Safeguards

- Training and test sequences in HemoPI2-2025 do not overlap after normalization.
- Standardization, PCA, RMS scaling, and regression-target scaling are fitted only on the current training partition.
- Validation MCC selects classification epochs; validation MSE selects regression epochs. The test set never selects epochs.
- Five-fold SDs use `ddof=1`. Five-seed SDs are calculated from five seed-level values, not from 25 folds treated as independent.
- The published test set has been viewed historically; results should be described as performance on an existing public benchmark, not as prospective external biological validation.
- A positive classification label denotes `HC50 ≤ 100 µM`; a negative label denotes `HC50 > 100 µM`, not guaranteed absence of hemolysis.

### 1.3 Repository Structure

```text
HemoPLM/
├── .github/                  GitHub workflows
├── checkpoints/              Final classification/regression models
├── configs/                  Frozen model configurations
├── data/
│   ├── metadata/             Sequence and target metadata
│   ├── features/             Pre-computed PLM feature matrices
│   ├── benchmarks/           Benchmark FASTA files
│   ├── SOURCES.md            Dataset provenance and rights audit
│   └── dataset_sources.tsv   Dataset source records
├── docs/                     Methods and reproducibility documentation
├── results/
│   ├── predictions/          Per-sample predictions
│   ├── tables/               Aggregate metrics and statistical results
│   └── figures/              Research figures
├── scripts/                  Replay and verification scripts
├── src/hemoplm/              Core source code and CLI
├── tests/                    Automated tests
├── third_party_licenses/     Upstream license texts
├── THIRD_PARTY_NOTICES.md    Third-party notices
├── LICENSE                   HemoPLM usage license
└── MANIFEST.sha256           Artifact integrity checksums
```

### 1.4 Data, Citation, and Usage Rights

The primary dataset split is derived from HemoPI2: *Prediction of hemolytic peptides and their hemolytic concentration*, published in Communications Biology (2025).

DOI: [10.1038/s42003-025-07615-w](https://doi.org/10.1038/s42003-025-07615-w).

Every released benchmark, its scientific source, exact distribution snapshot, processing, caveats, redistribution basis, and SHA-256 checksum are recorded in [data/SOURCES.md](data/SOURCES.md) and [data/dataset_sources.tsv](data/dataset_sources.tsv).

Original HemoPLM materials are available only for confidential journal peer review and non-commercial academic verification or reproduction under the terms specified in [LICENSE](LICENSE). Public redistribution, derivative release, and commercial use are not authorized. This restriction does not override rights independently granted for third-party materials. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the retained upstream texts in `third_party_licenses/`.

No DOI is invented or required merely to publish this GitHub repository. The manuscript DOI and bibliographic citation should be added after the publisher assigns them; a versioned Zenodo archive may later provide a separate software DOI.

## 2. Requirements

Python 3.10 or 3.11 is recommended.

`requirements-verified-cpu.txt` records the exact environment used for the final repository audit. `requirements.txt` provides supported dependency ranges. The project also provides `environment.yml` for Conda-based environment management.

To create a Python virtual environment and install the project:

```bash
python -m venv .venv
```

Activate the environment:

```bash
# Linux/macOS
source .venv/bin/activate

# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

Install the project and its dependencies:

```bash
python -m pip install -e .
```

For new-sequence feature extraction, install the additional PLM dependencies:

```bash
python -m pip install -e ".[features]"
```

Feature extraction downloads ESM2-t33, ESM2-t12, and ProtT5-XL and requires substantially more computational resources than checkpoint replay.

## 3. Usage

### 3.1 Quick CPU Replay

HemoPLM provides pre-trained checkpoints for classification and HC50 regression. The released checkpoints can be evaluated on CPU without downloading the original PLMs.

Run classification evaluation:

```bash
hemoplm evaluate --task classification --data-dir data --checkpoint checkpoints/hemoplm_classification_seed42.pt
```

Run regression evaluation:

```bash
hemoplm evaluate --task regression --data-dir data --checkpoint checkpoints/hemoplm_regression_seed42.pt
```

Replay all released random seeds and verify the repository:

```bash
python scripts/replay_all_seeds.py
python scripts/verify_repository.py
```

Expected seed42 test values are:

- Classification: ACC 0.8342, MCC 0.6667, AUROC 0.8939.
- Regression: R 0.7546, R² 0.5678, MSE 0.9288.

Small probability differences (approximately `1e-6`) can occur between CPU and the original GPU run without changing any reported label.

### 3.2 Reproduce Training

The included `.npy` matrices are frozen, valid-residue mean-pooled PLM features. They allow five-fold training to be reproduced without repeatedly downloading and running the foundation models.

Run classification training:

```bash
hemoplm train --data-dir data --config configs/classification.json --seed 42 --output runs/classification_seed42 --device auto
```

Run regression training:

```bash
hemoplm train --data-dir data --config configs/regression.json --seed 42 --output runs/regression_seed42 --device auto
```

Use random seeds 40, 41, 42, 43, and 44 to reproduce the reported five-seed analysis.

Output directories must not already exist, preventing silent overwriting of experimental runs.

Detailed training protocols and hardware expectations are provided in [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md).

### 3.3 Predict New Sequences

Feature generation requires downloading ESM2-t33, ESM2-t12, and ProtT5-XL. It is substantially more resource-intensive than checkpoint replay.

First, install the additional feature extraction dependencies:

```bash
python -m pip install -e ".[features]"
```

Prepare a FASTA file named `query.fasta` and extract PLM features:

```bash
hemoplm extract --fasta query.fasta --output-dir query_features --prefix query --device cuda
```

Run classification prediction:

```bash
hemoplm predict --task classification --feature-dir query_features --prefix query --checkpoint checkpoints/hemoplm_classification_seed42.pt --output query_classification.csv
```

For HC50 regression, change the task and checkpoint to `regression` and `hemoplm_regression_seed42.pt`, respectively.

The feature extractor uppercases sequences, maps unsupported residues to `X`, removes terminal stop symbols, retains the first 100 residues, removes model special tokens, and mean-pools only valid residue embeddings.

### 3.4 Additional Documentation

- [Chinese README / 中文说明](README_zh.md)
- [Methods](docs/METHODS.md)
- [Datasets and leakage audit](docs/DATASETS.md)
- [Dataset source and redistribution audit](data/SOURCES.md)
- [Reproducibility guide](docs/REPRODUCIBILITY.md)
- [Model card and limitations](docs/MODEL_CARD.md)
- [Reviewer checklist](docs/REVIEWER_CHECKLIST.md)
- [Release checklist](docs/RELEASE_CHECKLIST.md)
- [Third-party notices](THIRD_PARTY_NOTICES.md)