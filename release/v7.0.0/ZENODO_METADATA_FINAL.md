# Zenodo metadata — verification of 6.0.0 (B5) and final metadata for 7.0.0

## B5: the published 6.0.0 record — **RESOLVED** (checked 29 Nov 2026)
The Zenodo record page and the DataCite API record for 10.5281/zenodo.24540765 were both reached with the web-fetch
tool. They agree with each other.

| Field | Published record | Manuscript ref. [1] / `CITATION.cff` | Match |
|---|---|---|---|
| Title | MATHCRYPT 6.0: An Interactive Computational Research Platform for Diophantine Equations, Number Theory, and Modern Cryptography | same | yes |
| Creator | Uzkykh, Mykyta; affiliation Kharkiv Private Lyceum "Kharkiv Collegium", Kharkiv, Ukraine | same | yes |
| ORCID | **not shown** in the record; DataCite lists no name identifier | `CITATION.cff` has 0009-0001-7704-8083 | ⚠ the 6.0.0 record lacks the ORCID; add it in 7.0.0 |
| Version | 6.0.0 (the page also says "6.0 Final") | 6.0.0 | yes |
| Publication date | 2026-11-25 (DataCite Issued; Created 2026-11-24) | 2026 / `date-released: 2026-11-25` | yes |
| Resource type | Software (no subtype) | software | yes |
| Licences | CC BY 4.0 and MIT | MIT (code) + CC BY 4.0 (docs) | yes |
| DOI / concept DOI | 10.5281/zenodo.24540765; IsVersionOf 10.5281/zenodo.24540764 | same | yes |
| Other | a Supervisor contributor (with university affiliation); IsSupplementTo https://mykyta-uzkykh.netlify.app | not in the 7.0.0 drafts | author decision (below) |

**Conclusion.** Reference [1] accurately describes the published record. The existing publication was not
modified.

## Final metadata for 7.0.0 (`ZENODO_METADATA_FINAL.json`, current Zenodo/InvenioRDM field names)
* **Title:** MATHCRYPT 7.0: An Interactive Computational Research Platform for Diophantine Equations, Number Theory,
  and Modern Cryptography
* **Version:** 7.0.0. Publication date to be set on release day. **No DOI is invented**; Zenodo assigns it.
* **Creator:** Mykyta Uzkykh, ORCID 0009-0001-7704-8083, Kharkiv Private Lyceum "Kharkiv Collegium", Kharkiv,
  Ukraine.
* **Licences:** MIT (software), CC BY 4.0 (documentation and data).
* **Related identifiers:** isNewVersionOf 10.5281/zenodo.24540765; isSupplementTo
  https://github.com/mykytauzkykh-dotcom/MATHCRYPT.
* **Keywords:** Diophantine equations, number theory, primality testing, Miller–Rabin test, strong Lucas test,
  cryptography education, software verification, mutation testing, differential testing, AI-assisted software,
  reproducible research.
* **Description:**
  * the corrections;
  * the verification materials, with honest status;
  * the AI-assistance statement;
  * a not-for-production-security notice.
* **Funding:** none declared. Please confirm.

## Author decisions required before upload
1. **Supervisor contributor.** It is listed in 6.0.0 and in the README, but **not** copied into 7.0.0, so as not to
   imply supervision or endorsement of the 7.0.0 work. Add it only with that person's agreement.
2. **Portfolio link** (IsSupplementTo the netlify site): keep or drop.
3. **Funding:** confirm "none".

## Update — 2 December 2026 (final 7.0.0)
`ZENODO_METADATA_FINAL.json` was updated for the final build: release-engineering paragraph added, AI assistants named
(Claude, Anthropic; ChatGPT, OpenAI — the extent of ChatGPT use is to be confirmed by the author), publication date and
version DOI marked **PENDING**. The record has **not** been uploaded.
