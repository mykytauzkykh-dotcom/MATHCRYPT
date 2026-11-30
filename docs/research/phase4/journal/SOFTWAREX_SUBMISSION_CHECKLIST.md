# SoftwareX submission checklist — MATHCRYPT 7.0 (prepared 30 Nov 2026; **not submitted**)

**Source status.** The official SoftwareX *Guide for Authors* page could not be retrieved from this environment
(the elsevier.com request failed). Every item marked **[verify]** must be checked by the author on the current
official Guide for Authors before submission. Items marked **[source: …]** were confirmed from the named page on
30 Nov 2026.

## Verdict: **NOT READY** for submission

## Requirements

| # | Requirement | Status for MATHCRYPT | Source |
|---|---|---|---|
| 1 | Original Software Publication (OSP) = a short descriptive paper of **at most 3000 words** + an open-source software distribution | ✗ The manuscript v0.4 has ≈ 5 600 words (without references) and is an empirical *verification case study*, not a software description | [source: Elsevier journal page, shop.elsevier.com/journals/softwarex/2352-7110] |
| 2 | Software must be **freely available** at submission | ✗ not yet: the repository is public only up to 6.0.0; 7.0.0 is not pushed | [source: same page] |
| 3 | Published software is hosted on **GitHub**; the accepted version is copied to the journal's GitHub repository | ✓ possible: https://github.com/mykytauzkykh-dotcom/MATHCRYPT (MIT) | [source: same page] |
| 4 | The **mandatory journal template** (Word or LaTeX) with code-metadata tables; only GitHub repositories accepted in the metadata tables | ✗ not used yet. The *update* template (v6, March 2026) states that only articles in the template are considered; the OSP template is linked from the Guide for Authors **[verify]** | [source: SoftwareX software-update template v6, legacyfileshare.elsevier.com] |
| 5 | Code metadata: current version, permanent link, legal licence, versioning system, languages, dependencies, documentation, support e-mail | draft values below; **[verify]** the exact table fields in the OSP template | [verify] |
| 6 | Highlights | draft in `HIGHLIGHTS_DRAFT.md`; whether required and their format **[verify]** | [verify] |
| 7 | Declaration of generative-AI use | Required by Elsevier journals generally; exact SoftwareX wording **[verify]**. The manuscript already contains an AI-assistance section stating that the audits are not human peer review | [verify] |
| 8 | Competing interests, CRediT and funding statements | to be added in template form **[verify]** | [verify] |
| 9 | Data availability statement | present in v0.4; must point to the public repository and Zenodo DOI after release | — |
| 10 | Article publishing charge | DOAJ lists "up to 760 USD" with a waiver policy. **Not confirmed on an Elsevier page — [verify]** | [source: doaj.org entry for 2352-7110, third party] |
| 11 | Code Ocean | **Not mentioned** on the SoftwareX journal page that was retrieved. Do **not** assume it is mandatory; check the Guide **[verify]** | — |
| 12 | Reproducibility / supplementary material | scripts, data and reproducibility guides exist in the repository | — |

## Code metadata (draft values for the template)
| Field | Value |
|---|---|
| Current code version | 7.0.0 (currently 7.0.0-rc.1, not released) |
| Permanent link to code | https://github.com/mykytauzkykh-dotcom/MATHCRYPT (tag `v7.0.0` — not yet created) |
| Reproducible capsule | none (Code Ocean not used; not confirmed as required) |
| Legal code licence | MIT (documentation and data CC BY 4.0) |
| Code versioning system | git |
| Languages, tools | JavaScript (ES2020, BigInt), HTML/CSS; Python 3 (build, verification); Node.js 22 and Playwright (tests) |
| Requirements and dependencies | a modern browser; no runtime dependencies (three.js and a web font are optional and served from a CDN) |
| Documentation | README.md, README_UK.md, docs/ |
| Support e-mail | **author to provide** (not filled in here) |

## What must happen before a SoftwareX submission
1. Resolve or explicitly accept blockers B1–B3 (`REMAINING_BLOCKERS.md`).
2. Publish 7.0.0: GitHub release and Zenodo version DOI.
3. **Rewrite** the manuscript as an OSP in the official template, at most 3000 words, centred on the *software*
   (purpose, architecture, verification, illustrative examples, impact). The verification study can be summarised
   and cited from the Zenodo archive.
   * Alternatively, keep the full case study for a venue that publishes empirical software-engineering studies.
     That choice belongs to the author; no other journal's requirements were checked.
4. Check every **[verify]** item on the official Guide for Authors.
5. Fill in the declarations (AI, competing interests, CRediT, funding).
