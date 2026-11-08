# Dataset sources and redistribution audit

This file is the source-of-record for every sequence dataset distributed with
HemoPLM. Counts refer to the released FASTA files, not to deduplicated
sequences. `dataset_sources.tsv` contains the same audit in machine-readable
form. Source pages and repository-level licenses were rechecked on 2026-11-08;
that date is not asserted to be the original download date of the retained
local snapshots.

## Complete source table

| Dataset | Released artifact and split | Original scientific source | Exact distribution snapshot used to justify redistribution | Processing and reviewer caveats |
|---|---|---|---|---|
| HemoPI2-2025 | `HemoPI2-2025_original.fasta`; 1,540 train / 386 test | HemoPI2, DOI [10.1038/s42003-025-07615-w](https://doi.org/10.1038/s42003-025-07615-w) | [raghavagps/HemoPI2](https://github.com/raghavagps/HemoPI2), repository-level GPL-3.0; no separate data-only license was found | Official membership retained. Four trailing-whitespace artifacts were stripped. Label is HC50 <= 100 µM; target is `-ln(HC50/µM)`. No normalized train/test sequence overlap. |
| HemoPI-1 | `HemoPI-1_original.fasta`; 884 / 220 | HemoPI, DOI [10.1038/srep22843](https://doi.org/10.1038/srep22843) | [raghavagps/HemoPI](https://github.com/raghavagps/HemoPI) and [Zenodo 10.5281/zenodo.20079960](https://doi.org/10.5281/zenodo.20079960), MIT; also matched against the AMPDeep MIT copy | CSV-to-FASTA conversion; split and label encoded in headers; no exact cross-split duplicates. |
| HemoPI-2 | `HemoPI-2_original.fasta`; 812 / 202 | HemoPI, DOI [10.1038/srep22843](https://doi.org/10.1038/srep22843) | Same HemoPI MIT release and AMPDeep cross-check as HemoPI-1 | Historical HemoPI benchmark, not HemoPI2-2025. |
| HemoPI-3 | `HemoPI-3_original.fasta`; 1,298 / 325 | HemoPI, DOI [10.1038/srep22843](https://doi.org/10.1038/srep22843) | Same HemoPI MIT release and AMPDeep cross-check as HemoPI-1 | One 133-aa record is preserved; only feature extraction truncates it to 100 residues. |
| HLPpred-Fuse | `HLPpred-Fuse_original.fasta`; 856 / 2,662 | HLPpred-Fuse, DOI [10.1093/bioinformatics/btaa160](https://doi.org/10.1093/bioinformatics/btaa160) | Exact records and split match the secondary copy in [milad73s/AMPDeep](https://github.com/milad73s/AMPDeep), repository-level MIT | The paper supplies scientific attribution; the AMPDeep snapshot supplies the stated redistribution basis. The paper's online availability alone is not treated as permission. |
| RNN-Hem | `RNN-Hem_original.fasta`; 1,938 / 619 | Capecchi et al., DOI [10.1039/D1SC01713F](https://doi.org/10.1039/D1SC01713F), source repository [reymond-group/MLpeptide](https://github.com/reymond-group/MLpeptide) | Exact records and split match the secondary AMPDeep MIT copy | Contains 59 exact sequence groups across train/test. Results must be qualified for leakage; no license claim is made for the original MLpeptide repository. |
| AMP-Combined | `AMP-Combined_original.fasta`; 1,802 / 100 | AMPDeep, DOI [10.1186/s12859-022-04952-z](https://doi.org/10.1186/s12859-022-04952-z) | [milad73s/AMPDeep](https://github.com/milad73s/AMPDeep), MIT; archival record [Zenodo 10.5281/zenodo.6992526](https://doi.org/10.5281/zenodo.6992526) | The released 1,902-record benchmark is retained, including duplicate and conflicting-label groups. |
| AMP-Combined-7179 | `AMP-Combined-7179_original.fasta`; 5,772 / 1,407 | Inputs trace to the HemoPI, HLPpred-Fuse, and RNN-Hem works above; AMPDeep DOI [10.1186/s12859-022-04952-z](https://doi.org/10.1186/s12859-022-04952-z) | HemoPI-1, HLPpred-Fuse, and RNN-Hem copies in the AMPDeep MIT repository | HemoPLM-derived union, not an official AMPDeep split. It contains 7,179 rows, 5,522 unique normalized sequences, and 121 conflicting-label sequence groups. Exact sequences were grouped with `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)` and the first fold was used as test. It is not a blind external set. |

The retained license texts are in `third_party_licenses/`; the scope and
limitations of the license mapping are explained in `THIRD_PARTY_NOTICES.md`.
Repository-level license statements are reported conservatively and should
not be read as legal advice or as a representation that a journal article by
itself grants redistribution permission.

## Released-file checksums

| File | SHA-256 |
|---|---|
| `AMP-Combined_original.fasta` | `36a1055f55bf6dca46ed5b675b399c8efa2f561008f4565c1cd12a84f5753892` |
| `AMP-Combined-7179_original.fasta` | `5547689969e3d1dbcd2a277814a82c8f111a8866577f87260baeeaaf93dbe364` |
| `HemoPI-1_original.fasta` | `909d47c0408cf1f80c08484f551966d6ca4dbe7d7b71760639dfc2b0988b460e` |
| `HemoPI-2_original.fasta` | `39aa02afbec2ae09c5e7f3065ea42386e718fa3d3634f29397ad94e5fdb81482` |
| `HemoPI-3_original.fasta` | `734b5c93e4223a10fcbbae289f36673552867e6f823f7f7b0e638a0829fca1e6` |
| `HemoPI2-2025_original.fasta` | `58763beb4527ffd7807c892a5d948e9f42272db50dd9d0af779d07fb637ebdf8` |
| `HLPpred-Fuse_original.fasta` | `8252234168adeff39b5b59f4520ce1bd57785fa072440ef3ce8b25aea0b42f83` |
| `RNN-Hem_original.fasta` | `c641dec6c5dcfec175870d0cb016152913f71f8d71a5873942b76e1f32c85c23` |

## Pretrained-model provenance

The repository does not redistribute foundation-model weights. The released
feature matrices were generated from `esm2_t33_650M_UR50D`,
`esm2_t12_35M_UR50D`, and
`Rostlab/prot_t5_xl_half_uniref50-enc`. ESM-2 is described in DOI
[10.1126/science.ade2574](https://doi.org/10.1126/science.ade2574); ProtTrans is
described in DOI [10.1109/TPAMI.2021.3095381](https://doi.org/10.1109/TPAMI.2021.3095381).
Anyone regenerating features must obtain the weights from their providers and
comply with the provider terms then in force.
