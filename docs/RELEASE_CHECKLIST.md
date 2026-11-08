# Public-release checklist

## Confirmed for this release

- Project name: **HemoPLM**.
- `CITATION.cff` was removed because final author metadata has not been provided.
- No personal name or institutional affiliation placeholder remains.
- Original HemoPLM materials use the narrow peer-review and non-commercial academic-validation license in `LICENSE`.
- Dataset scientific sources, exact distribution snapshots, transformations, caveats, checksums, and redistribution bases are recorded in `data/SOURCES.md` and `data/dataset_sources.tsv`.
- Third-party rights are separated from the HemoPLM license in `THIRD_PARTY_NOTICES.md`, with upstream texts retained in `third_party_licenses/`.

## Actions before making GitHub public

- Confirm with the rights holder and relevant institution that the custom HemoPLM license text expresses the intended permission. This repository records the audit but does not provide legal advice.
- Add a stable contact or GitHub issue channel for requests that fall outside the narrow license.
- When the manuscript is published, add its final title, journal citation, and publisher-assigned DOI to the README. Do not invent a DOI before assignment.
- Create a versioned GitHub release; optionally archive that release on Zenodo to obtain a separate software DOI.
- Run `python scripts/verify_repository.py`, `python scripts/replay_all_seeds.py`, and `python -m unittest discover -s tests -v` from a fresh clone.
- Check that no private paths, credentials, tokens, unpublished reviewer files, or personal identifiers are present.
