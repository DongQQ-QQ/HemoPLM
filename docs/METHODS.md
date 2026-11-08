# Methods

## Tasks and labels

HemoPLM uses the fixed HemoPI2-2025 partition: 1,540 training peptides and 386 test peptides. Classification positives have HC50 ≤ 100 µM and negatives have HC50 > 100 µM. Regression predicts `y = −ln(HC50/µM)`; a larger value therefore indicates stronger hemolytic activity.

## Protein-language-model representations

The three frozen encoders are:

1. ESM2-t33 (`esm2_t33_650M_UR50D`), 1,280 dimensions.
2. ProtT5-XL (`Rostlab/prot_t5_xl_half_uniref50-enc`), 1,024 dimensions.
3. ESM2-t12 (`esm2_t12_35M_UR50D`), 480 dimensions.

Sequences are uppercased, stop symbols are removed, unsupported residues are mapped to `X`, and at most the first 100 residues are retained. BOS/EOS and other special tokens are excluded. Valid residue embeddings are averaged to one vector per encoder and peptide.

## Branch-specific preprocessing

For every PLM and every training partition independently:

1. Calculate feature mean and population SD from the partition.
2. Replace SD values below `1e-6` by 1 and standardize.
3. Fit randomized PCA with 256 components and `random_state=seed`.
4. Calculate one RMS scalar from all projected training values and divide by it.
5. Apply these fitted transformations unchanged to validation or test samples.

This ordering is enforced in `src/hemoplm/preprocessing.py`. No standardized-feature clipping is used.

## Prediction heads and fusion

Each branch is `Linear(256→77) → GELU → Dropout → Linear(77→64) → GELU → Dropout → Linear(64→1)`.

For classification, each branch uses binary cross-entropy with logits. The loss is averaged over the three branches; the final probability is the arithmetic mean of the three sigmoid probabilities. Dropout is 0.3, AdamW learning rate is 0.001, weight decay is 0.05, batch size is 64, and the classification threshold is 0.5.

For regression, the target is standardized within the current training partition. Each branch uses mean squared error and linear output; outputs are averaged and returned to the original `−ln(HC50/µM)` scale. The final tuned configuration uses learning rate 0.002, weight decay 0.05, dropout 0.3, and batch size 32.

## Validation and final refit

Seeds 40–44 each define a direct stratified five-fold split. Regression uses the classification label only for fold stratification. Classification checkpoints maximize validation MCC, breaking exact ties by AUROC and then earliest epoch. Regression checkpoints minimize validation MSE. Training allows at most 60 epochs, patience 10, minimum 5 epochs, and gradient-norm clipping at 1.0.

For every task and seed, the median of the five selected epochs is used to train a newly initialized model on all 1,540 training samples. Preprocessing is refitted on all training samples. The model is then evaluated once on the unchanged 386-sample test set.

The hyperparameter study searched 324 classification or regression combinations with seed42, then evaluated the top five validation candidates under seeds 40–44. Only the confirmation candidates—not all 324 candidates—were subjected to five-seed evaluation.

## Statistics

Classification metrics are ACC, MCC, AUROC, sensitivity, specificity, precision, F1, and average precision. Regression metrics are Pearson R, coefficient of determination R², MAE, MSE, and RMSE. Single-seed CV values are mean ± sample SD over five folds. Five-seed CV SD is computed over five seed-level fold means. Test SD is computed over the five full-refit test values. All SD calculations use `ddof=1`; 25 folds are not treated as 25 independent replicates.

