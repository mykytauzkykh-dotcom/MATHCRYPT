# MATHCRYPT 7.0.0 — publication instructions (GitHub, Zenodo, Netlify)

Prepared 2 December 2026. **Nothing has been published.** Every step below is for the author to carry out personally,
after deciding to publish. Steps that cannot be undone are marked ⚠.

Files referred to (in the delivery folder, checksums in `SHA256SUMS_FINAL.txt`):

| File | Use |
|---|---|
| `MATHCRYPT_7.0.0_final.bundle` | publication-safe git history (branches `main` = 6.0.0 history unchanged, `public/v7.0.0`; tag `v6.0.0`) |
| `MATHCRYPT_7.0.0_GITHUB_FINAL.zip` | source archive of the release commit (`git archive`) → GitHub release asset `MATHCRYPT_7.0.0_source.zip` |
| `MATHCRYPT_7.0.0_OFFLINE.html` | the application → GitHub release asset `mathcrypt-7.0.0.html` |
| `MATHCRYPT_7.0.0_ZENODO_FINAL.zip` | archive for a manual Zenodo upload (source + `CHECKSUMS.sha256` + `README_ARCHIVE.txt`) |
| `MATHCRYPT_7.0.0_NETLIFY_FINAL.zip` | contents of `site/` for Netlify |
| `MATHCRYPT_7.0.0_RESEARCH_DATA.zip` | all raw research data (`results/`, `figures/`) with data documentation |

## 0. Decisions to take first

1. Commit e-mail in the public history: the history contains the author's personal Gmail address and the GitHub
   no-reply address (both were already public in the 6.0.0 history). Keep, or rewrite before pushing.
2. Whether the scientific supervisor is listed as contributor for 7.0.0 (requires his consent).
3. Whether the portfolio link (`IsSupplementTo https://mykyta-uzkykh.netlify.app`) stays in the Zenodo record.
4. Funding: "none" unless the author knows otherwise.
5. That research code (`verification/`, `scripts/`, …) is MIT and data (`results/`, `figures/`) CC BY 4.0 — stated in
   `LICENSE-DOCS.md` in this release; `paper/` drafts have no explicit licence — decide.

## 1. GitHub

A clone of a bundle already has a remote called `origin` that points to the bundle file, so
`git remote add origin …` fails with "remote origin already exists". Rename the bundle remote first. Cloning with
`-b public/v7.0.0` avoids the warning "remote HEAD refers to nonexistent ref" (the bundle has no HEAD).
(Corrected 7 Dec 2026; the sequence below was tested against a local stand-in for GitHub.)

```bash
git clone -b public/v7.0.0 MATHCRYPT_7.0.0_final.bundle mathcrypt-public && cd mathcrypt-public
bash scripts/verify_public_history.sh . <your-private-patterns-file>     # must print RESULT: PASS
python3 scripts/scan_public_secrets.py .                                 # must print RESULT: PASS
git remote rename origin bundle                                          # keep the bundle as a second remote
git remote add origin https://github.com/mykytauzkykh-dotcom/MATHCRYPT.git
git fetch origin
git log --oneline -1 origin/main                                         # must show 251c74b (the public 6.0.0 main)
git merge-base --is-ancestor origin/main public/v7.0.0 && echo fast-forward OK   # must print "fast-forward OK"
git push --dry-run origin public/v7.0.0:main                             # preview only; nothing is sent
```

If `origin/main` is **not** `251c74b` (someone changed GitHub since), stop: do not force-push; ask for help.

⚠ Then (irreversible once others clone):

```bash
git push origin public/v7.0.0:main          # fast-forward of main; never --force
git tag -a v7.0.0 -m "MATHCRYPT 7.0.0" public/v7.0.0 && git push origin v7.0.0
```

Create the release on GitHub: tag `v7.0.0`, title "MATHCRYPT 7.0.0 — correctness and verification release",
body = `release/v7.0.0/GITHUB_RELEASE_NOTES_v7.0.0.md` (remove the "Draft — not published" box and fill in the date),
assets: `mathcrypt-7.0.0.html` (= `MATHCRYPT_7.0.0_OFFLINE.html`), `MATHCRYPT_7.0.0_source.zip`
(= `MATHCRYPT_7.0.0_GITHUB_FINAL.zip`), `SHA256SUMS` (the two lines for these files from `SHA256SUMS_FINAL.txt`).

## 2. Zenodo (new version of the existing record — never a new record)

Option A (GitHub integration, if enabled for the repository): publishing the GitHub release creates the Zenodo
version automatically; then edit its metadata to match `release/v7.0.0/ZENODO_METADATA_FINAL.json`.

Option B (manual): open https://doi.org/10.5281/zenodo.24540765 → **New version** → upload
`MATHCRYPT_7.0.0_ZENODO_FINAL.zip` (and optionally `MATHCRYPT_7.0.0_RESEARCH_DATA.zip`) → fill the fields from
`ZENODO_METADATA_FINAL.json` (title, version 7.0.0, creator with ORCID, affiliation, description, licences MIT and
CC BY 4.0, related identifiers) → check the preview → ⚠ **Publish** (a published version cannot be deleted).

Do not modify the published 6.0.0 record. Write down the new **version DOI**.

## 3. After the DOI exists (follow-up commit, e.g. tag `v7.0.0-doi` or release 7.0.1)

Replace the concept DOI by the version DOI and add the release date in: `CITATION.cff` (`doi`, `date-released`,
preferred-citation), `source/build.py` (`_Z`), `source/modules/m9j.js` (`ZEN`, plus the 3 built-in tests that check it),
`README.md`, `README_UK.md`, `CHANGELOG.md`, `release/v7.0.0/*`; rebuild (`python3 source/build.py`), run
`python3 -m pytest tests/python` and the built-in suite, commit, push. In the SoftwareX manuscript fill code-metadata
C1/C2, the data-availability statement and reference [new 7.0.0 Zenodo version].

## 4. Netlify (online platform https://quiet-haupia-3167e1.netlify.app)

1. Unzip `MATHCRYPT_7.0.0_NETLIFY_FINAL.zip` (it contains `index.html`, `sw.js`, `manifest.webmanifest`, two icons).
2. Netlify → the existing site → *Deploys* → drag the **whole folder** (not only `index.html`).
3. Check in a private window: header shows "version 7.0.0"; DOI badge 10.5281/zenodo.24540764.
4. Returning visitors: the renamed service-worker cache (`mathcrypt-7.0.0`) replaces the cached 6.0 app once the
   browser checks `sw.js` (immediately or within 24 h); a second reload may be needed (tested locally:
   `results/release_v7.0.0/build/sw_update_*.json`).

## 5. After publishing

* Verify the GitHub release page, the Zenodo record (DataCite), and that the asset checksums equal `SHA256SUMS_FINAL.txt`.
* Only then update the SoftwareX manuscript's availability statements and consider submission.
