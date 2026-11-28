# Audit report — MATHCRYPT 6.0.0 → 7.0 (Phase 1)

| | |
|---|---|
| Date | 28 November 2026 |
| Repository | https://github.com/mykytauzkykh-dotcom/MATHCRYPT |
| Audited commit | `251c74b4767d7e779a5c3d8501acf1f47ff4c038` (`main`, 2 commits after tag `v6.0.0` = `6871c67`) |
| Working branch | `research/v7.0` (local; not pushed, not merged) |
| Auditor | AI assistant (Claude), working for the author; every finding below was reproduced by running code |
| What was *not* accessible | GitHub Release asset list (API not available in this session), the Zenodo community view, the professor's original letter (only the summary in the task description), SageMath/PARI/GP/SymPy binaries (no network installs) |

## 1. Structure (as found)

A single-page browser application. `source/base.html` + 24 JavaScript modules in `source/modules/` + one CSS file are
concatenated by `source/build.py` (standard library only) into `site/index.html` (online, PWA) and
`offline/mathcrypt.html` (byte-identical). No runtime dependencies; optional CDN resources: three.js 0.150.1
(decorative, loaded **without** Subresource Integrity) and the Anton font. Arithmetic uses JavaScript `BigInt`.
Tests: a built-in suite inside the app (`M5.runTests()`), a Playwright runner, 28 pytest checks
(`tests/python`), and SciPy/NumPy reference scripts in `tests/refs/`. CI: `.github/workflows/ci.yml`
(pytest + ruff, Chromium built-in suite, CITATION.cff validation, link check) and a release-checksum workflow.

Note: the project memory and some older notes describe MATHCRYPT as Python/tkinter; the audited 6.0 code base is
JavaScript in the browser. Python is used only for build and tests.

## 2. Baseline tests (before any change)

See `BASELINE_TEST_RESULTS.md`. Summary: **248/248** built-in tests pass in Chromium 153 (7.5 s), **28/28** pytest
checks pass, all 24 modules parse. The claim "248 automated tests" is therefore accurate as a *count* and as a
*pass status*. It is not evidence of mathematical correctness: the same suite passes on code that contains the five
defects in §3 (it has a single Miller–Rabin test, on 561, 2⁶¹−1 and 2⁶⁷−1).

## 3. Findings

| ID | Level | Finding | Evidence | Action |
|---|---|---|---|---|
| M-1 | **Critical** | Miller–Rabin uses 12 bases but claims the 13-base bound 3.3·10²⁴; ψ₁₂ is reported prime | `MATHEMATICAL_ISSUES.md` | Fixed |
| M-2 | **High** | `factorBig(ψ₁₂)` returns ψ₁₂ as a certain prime factor | same | Fixed |
| M-3 | Medium | `modpow` returns 1 for negative exponents | same | Fixed |
| M-4 | Medium | `isqrt` throws for n > 2¹⁰²⁴ | same | Fixed |
| M-5 | Medium | dashboard RSA accepts composite p, q (silent wrong decryption) | same | Fixed |
| T-1 | **High** | The test suite does not test the stated guarantees (bounds, pseudoprimes, degenerate input) — 0 of 4 real defects detected by it (see `AI_VERIFICATION_STUDY.md`) | `results/verification/` | New verification layer |
| T-2 | Medium | "Independent references" in `examples/reference.py` re-implement the *same* algorithm as the app (same 12-base claim) | file | Corrected; independence discussed |
| R-1 | Medium | `MATHCRYPT_6.0_FINAL.zip` in the repo (MD5 `d04652ea…`) is not byte-identical to the Zenodo zip (MD5 `5d40567a…`); the HTML file *is* identical (MD5 `cdb47e01…`) | md5 | Documented; v7 archive will carry SHA-256 sums |
| R-2 | Low | Zenodo "is supplement to" points to the portfolio site, the README to the platform URL; the public record page showed no community when fetched (28 Nov 2026) | Zenodo page | Author to check; nothing changed |
| R-3 | Low | `main` contains 2 commits after `v6.0.0` (docs, tests, CI; 24 files) — the DOI describes the tag, not `main` | git | Documented in `CHANGELOG.md` |
| S-1 | Low | three.js from CDN without SRI; no CSP (already in `KNOWN_LIMITATIONS.md`) | `site/index.html` | Documented |
| D-1 | Low | Duplicated arithmetic implementations (m9g.js, bench.js) | code | Documented (M-6) |
| D-2 | Low | Stale root build `MATHCRYPT9.html` repeats the M-1 claim | file | Documented (M-8) |
| P-1 | Medium | Research claims are about the *platform* (features), not about questions with measurable outcomes (Recommendation 1) | README | `RESEARCH_QUESTIONS.md` |
| P-2 | Medium | Avalanche analysis = average only; no SAC matrix, no BIC (Recommendation 4) | crypto.js | Experiments added |
| P-3 | Medium | Complexity statements mix iteration counts and time (Recommendation 5) | bench.js, report.js | Separate measurements added |

## 4. Scientific claims and bibliography

* The built-in bibliography (m8b.js) cites real works (Knuth TAOCP 2; Cohen GTM 138; Hardy–Wright; FIPS 180-4;
  Lenstra–Lenstra–Lovász 1982; H. W. Lenstra, *Solving the Pell equation*, Notices AMS 2002; Apostol;
  Micciancio–Goldwasser; Webster–Tavares CRYPTO '85). In this audit only the two entries that v7 depends on were
  re-checked against their publishers' records: Webster & Tavares, *On the design of S-boxes*, CRYPTO '85, LNCS 218,
  pp. 523–534 (DOI 10.1007/3-540-39799-X_41) and the new reference Sorenson & Webster, Math. Comp. 86 (2017)
  985–1003 (DOI 10.1090/mcom/3134). The other entries were **not** re-checked; `KNOWN_LIMITATIONS.md` already says so
  and that statement stays true.
* README says the suite "compares results against … independent SciPy/NumPy references". That is true for the
  statistics tests; for number theory the references were written by the same developer (T-2).
* README correctly states that the Zenodo DOI is a software deposit, not a peer-reviewed publication. We keep that
  wording and add: acceptance into a Zenodo community is curation, not peer review; expert e-mail feedback is advice,
  not endorsement.

## 5. Licences and dependencies

MIT (code) + CC BY 4.0 (docs) are declared consistently in `LICENSE`, `LICENSE-DOCS.md`, `CITATION.cff`, README and
the Zenodo record. Third-party components are listed in `THIRD_PARTY_NOTICES.md`; we found no undeclared bundled
code. New in v7 (development only, not shipped): NumPy, SciPy, Matplotlib (BSD-3-Clause / PSF-compatible), pytest.

## 6. Release ↔ Zenodo correspondence

| Item | GitHub | Zenodo | Match |
|---|---|---|---|
| Version | tag `v6.0.0`, release "MATHCRYPT 6.0.0 — Scientific Research Release" | 6.0.0 ("6.0 Final"), 25 Nov 2026 | yes |
| Application HTML | `site/index.html` @ v6.0.0, MD5 `cdb47e0108b0677c7cf6ce16e048249e` | `MATHCRYPT 6.0.html11.html`, same MD5 | **yes** |
| Archive | `MATHCRYPT_6.0_FINAL.zip`, MD5 `d04652ea6a8da2f8ef2c20c6833eaa49` | `MATHCRYPT_6.0_FINAL12.zip`, MD5 `5d40567ae96a7db8b855e48589803390` | **no** |
| Licences | MIT + CC BY 4.0 | MIT + CC BY 4.0 | yes |

## 7. Conclusion of the audit

The arithmetic core (Euclid, Bézout, inverses, CRT, linear Diophantine equations, Pell, φ, Jacobi) behaved correctly on
more than two million independently checked cases. The serious problems were (a) one false mathematical guarantee
(M-1) and its consequences, (b) unvalidated edge inputs, and (c) a test suite that confirmed examples instead of
testing guarantees. v7.0 fixes (a) and (b) and adds an independent verification layer for (c).
