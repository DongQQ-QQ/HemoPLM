# HemoPLM

HemoPLM is a reproducibility-first framework for hemolytic peptide classification and HC50 regression. It combines frozen mean-pooled representations from ESM2-t33, ProtT5-XL, and ESM2-t12. Each branch is standardized, reduced by PCA, RMS-scaled, and passed through an independent MLP; the three branch predictions are averaged.

This repository contains the fixed HemoPI2-2025 split, all three pre-computed feature matrices, source code, registered configurations, final models for five random seeds, per-sample predictions, aggregate result tables, and tests. A reviewer can replay every released final checkpoint on CPU without downloading multi-billion-parameter PLMs.

![Branch and fusion performance](results/figures/Figure_1_branch_and_fusion_performance.png)

## Main results

All values below are the mean ± sample SD across seeds 40–44. Each seed uses direct stratified five-fold validation on the 1,540-sequence training set, selects epochs only on the validation fold, refits from scratch on all training data, and evaluates the fixed 386-sequence test set once.

| Task | Split | Main metrics |
|---|---|---|
| Classification | Five-fold validation | ACC 0.8148 ± 0.0023; MCC 0.6284 ± 0.0041; AUROC 0.8721 ± 0.0037 |
| Classification | Fixed test | ACC 0.8306 ± 0.0051; MCC 0.6591 ± 0.0103; AUROC 0.8891 ± 0.0043 |
| HC50 regression | Five-fold validation | R 0.7387 ± 0.0027; R² 0.5437 ± 0.0043; MSE 1.0469 ± 0.0085 |
| HC50 regression | Fixed test | R 0.7528 ± 0.0044; R² 0.5654 ± 0.0073; MSE 0.9339 ± 0.0157 |

Classification uses a fixed probability threshold of 0.5. Regression predicts `−ln(HC50/µM)`. See [results/README.md](results/README.md) for the complete metrics, ablations, fusion comparisons, low-similarity analysis, significance tests, cross-dataset experiments, and figures.

## Quick CPU replay

Python 3.10 or 3.11 is recommended. `requirements-verified-cpu.txt` records the exact environment used for the final repository audit; `requirements.txt` gives supported ranges.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e .

hemoplm evaluate \
  --task classification \
  --data-dir data \
  --checkpoint checkpoints/hemoplm_classification_seed42.pt

hemoplm evaluate \
  --task regression \
  --data-dir data \
  --checkpoint checkpoints/hemoplm_regression_seed42.pt

python scripts/replay_all_seeds.py
python scripts/verify_repository.py
```

Expected seed42 test values are ACC 0.8342, MCC 0.6667, and AUROC 0.8939 for classification; R 0.7546, R² 0.5678, and MSE 0.9288 for regression. Small probability differences (approximately `1e-6`) can occur between CPU and the original GPU run without changing any reported label.

## Reproduce training

The included `.npy` matrices are frozen, valid-residue mean-pooled PLM features. They make five-fold training reproducible without repeatedly downloading and running the foundation models.

```bash
hemoplm train \
  --data-dir data \
  --config configs/classification.json \
  --seed 42 \
  --output runs/classification_seed42 \
  --device auto

hemoplm train \
  --data-dir data \
  --config configs/regression.json \
  --seed 42 \
  --output runs/regression_seed42 \
  --device auto
```

Use seeds 40, 41, 42, 43, and 44 to reproduce the reported five-seed analysis. Output directories must not already exist, preventing silent overwrite of an experimental run. Detailed protocol and hardware expectations are in [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md).

## Predict new sequences

Feature generation downloads ESM2-t33, ESM2-t12, and ProtT5-XL and is substantially more resource-intensive than checkpoint replay.

```bash
python -m pip install -e ".[features]"

hemoplm extract \
  --fasta query.fasta \
  --output-dir query_features \
  --prefix query \
  --device cuda

hemoplm predict \
  --task classification \
  --feature-dir query_features \
  --prefix query \
  --checkpoint checkpoints/hemoplm_classification_seed42.pt \
  --output query_classification.csv
```

For regression, change the task and checkpoint to `regression` and `hemoplm_regression_seed42.pt`. The extractor uppercases sequences, maps unsupported residues to `X`, removes terminal stop symbols, retains the first 100 residues, removes model special tokens, and mean-pools only valid residue embeddings.

## Repository map

```text
HemoPLM/
├── src/hemoplm/          reusable model, preprocessing, metrics, training, and CLI
├── configs/              frozen classification and regression protocols
├── data/
│   ├── metadata/         aligned sequence, class, and HC50 metadata
│   ├── features/         three mean-pooled PLM matrices for train/test
│   ├── benchmarks/       original FASTA files used in benchmark experiments
│   ├── SOURCES.md        complete human-readable provenance and rights audit
│   └── dataset_sources.tsv machine-readable dataset source table
├── checkpoints/          final classification/regression models, seeds 40–44
├── results/
│   ├── predictions/      per-sample final-test predictions
│   ├── tables/           machine-readable five-seed and statistical summaries
│   └── figures/          paper-facing figures
├── docs/                 method, data, model card, and reviewer-oriented audit map
├── tests/                metric, data, and checkpoint replay tests
├── THIRD_PARTY_NOTICES.md upstream material and license mapping
├── third_party_licenses/ retained upstream license texts
├── LICENSE               narrow HemoPLM evaluation license
└── MANIFEST.sha256       integrity hashes for all released artifacts
```

## Experimental safeguards

- Training and test sequences in HemoPI2-2025 do not overlap after normalization.
- Standardization, PCA, RMS scaling, and regression-target scaling are fitted only on the current training partition.
- Validation MCC selects classification epochs; validation MSE selects regression epochs. The test set never selects epochs.
- Five-fold SDs use `ddof=1`. Five-seed SDs are calculated from five seed-level values, not from 25 folds treated as independent.
- The published test set has been viewed historically; results should be described as performance on an existing public benchmark, not as prospective external biological validation.
- A positive classification label denotes `HC50 ≤ 100 µM`; a negative label denotes `HC50 > 100 µM`, not guaranteed absence of hemolysis.

## Data, citation, and usage rights

The project name is **HemoPLM**. The primary split is derived from HemoPI2: *Prediction of hemolytic peptides and their hemolytic concentration*, Communications Biology (2025), DOI [10.1038/s42003-025-07615-w](https://doi.org/10.1038/s42003-025-07615-w). Every released benchmark, its scientific source, exact distribution snapshot, processing, caveats, redistribution basis, and SHA-256 checksum are recorded in [data/SOURCES.md](data/SOURCES.md) and [data/dataset_sources.tsv](data/dataset_sources.tsv).

Original HemoPLM materials are available only for confidential journal peer review and non-commercial academic verification or reproduction under the narrow terms in [LICENSE](LICENSE). Public redistribution, derivative release, and commercial use are not authorized. This restriction does not override rights independently granted for third-party materials; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the retained upstream texts in `third_party_licenses/`.

No DOI is invented or required merely to publish this GitHub repository. The manuscript DOI and bibliographic citation should be added after the publisher assigns them; a versioned Zenodo archive may later provide a separate software DOI.

## Documentation

- [Chinese README / 中文说明](README_zh.md)
- [Methods](docs/METHODS.md)
- [Datasets and leakage audit](docs/DATASETS.md)
- [Dataset source and redistribution audit](data/SOURCES.md)
- [Reproducibility guide](docs/REPRODUCIBILITY.md)
- [Model card and limitations](docs/MODEL_CARD.md)
- [Reviewer checklist](docs/REVIEWER_CHECKLIST.md)
- [Release checklist](docs/RELEASE_CHECKLIST.md)
- [Third-party notices](THIRD_PARTY_NOTICES.md)
