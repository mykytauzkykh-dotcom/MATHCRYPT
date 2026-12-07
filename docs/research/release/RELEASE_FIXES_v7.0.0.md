# MATHCRYPT 7.0.0 — release fixes (2 December 2026, branch `release/v7.0.0-final`)

No mathematical function was changed. Differential testing (20 properties, 2 126 334 cases) and output-field checks
(33 867 cases) give results identical to Phase 4. All raw evidence: `results/release_v7.0.0/`.

## A. Issues from the release-readiness audit (`RELEASE_READINESS_REPORT.md`, SoftwareX preparation)

| ID | Issue | Fix | Evidence |
|---|---|---|---|
| R-1 | Header said "research build 7.0.0-dev (unreleased; published version: 6.0.0)" while `M5.ver` was `7.0.0-rc.1` | header "version 7.0.0"; `M5.ver` and `package.json` 7.0.0 | release check "header shows internal version" (uk, en) |
| R-2 | CITATION.cff, `_Z` in build.py, `ZEN` in m9j.js, publication-centre defaults (m8b.js) described 6.0.0 | 7.0.0 title/version; concept DOI 10.5281/zenodo.24540764 until the **version DOI (PENDING)** exists; 6.0.0 DOI kept as previous version; user-visible "MATHCRYPT 6.0" labels (About, footer, Zenodo panels) updated; 3 built-in tests updated to the new values | `tests/python/test_repository.py` (updated), built-in suite 257/257 |
| R-3 | README / README_UK described 6.0.0 | updated (version, DOI PENDING, citation, asset name, supervisor wording) | — |
| R-4 | CHANGELOG "unreleased" header | 7.0.0 entry with release engineering section; release date PENDING | — |
| R-5 | Source archive built from an earlier commit | rebuilt from the final release commit | `SHA256SUMS_FINAL.txt` |
| R-7 | Hosted (Netlify) version serves 6.0 | **not deployable from here**; Netlify package + instructions prepared | `RELEASE_PUBLICATION_INSTRUCTIONS.md` |
| R-9 | Ukrainian text in the English interface | see B | `results/release_v7.0.0/i18n/` |
| R-11 (new) | **Online/offline inconsistency:** `site/sw.js` (cache-first service worker) was unchanged since 6.0 (cache `mathcrypt-6.0-zenodo`). A browser that had installed it would keep serving the cached 6.0 page even after 7.0.0 is deployed, because a byte-identical worker is never replaced | cache name `mathcrypt-7.0.0` (worker is replaced and deletes the old cache); manifest name 7.0 | `tests/release/sw_update_check.js`: with the rc.1 `sw.js` the page stays 6.0 after the update check; with the 7.0.0 `sw.js` it shows 7.0.0 (`results/release_v7.0.0/build/sw_update_*.json`). Until the browser performs its update check (it may delay it, at the latest 24 h) a returning visitor can still see 6.0 once |
| R-10 | Pell solution table clipped the y-column | CSS: numbers wrap inside the table (`#pltb`) | release check "Pell table fits the section" |

## B. English-interface defects found in this stage (new) and fixed

Found by `tests/release/tools/i18n_scan.js` and reproduced by `tests/release/tools/repro_en_bugs.js` on 7.0.0-rc.1
(`results/release_v7.0.0/i18n/en_mode_defects_rc1.json`).

| ID | Defect (7.0.0-rc.1 and earlier, English mode) | Severity | Cause | Fix |
|---|---|---|---|---|
| E-1 | **Task generator froze the browser tab** when "New task" was pressed in English mode (all three levels) | high (UI hang) | level read from the *translated* option text ("Easy") and looked up in a Ukrainian-keyed table → `undefined` → infinite loop in `nz()` | level read by `selectedIndex` |
| E-2 | Theory tab: "Diophantine equations" showed an empty text in English mode | medium | same pattern (translated option text used as key) | options carry the Ukrainian key as `value`; English texts added |
| E-3 | Advanced Diophantine hint showed broken markup ("» і права частина … \|One line …") in English and a truncated sentence in Ukrainian | low | the literal `|` inside a `⟦uk|en⟧` pair | markup restructured, `|` in `<code>` |
| E-4 | Original tabs (Diophantine equations, RSA, RSA animation, primes, generator, theory, practice, history, history of mathematics) produced Ukrainian-only output in English mode | low (localisation) | v1 code without translations | English texts via `_T(uk,en)`; outputs re-render on language change |
| E-5 | "НСД" in English output of Research Lab and Proof Center; "Грати", "Збільшити/Зменшити" buttons; two placeholders | low | text node contained a symbol next to the key | `T('НСД','gcd')`, markup split, `data-ph/data-phen` |

These are user-interface defects, not mathematical errors. No result of any computation changed.

## C. Not changed (documented)

* Sample input data remain Ukrainian on purpose (they demonstrate UTF-8/Cyrillic handling): RSA default message
  "Привіт, світе!", post-quantum default message, and the Ukrainian-alphabet cipher demonstration (Classical
  ciphers). Bilingual labels ("search / пошук", "непарне / odd", version-history stages) are unchanged.
* Names of the 257 built-in tests (Automatic tests tab) remain Ukrainian.
* History entries keep the language in which they were created.
* `factorBig(ψ₁₃)` stops within its Pollard-rho budget and returns `complete: false` (ψ₁₃ itself as unfactored
  cofactor) — correct labelling, not an error; ψ₁₃ = 1 287 836 182 261 · 2 575 672 364 521.

## D. Pre-publication corrections (7 December 2026)

| ID | Issue | Fix | Evidence |
|---|---|---|---|
| R-12 | three release logs contained local machine paths; the public-history redactor changed them, so `results/release_v7.0.0/SHA256SUMS` failed in the public tree | paths written as placeholders in the private repository too; checksums refreshed | `sha256sum -c` passes in both trees |
| R-13 | the publication instructions contained the author's e-mail address (public secret scan FAIL) | removed | `scan_public_secrets.py`: PASS |
| R-14 | `scripts/check_release_metadata.py` still enforced the Phase 2–4 rules (6.0.0 citation, no bare 7.0.0), so it failed on the final release | rewritten for 7.0.0 with the version DOI PENDING (rules R1–R7); `metadata_check.json` regenerated; pytest `test_release_metadata_consistent` | 22 PASS, 0 FAIL |
| R-15 | publication instructions said `git remote add origin …` after cloning the bundle, which fails ("remote origin already exists"); the clone also warned "remote HEAD refers to nonexistent ref" | `git clone -b public/v7.0.0 …`, `git remote rename origin bundle`, then add GitHub; fast-forward check and `--dry-run` push added | tested against a local stand-in remote (`FINAL_RELEASE_AUDIT.md`) |
| R-16 | `submission/` (unsubmitted journal package) was not export-ignored, so `git archive` of the private branch would include it | `submission/ export-ignore` in `.gitattributes` | checker rule R5 |
| R-17 | CHANGELOG pointed to a non-existent `I18N_FIXES.md`; Phase 4 instruction files (rc.1, supervisor as contributor) contradicted the final instructions | link corrected; old files marked SUPERSEDED | document cross-reference check |
