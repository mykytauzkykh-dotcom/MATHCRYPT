# Changelog

All notable changes to this project are documented here. Versions follow the Zenodo releases.

## 7.0.0 — release prepared 2026-12-02 (branch `release/v7.0.0-final`); release date and version DOI: PENDING
Scientific modernisation following feedback from an external expert. **Not yet published** at the time of writing;
the version DOI will be assigned by Zenodo on deposit (concept DOI for all versions: 10.5281/zenodo.24540764).

**Release engineering (2026-12-02; no change to any mathematical function)**
* Version set to `7.0.0` (`core.js`, `package.json`); the page header now shows "version 7.0.0" (was
  "research build 7.0.0-dev", inconsistent with the internal `7.0.0-rc.1`).
* Citation metadata (`CITATION.cff`, `source/build.py`, `m9j.js` ZEN, publication-centre defaults in `m8b.js`) now
  describe 7.0.0 and cite the concept DOI until the version DOI exists; the 6.0.0 version DOI is kept as the previous
  release. User-visible "MATHCRYPT 6.0" labels (About, footer, Zenodo panels) updated. The three built-in tests that
  check these metadata were updated to the 7.0.0 values (the suite still has 257 tests).
* Pell equation tab: very large solutions no longer push the y-column out of view (CSS only).
* English interface: Ukrainian strings shown in English mode were translated (see
  `docs/research/release/RELEASE_FIXES_v7.0.0.md`).
* README / README_UK updated for 7.0.0; source archive rebuilt from the final commit.

**Pre-publication corrections (2026-12-07; no change to any mathematical function or to the application file)**
* `scripts/check_release_metadata.py` rewritten for the final release: all sources must say 7.0.0, the version DOI and
  release date must be PENDING, the concept DOI is cited and the 6.0.0 DOI kept as previous version; regenerated
  `release/v7.0.0/metadata_check.json` (22 PASS, 0 FAIL); new pytest `test_release_metadata_consistent`.
* Publication instructions: corrected git-remote steps after cloning the bundle (`origin` already points to the
  bundle; it is now renamed before GitHub is added); Phase 4 instruction files marked superseded.
* `submission/` excluded from release archives (`export-ignore`); local machine paths in three release logs written
  as placeholders.

**Mathematical corrections** (details: `docs/research/MATHEMATICAL_ISSUES.md`)
* **Critical:** Miller–Rabin used 12 prime bases (2…37) but claimed the 13-base deterministic bound (< 3.3·10²⁴); ψ₁₂ was
  reported prime. Now 13 bases (deterministic for n < ψ₁₃, Sorenson & Webster 2017) plus a strong Lucas test above ψ₁₃;
  new `M5.primality(n)` returns an explicit certainty (`deterministic` / `probable`).
* `factorBig`: no longer reports ψ₁₂ as a certain prime factor; "probable" threshold = ψ₁₃.
* `isqrt`: no overflow for n > 2¹⁰²⁴. `modpow`: rejects negative exponents and non-positive moduli.
* Dashboard RSA (`m9g.js`): rejects composite or equal p, q.
* 9 new in-app regression tests (v7 prefix); 248 original tests unchanged and passing.

**Research layer (development only, not shipped in the app file)**
* `verification/`: Node harness for the shipped modules; independent differential verification (20 properties,
  2 126 334 cases); verification-strategy study (7 strategies, 4 real defects, 101 mutants, control).
* `benchmarks/`, `scripts/`: complexity experiments (operation counts vs bit-cost model vs time, 8–2048 bits);
  MATHCRYPT vs CPython on identical inputs.
* `experiments/sac_bic.py`: SAC matrices and BIC with Holm/BH corrections; finding: MATHCRYPT's mulberry32 passes SAC
  but fails BIC (bits j, j+14).
* `results/`, `figures/`: all raw data and figures; `REPRODUCIBILITY.md`, `DATA_AVAILABILITY.md`,
  `requirements-research.txt`.
* `docs/research/`: audit, issues, gaps, plan, baseline, research questions and methodology, verification,
  complexity, SAC/BIC, AI-verification study, platform comparison, expert-feedback response, plain-language notes.
* `paper/`: draft paper (Markdown + LaTeX).

**Phase 4 — release verification (branch `research/v7.0-phase4`, 2026-11-29/30; release candidate 7.0.0-rc.1)**
* **Fix:** `primRoots(1)` now reports the single primitive root 0 of the trivial group (ℤ/1ℤ)^×, consistent with
  `count = 1` (`m6.js`; was `roots: []`). Version label set to 7.0.0-rc.1. See
  `docs/research/phase4/BUGFIX_PRIMROOTS_REPORT.md`.
* **External harness:** fixed the SymPy xgcd adapter (`sympy.gcdex` → `sympy.igcdex`); added factorisation,
  primitive roots (including n = 1) and Pell; raw per-case outputs. External tools were still not run (no network).
* **Browser tests:** UI smoke test (`tests/ui_smoke_phase4.js`) of all 44 tabs online and offline, at desktop and
  phone widths, in Chromium-based engines; Firefox, WebKit, Edge and Safari not available.
* **Zenodo:** the 6.0.0 record was verified; final 7.0.0 metadata prepared (`release/v7.0.0/ZENODO_METADATA_FINAL.*`).
* **Public history:** publication-safe history rebuilt including Phase 4; secret/e-mail/path scanner added
  (`scripts/scan_public_secrets.py`).
* Manuscript v0.4; release, Zenodo and journal-submission preparation documents. Nothing published.

**Phase 3 — validation and publication preparation (branch `research/v7.0-phase3`, 2026-11-28; no change to the app's code)**
* Output-field regression checks (`verification/phase3/field_checks.py`, pytest): `factorBig.probable`, CRT `coprime`/`cp`
  and step texts, Pell `periodLen` and step values, μ, τ, σ, Legendre, primitive roots, continued fractions,
  convergents, Fibonacci/Lucas, Carmichael λ, sieve; post hoc demonstration that they detect H40 and B093.
  Phase 1/2 data and scores unchanged.
* Minor finding (not fixed): `primRoots(1)` returns `roots: []` with `count: 1` (expected-failure test).
* Browser suite in Chrome 153 and Chromium 158, online and with all network blocked (257/257 each); Firefox and
  WebKit not available in the environment; Safari not tested.
* External comparison: PARI λ(n) bug fixed, `gp` executable backend added, Windows/WSL scripts; not run (no network).
* Lean: `sprp` model corrected, fragile proof step replaced, axiom report and check scripts; not machine-checked.
* Methodology audit (cluster bootstrap, Holm, timeout counts, wording: "hash-committed", "procedurally blinded").
* References re-verified (McKeeman and SEC 2 resolved; unconfirmed Jaeschke DOI removed).
* Publication-safe history tooling (`scripts/make_public_history.sh`, `verify_public_history.sh`, `redact_tree.py`).
* Manuscript v0.3 (Markdown, LaTeX, PDF, DOCX); affiliation unified to Kharkiv Private Lyceum "Kharkiv Collegium".

**Phase 2 — re-executed verification (branch `research/v7.0-phase2`, 2026-11-28; no change to the app's maths)**
* Full differential run (2 126 334 cases, 0 failures) and Chrome built-in suites (257/257; 6.0.0: 248/248) repeated;
  outputs byte-identical to Phase 1.
* `verification/phase2/lucas_expansion.py`: 52 Pocklington-certified non-Mersenne primes (84–2048 bits), 10 standard
  primes, 125 structured composites (incl. all 25 strong Lucas pseudoprimes < 2·10⁵); new `lucas_p2` strategy and
  pytest fixture. All six Lucas-located Phase 1 survivors are now detected (Phase 1 said "five": corrected).
* Blinded mutation experiment (pre-registered; frozen suite committed before 100 hash-seeded mutants were sealed).
* Equivalent-mutant review (H14 now proved) and sensitivity analysis: scores reported as ranges; ranking stable.
* `external/`: comparison harness and Windows/WSL instructions for SymPy, PARI/GP, SageMath (not run: no network).
* `formal/lean/`: Lean 4 sources for models of modpow, extended Euclid and the ψ₁₂ facts (**not machine-checked**).
* Paper v0.2 (corrections: finite set below ψ₁₃, data not yet public, five vs four defects, six survivors, layout,
  references); release metadata drafts for 7.0.0 (`zenodo.json.draft`, `codemeta.json.draft`, checker script).
* The external expert is no longer named in public files; the letter draft moved to `private/` (export-ignored).
* `package.json` version set to `7.0.0-dev` (was out of step).

**Application**
* New tab **Research Lab 2.0** (Research group): live primality-certainty checks, operation counts, SAC and BIC on
  MATHCRYPT's generator and a control function, recorded results with SHA-256 provenance, CSV/JSON export.

## Unreleased — repository infrastructure (2026-11-27)
Documentation and tooling only. **No change to the application:** `source/`, `site/` and `offline/` are
unchanged and `site/index.html` is still byte-identical to the file deposited on Zenodo.
* README rewritten as a structured research-software description (abstract, background, objectives,
  mathematical foundations, architecture diagrams, algorithms, validation, limitations, citation).
* `CITATION.cff` completed from the published Zenodo/DataCite record: `date-released: 2026-11-25`, author
  ORCID and affiliation, `repository-code`, both licences (MIT, CC-BY-4.0), version and latest-version DOIs.
* New `docs/MATHEMATICAL_FOUNDATIONS.md`, `examples/` (worked examples + independent Python reference code),
  `assets/screenshots/` (screenshots of 6.0.0).
* New tests: `tests/python/` (pytest: reproducible build, metadata consistency, reference values),
  `tests/run_builtin_suite.js` (CI runner for the 248 built-in tests), `tests/check_syntax.js`.
* GitHub Actions: `ci.yml` (Python tests and lint, built-in suite in Chromium, CFF validation, link check),
  `release-checksums.yml` (release asset + SHA-256 sums).
* `requirements.txt`, `package.json` (development tooling only), `.gitignore`.
* `SECURITY.md`: reporting channel set to GitHub private vulnerability reporting.
## 6.0.0 — final review (2026-11-26)
* Report generator: the author, supervisor and institution fields are now empty and editable (no pre-filled personal data); the defence slide lists only the software author, Mykyta Uzkykh.
* Post-quantum tables checked against NIST FIPS 203 (Tables 2–3), FIPS 204 (Tables 1–2) and FIPS 205 (Table 2): all sizes correct. SLH-DSA rows now use the official parameter-set names (SHA2/SHAKE); ML-KEM columns use the FIPS 203 terms (encapsulation/decapsulation key); the “from memory” note is replaced by the sources with DOIs.
* Corrected: the comparison table called the best lattice attacks “sub-exponential” — they are exponential in the dimension (sieving ≈ 2^0.292·d classical, ≈ 2^0.265·d quantum).
* Bibliography checked against primary sources (see `docs/SOURCES_VERIFICATION.md`): DOIs added where confirmed (LLL, Apostol, Webster–Tavares, FIPS 180-4); revisers of Hardy & Wright 6th ed., series of Micciancio–Goldwasser and Apostol, editor of CRYPTO ’85 added. No entry removed; nothing unconfirmed added.
* Permanent wording “DOI of the scientific software” instead of temporary status texts.
* Fixed (export bug): BibTeX export escaped `_` inside `doi`/`url` fields (e.g. `10.1007/3-540-39799-X\_41`); these fields are now written verbatim. Other fields are escaped as before.
* No algorithm changed; tests 248/248.

## 6.0.0 — licenses (2026-11-26)
* `LICENSE`: MIT License for the original program code, © 2026 Mykyta Uzkykh.
* `LICENSE-DOCS.md`: CC BY 4.0 for the original scientific documentation and user guide, © 2026 Mykyta Uzkykh.
* `THIRD_PARTY_NOTICES.md`: three.js (MIT), Anton font (SIL OFL 1.1), development tools; their licenses and authorship are unchanged.
* `CITATION.cff`: `license: MIT`. README (EN/UK): license table. About tab: license table and full MIT text (available offline). Footer: copyright and license line. HTML: `rel="license"` and `license` in JSON-LD.
* `LICENSE_SUGGESTION.md` removed (the decision has been made).
* Bibliographic data, DOI 10.5281/zenodo.24540765 and version 6.0.0 unchanged; algorithms, functions and design unchanged.

## 6.0.0 — Zenodo metadata (2026-11-26)
* Final bibliographic metadata: *MATHCRYPT 6.0: An Interactive Computational Research Platform for Diophantine Equations, Number Theory, and Modern Cryptography*; author Uzkykh, Mykyta; version 6.0.0; 2026; Zenodo; resource type Software.
* DOI of the scientific software (Zenodo): [10.5281/zenodo.24540765](https://doi.org/10.5281/zenodo.24540765). Online platform: https://quiet-haupia-3167e1.netlify.app.
* Clickable DOI badge in the header (main page), on the Dashboard, in the new **About** tab, in the Scientific Publications Center and in the footer.
* **Cite this software** button and dialog: APA, IEEE and BibTeX with the full title, copy buttons, `.bib` download; works on `file://` too (clipboard fallback).
* Publications Center: “Fill the program fields from Zenodo” (fills only empty fields). About: full metadata table.
* HTML metadata: description, canonical URL, Open Graph, `citation_*` (Highwire), Dublin Core and schema.org JSON-LD (`SoftwareApplication`) — no publication date and no ORCID.
* `CITATION.cff`, README (EN/UK) updated. New module `source/modules/m9j.js`; mathematical algorithms, existing functions and design unchanged. Service-worker cache renamed so installed copies update.
* Tests 242 → 248.
## 6.0 Final
* Reproducibility packages (ZIP: data, CSV/JSON, parameters, seed, version, methodology, charts, SHA-256 sums, instructions); import, validation and re-run.
* Reports: large tables are split across A4 pages (header repeated), optional full data set in the appendix (≤ 3000 rows), verified with a real PDF.
* Security: whitelist SVG sanitiser (import + render), sanitised dashboard counters; resource limits for Pell, binomial, Fibonacci, LLL.
* Open-science documents (README EN/UK, CITATION.cff template, CONTRIBUTING, SECURITY, ARCHITECTURE, algorithms, user guide, reproduction guide, license suggestion).
* Tests 170 → 242.
## 6.0 Stage 3c
Dashboard, knowledge graph, defence mode 2.0, PWA.
## 6.0 Stage 3b
Advanced statistics, quantum lab, post-quantum lab.
## 6.0 Stage 3a
Advanced Diophantine laboratory, A4 report generator, publications centre, backups.
## 6.0 Stages 1–2 / 5.0
See `docs/history/`.
