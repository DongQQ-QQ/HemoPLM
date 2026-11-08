# Data

`metadata/train.csv` and `metadata/test.csv` preserve the official HemoPI2-2025 1,540/386 split and align exactly with every feature row. `features/` contains the three frozen valid-residue mean-pooled representations used by downstream models. `benchmarks/` contains original FASTA conversions used for cross-dataset experiments.

Do not fit standardization or PCA globally. The training code fits all transformations inside the current fold, then refits them using all training samples only for the final model.

Primary data source: HemoPI2, *Prediction of hemolytic peptides and their hemolytic concentration*, Communications Biology (2025), DOI [10.1038/s42003-025-07615-w](https://doi.org/10.1038/s42003-025-07615-w), official repository [raghavagps/HemoPI2](https://github.com/raghavagps/HemoPI2).

The complete release audit is in [SOURCES.md](SOURCES.md), with a machine-readable companion in [dataset_sources.tsv](dataset_sources.tsv). It identifies the scientific origin and the exact distribution snapshot separately, because a publication citation is not by itself a redistribution grant. See [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) for the upstream-license mapping and `third_party_licenses/` for retained license texts.

Original HemoPLM materials are limited to peer review and non-commercial academic validation under [LICENSE](../LICENSE). That project license does not replace or narrow third-party terms. See [docs/DATASETS.md](../docs/DATASETS.md) for counts, duplicate audits, and known benchmark limitations.
