# Datasets and split audit

The complete provenance, DOI, distribution snapshot, redistribution basis,
transformation record, and SHA-256 checksum for every released FASTA file are
maintained in [`data/SOURCES.md`](../data/SOURCES.md) and
[`data/dataset_sources.tsv`](../data/dataset_sources.tsv). Scientific
attribution and redistribution authorization are recorded separately.

## Primary HemoPI2-2025 benchmark

| Split | Samples | Positive | Negative | Length range |
|---|---:|---:|---:|---:|
| Training | 1,540 | 712 | 828 | 6–39 aa |
| Test | 386 | 179 | 207 | 6–39 aa |

The class boundary is HC50 ≤ 100 µM versus HC50 > 100 µM. Every record also has a positive finite HC50 value used for regression. `data/metadata/train.csv` and `test.csv` preserve feature row order and contain `sample_id`, `sequence`, `label`, split, row, length, `hc50_um`, and `regression_target`.

Audit checks performed before release:

- IDs are unique within each split.
- Sequence lengths and rows match metadata.
- Classification labels agree with the HC50 source tables.
- Regression targets equal `−ln(hc50_um)`.
- All six feature matrices contain finite values with the registered dimensions.
- No normalized sequence is shared between the training and test sets.

The dataset originates from HemoPI2, DOI [10.1038/s42003-025-07615-w](https://doi.org/10.1038/s42003-025-07615-w), with source code/data also released by the original authors at [raghavagps/HemoPI2](https://github.com/raghavagps/HemoPI2). The source repository declares GPL-3.0 at repository level; no separate data-only license was found during the release audit. Users must consult the upstream terms before further redistribution.

## Additional benchmark FASTA files

| File | Training | Test | Total | Notes |
|---|---:|---:|---:|---|
| HemoPI-1 | 884 | 220 | 1,104 | No duplicate sequences |
| HemoPI-2 | 812 | 202 | 1,014 | Historical dataset, distinct from HemoPI2-2025 |
| HemoPI-3 | 1,298 | 325 | 1,623 | One 133-aa sequence; feature rule retains first 100 residues |
| HLPpred-Fuse | 856 | 2,662 | 3,518 | No cross-split duplicates |
| RNN-Hem | 1,938 | 619 | 2,557 | Contains 59 cross-split duplicate sequences; interpret cautiously |
| AMP-Combined | 1,802 | 100 | 1,902 | Contains duplicate and conflicting-label groups |
| AMP-Combined-7179 | 5,772 | 1,407 | 7,179 | Grouped split constructed to isolate exact duplicate sequences |

The original FASTA records are retained in `data/benchmarks/`. Because RNN-Hem and AMP-Combined have known duplicate/conflicting-label limitations, the primary claims should rest on HemoPI2-2025 and explicitly qualified cross-dataset analyses.

HLPpred-Fuse and RNN-Hem retain their original papers as scientific sources,
but the exact files in this release are traced to the secondary AMPDeep MIT
distribution. `AMP-Combined-7179` is a HemoPLM reconstruction from AMPDeep
inputs, not an author-released or blind external split. These distinctions are
material to both licensing and interpretation.

## Feature arrays

Each `data/features/{split}_{plm}.npy` is a float32 matrix in the exact metadata row order. Shapes are:

- ESM2-t33: `[N, 1280]`
- ProtT5-XL: `[N, 1024]`
- ESM2-t12: `[N, 480]`

These are frozen, valid-residue mean-pooled features before any standardization or PCA. Keeping preprocessing downstream ensures every fold fits its transformations using only the fold's training members.
