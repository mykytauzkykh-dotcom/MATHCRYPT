> **SUPERSEDED (7 Dec 2026).** Written for the release candidate (Phases 2–4); kept only as a record. For the final
> 7.0.0 release use `RELEASE_PUBLICATION_INSTRUCTIONS.md`. Where the two differ, the newer file applies.

# Checklist: publishing v7.0.0 as a NEW VERSION of the existing Zenodo record (author only)

1. Read and approve `docs/research/*`, `paper/PAPER_DRAFT.md`, `release/v7.0.0/RELEASE_NOTES.md`.
2. Push `research/v7.0`, open a pull request, review the diff, merge into `main`.
3. Tag `v7.0.0` on the merge commit; run `python3 scripts/prepare_release.py`; attach the zip, `site/index.html` and
   `SHA256SUMS` to a GitHub Release.
4. On Zenodo open record 10.5281/zenodo.24540765 → **New version** (never edit or delete the 6.0.0 files).
   Upload the same files; version "7.0.0"; keep creators; keep the supervisor as contributor as in 6.0.0;
   related identifiers: GitHub release URL (isSupplementTo), 6.0.0 version DOI (isNewVersionOf — Zenodo adds it).
   Check that "Is supplement to" points where you intend (6.0.0 points to the portfolio site, README to the platform).
5. Publish → Zenodo assigns the v7.0.0 version DOI. Only now: fill it into `CITATION.cff`, `source/build.py`
   (metadata block) and `source/modules/m9j.js`; update `tests/python/test_repository.py` constants; rebuild; commit.
6. Community: acceptance into a Zenodo community is curation, not peer review — describe it that way.
