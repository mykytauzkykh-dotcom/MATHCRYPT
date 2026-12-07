> **SUPERSEDED (7 Dec 2026).** Written for the release candidate (Phases 2–4); kept only as a record. For the final
> 7.0.0 release use `RELEASE_PUBLICATION_INSTRUCTIONS.md`. Where the two differ, the newer file applies.

# GitHub release instructions (for the author — nothing has been pushed)

**Do these steps only when you decide to publish.** The private research history must never be pushed.

1. **Use only the publication-safe history.**
   ```sh
   git clone MATHCRYPT_public-v7.0.0_FINAL.bundle MATHCRYPT-public && cd MATHCRYPT-public
   git log --oneline main..public/v7.0.0          # the rewritten research commits
   bash scripts/verify_public_history.sh . <patterns-file>          # patterns file kept privately; must print RESULT: PASS
   python3 scripts/scan_public_secrets.py . main public/v7.0.0      # must print RESULT: PASS
   ```
2. **Decide on the final version label.**
   * If you accept the open blockers as documented limitations, change `7.0.0-rc.1` to `7.0.0` in
     `source/modules/core.js` and `package.json`.
   * Rebuild with `python3 source/build.py`.
   * Re-run `python3 -m pytest -q tests/python` and `node tests/run_builtin_suite.js site/index.html`.
   * `scripts/check_release_metadata.py` rule R2 forbids a bare `7.0.0` before deposit, so update that rule in the
     same commit.
3. **Push the branch for review, without merging:**
   ```sh
   git remote add origin https://github.com/mykytauzkykh-dotcom/MATHCRYPT.git
   git push origin public/v7.0.0
   ```
   Then open a pull request into `main` and review the diff on GitHub.
4. **After merging:**
   ```sh
   git tag -a v7.0.0 -m "MATHCRYPT 7.0.0"
   git push origin v7.0.0
   ```
5. **Create the GitHub Release** from tag `v7.0.0`:
   * Paste `release/v7.0.0/GITHUB_RELEASE_NOTES_v7.0.0.md`, removing the "release candidate" box.
   * Attach the source zip from `python3 scripts/prepare_release.py`, `site/index.html` and `SHA256SUMS`.
6. **Zenodo:** if the GitHub–Zenodo integration is enabled for this repository, the release triggers a new Zenodo
   version. Otherwise follow `ZENODO_UPLOAD_INSTRUCTIONS.md`. **Do not create both**, or there will be two versions.
7. **After Zenodo assigns the DOI:**
   * Replace `CITATION.cff` with `release/v7.0.0/CITATION.cff.draft`, filling in the DOI and date.
   * Update the README DOI badges.
   * Commit, and push to `main`.

**Never push:** `research/*` branches, the `MATHCRYPT_research-v7.0-phase*.bundle` files, or `private/`.
