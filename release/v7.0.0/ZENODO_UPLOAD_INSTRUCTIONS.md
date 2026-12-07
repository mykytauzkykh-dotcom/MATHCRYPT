> **SUPERSEDED (7 Dec 2026).** Written for the release candidate (Phases 2–4); kept only as a record. For the final
> 7.0.0 release use `RELEASE_PUBLICATION_INSTRUCTIONS.md`. Where the two differ, the newer file applies.

# Zenodo upload instructions (new version of 10.5281/zenodo.24540765) — for the author; nothing uploaded

**Prerequisites.**
* The author has decided to publish.
* The open blockers are either resolved, or accepted and stated in the description.
* The GitHub release exists, or you deliberately deposit manually. Use only **one** route.

1. Sign in to zenodo.org and open the **6.0.0 record**. Click **"New version"**; this keeps the concept DOI
   10.5281/zenodo.24540764.
2. **Files.**
   * Remove the 6.0.0 files from the new-version draft.
   * Upload `MATHCRYPT_7.0.0_ZENODO_FINAL.zip`. This archive is built only after the blockers are settled; until then
     the release-candidate archive `MATHCRYPT_7.0.0-rc.1_ZENODO.zip` must not be deposited as "final".
3. **Metadata.** Copy from `release/v7.0.0/ZENODO_METADATA_FINAL.json` / `.md`:
   * title, version 7.0.0 and creator with ORCID and affiliation;
   * licences: MIT and CC BY 4.0;
   * keywords and related identifiers;
   * description: `ZENODO_DESCRIPTION.md`, choosing paragraph (a) or (b).
   * Resolve the three "author decisions": supervisor contributor, portfolio link and funding.
4. **Do not type a DOI.** Zenodo reserves or assigns it. Click "Reserve DOI" if you want it before publishing, so that
   it can go into `CITATION.cff`.
5. **Preview**, check every field, and only then **Publish**. A published version cannot be deleted.
6. **Afterwards:**
   * Update `CITATION.cff` (DOI, date, version) and the README badges in the public repository.
   * Add the DOI to the manuscript's software-availability statement.
