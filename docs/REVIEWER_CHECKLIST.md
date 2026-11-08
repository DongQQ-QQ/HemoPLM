# Reviewer-oriented checklist

| Question | Evidence in this repository |
|---|---|
| Are train/test sequences and labels available? | `data/metadata/`, `data/benchmarks/`, `docs/DATASETS.md` |
| Are all dataset origins and redistribution bases explicit? | `data/SOURCES.md`, `data/dataset_sources.tsv`, `THIRD_PARTY_NOTICES.md`, `third_party_licenses/` |
| Are PLM model identities and pooling rules explicit? | `configs/`, `src/hemoplm/features.py`, `docs/METHODS.md` |
| Can final results be checked without downloading PLMs? | Six `.npy` matrices, ten final checkpoints, `scripts/replay_all_seeds.py` |
| Is fold leakage prevented? | `src/hemoplm/preprocessing.py`, `src/hemoplm/training.py` |
| Is the fixed split protected from selection? | Config protocols and full-refit workflow in `training.py` |
| Are random seeds and epoch rules explicit? | `configs/classification.json`, `configs/regression.json` |
| Are metrics defined in code? | `src/hemoplm/metrics.py`, `tests/test_metrics.py` |
| Are per-sample predictions released? | `results/predictions/` for both tasks and all five seeds |
| Are ablations and fusion comparisons machine readable? | `results/tables/ablation_five_seed.csv`, `fusion_five_seed.csv` |
| Is statistical testing disclosed? | `results/tables/ablation_paired_tests.csv`, `results/README.md` |
| Is generalization probed? | cross-dataset and low-similarity CSVs/figures under `results/` |
| Are limitations stated? | `docs/MODEL_CARD.md`, README safeguards |
| Are files integrity protected? | `MANIFEST.sha256`, `scripts/verify_repository.py` |
| Is automated verification present? | `tests/`, `.github/workflows/ci.yml` |
| Is the reproducibility permission explicit? | `LICENSE` permits confidential peer review and non-commercial academic validation; third-party rights remain separate. |

## Claims that should not appear without qualification

- “Independent external validation”: the primary test set is a fixed public benchmark with historical exposure.
- “Significantly superior” for every ablation: after Holm correction, only the comparison with ESM2-t12-only reached corrected significance for all three primary metrics in the registered main analysis.
- “Negative means non-hemolytic”: it means HC50 > 100 µM under the dataset definition.
- “All 324 hyperparameter combinations were tested across five seeds”: the exhaustive search used seed42; only the top five validation candidates were confirmed across seeds 40–44.
- “Five seeds are five independent test cohorts”: they share the same 386 test samples.
