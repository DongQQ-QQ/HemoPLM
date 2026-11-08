# HemoPLM

HemoPLM is a reproducibility-first framework for hemolytic peptide classification and HC50 regression. It combines frozen mean-pooled representations from three pre-trained protein language models (PLMs): ESM2-t33, ProtT5-XL, and ESM2-t12. Each branch is standardized, reduced by PCA, RMS-scaled, and passed through an independent multilayer perceptron (MLP). The final predictions are obtained by averaging the three branch predictions.

This repository provides the fixed HemoPI2-2025 split, six pre-computed train/test feature matrices, source code, registered configurations, final models for five random seeds, per-sample predictions, aggregate result tables, and tests. Every released final checkpoint can be replayed on CPU without downloading or running the multi-billion-parameter PLMs.

![Branch and fusion performance](results/figures/Figure_1_branch_and_fusion_performance.png)

## 1. Introduction

HemoPLM aims to provide a reproducible computational framework for identifying hemolytic peptides and predicting their hemolytic activity. By integrating complementary representations from three pre-trained protein language models, HemoPLM captures different aspects of peptide sequence information through independent prediction branches and probability-level fusion.

2.Requirements

Python 3.11 or 3.12.

numpy==2.3.3
pandas==2.3.3
scikit-learn==1.7.2
scipy==1.16.2
threadpoolctl==3.6.0
torch==2.9.0

Install the verified CPU environment:

python -m pip install -r requirements-verified-cpu.txt
python -m pip install -e . --no-deps

For PLM feature extraction from FASTA sequences, install optional dependencies:

python -m pip install -e ".[features]"

3.Usage

# Classification
hemoplm evaluate --task classification --data-dir data --checkpoint checkpoints/hemoplm_classification_seed42.pt

# HC50 regression
hemoplm evaluate --task regression --data-dir data --checkpoint checkpoints/hemoplm_regression_seed42.pt

# Replay all random seeds
python scripts/replay_all_seeds.py