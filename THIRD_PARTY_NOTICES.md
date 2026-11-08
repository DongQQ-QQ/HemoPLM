# Third-party notices

HemoPLM contains original project materials and separately licensed
third-party dataset records. The custom HemoPLM license applies only where the
repository owner has authority to license the material. It does not withdraw,
replace, or narrow rights independently granted by third parties.

| Material in this repository | Upstream source | Stated basis retained with this release |
|---|---|---|
| HemoPI-1, HemoPI-2, and HemoPI-3 benchmark records | [raghavagps/HemoPI](https://github.com/raghavagps/HemoPI) | Repository/Zenodo MIT license; see `third_party_licenses/HemoPI_MIT.txt` |
| HLPpred-Fuse, RNN-Hem, AMP-Combined, and inputs used to build AMP-Combined-7179 | [milad73s/AMPDeep](https://github.com/milad73s/AMPDeep) | AMPDeep repository-level MIT license; see `third_party_licenses/AMPDeep_MIT.txt`. Original papers remain the scientific sources listed in `data/SOURCES.md`. |
| HemoPI2-2025 records | [raghavagps/HemoPI2](https://github.com/raghavagps/HemoPI2) | Source repository declares GPL-3.0 at repository level; no separate data-only license was found. See `third_party_licenses/HemoPI2_GPL-3.0.txt`. |

The mapping above records the most specific source terms found during the
2026-11-08 release audit; it is not legal advice. Where the upstream scope is
uncertain, users should consult the upstream maintainer before further
redistribution. The HLPpred-Fuse and RNN-Hem papers are not themselves treated
as the redistribution grant: their exact files in this release are traced to
the AMPDeep MIT distribution snapshot.

Pretrained ESM-2 and ProtT5 weights are not included. Frozen feature matrices
and HemoPLM checkpoints are included for scientific replay, but the upstream
model names and citations are retained in `data/SOURCES.md` and
`docs/METHODS.md`. Anyone downloading the pretrained weights separately must
follow the provider terms.

No third-party author, institution, journal, or repository maintainer is
represented as endorsing HemoPLM.
