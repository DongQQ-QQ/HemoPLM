# Results index

## Primary five-seed results

| Task | Split | ACC / R | MCC / R² | AUROC / MSE |
|---|---|---|---|---|
| Classification | CV | 0.8148 ± 0.0023 | 0.6284 ± 0.0041 | 0.8721 ± 0.0037 |
| Classification | Test | 0.8306 ± 0.0051 | 0.6591 ± 0.0103 | 0.8891 ± 0.0043 |
| Regression | CV | 0.7387 ± 0.0027 | 0.5437 ± 0.0043 | 1.0469 ± 0.0085 |
| Regression | Test | 0.7528 ± 0.0044 | 0.5654 ± 0.0073 | 0.9339 ± 0.0157 |

For regression the columns are R, R², and MSE. Every value is mean ± sample SD across seeds 40–44.

## Machine-readable tables

- `hyperparameter_candidates_five_seed.csv`: five classification candidates confirmed after the seed42 search.
- `ablation_five_seed.csv`: full method plus eight branch/PCA ablations.
- `ablation_paired_tests.csv`: registered paired permutation/bootstrap and corrected p-values.
- `fusion_five_seed.csv`: early fusion, intermediate fusion, and independent-branch probability fusion.
- `cross_dataset_five_seed.csv`: HemoPLM and retrained LysePred across historical benchmark splits.
- `low_similarity_five_seed.csv`: seven branch combinations on 133 test peptides with maximum training identity <80%.
- `regression_candidates_five_seed.csv`: five regression candidates confirmed after the seed42 search.
- `regression_cv_per_seed.csv` and `regression_test_per_seed.csv`: final confirmation-stage validation and test records, including `trial_071`.

`predictions/` contains the final test probability or regression value for every sample, task, and seed. These files are the authoritative bridge from checkpoint to aggregate metric.

## Interpretation highlights

- Independent-branch probability fusion had the highest five-seed mean test ACC/MCC among the compared fusion strategies. Mean ranking alone is not a statistical significance claim.
- The full method reached test MCC 0.6591 ± 0.0103. Removing individual PLM branches reduced mean MCC, but most pairwise differences were not significant after the registered Holm correction.
- The fixed identity<80% subset yielded ACC 0.7865 ± 0.0067, MCC 0.5733 ± 0.0137, and AUROC 0.8117 ± 0.0059.
- Regression metrics are on `−ln(HC50/µM)`. R² is computed directly and is not assumed to equal R squared numerically after rounding.

## Figures

Figures include ROC/PR, confusion matrix, regression scatter, branch complementarity, fusion strategy, low-similarity performance, sequence-length distribution, and t-SNE representations. The fusion-strategy ROC/PR panel is `figures/fusion_strategy_roc_pr_seed42.png`; all released figure filenames are ASCII-only. PNGs are retained for GitHub preview; underlying result CSVs are preferred for numerical reuse.
