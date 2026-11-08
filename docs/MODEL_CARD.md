# HemoPLM model card

## Model summary

HemoPLM is a sequence-only research model for (1) binary classification at an HC50 threshold of 100 µM and (2) regression of `−ln(HC50/µM)`. It uses frozen representations from three general protein language models and small independently trained MLP branches.

## Intended use

- Retrospective ranking or screening of peptide sequences for research.
- Reproduction of the reported HemoPI2-2025 benchmark experiments.
- Method comparison, ablation, and representation-fusion research.

## Out-of-scope use

- Clinical, therapeutic, toxicological, or regulatory decisions without experimental validation.
- Claiming a negative prediction means complete absence of hemolysis.
- Extrapolation to non-natural amino acids, chemical modifications, cyclic peptides, mixtures, formulation effects, or experimental conditions absent from the source data.
- Treating predicted HC50 values as laboratory measurements.

## Inputs and outputs

Inputs are uppercase amino-acid sequences. Feature extraction retains at most the first 100 residues and maps unsupported residues to `X`. Classification returns a probability and the fixed 0.5 label. Regression returns `−ln(HC50/µM)` and its back-transformed HC50 estimate.

## Performance

Five-seed fixed-test classification: ACC 0.8306 ± 0.0051, MCC 0.6591 ± 0.0103, AUROC 0.8891 ± 0.0043. Five-seed fixed-test regression: R 0.7528 ± 0.0044, R² 0.5654 ± 0.0073, MSE 0.9339 ± 0.0157. Full tables and per-sample predictions are released under `results/`.

## Limitations and risks

- HemoPI2-2025 peptides are short (6–39 aa); performance on long proteins or very different chemical spaces is unknown.
- The test set is public and has been viewed historically, limiting claims of external validation.
- Labels depend on experimental sources and conditions; heterogeneous assays can introduce noise.
- General PLMs can encode database and homology structure that is not equivalent to causal biological understanding.
- Calibration, decision-curve utility, subgroup fairness, and prospective wet-lab validation are not established.
- Cross-dataset benchmarks have different construction rules; RNN-Hem and AMP-Combined have known duplication or label-conflict issues.

## Ethical and scientific use

Predictions should be treated as hypotheses for experimental follow-up. Report the exact checkpoint, feature-extraction version, threshold, and input preprocessing. Do not selectively report the best random seed; use the five-seed summaries or a prespecified ensemble analysis.

