# MATHCRYPT 7.0.0 — Mathematical Verification & Research Release (final build prepared 2 Dec 2026; not published)

**Status:** prepared on branch `research/v7.0`, re-verified on `research/v7.0-phase2`, validated on `research/v7.0-phase3`/`-phase4`, final build on `release/v7.0.0-final` (see `GITHUB_RELEASE_NOTES_v7.0.0.md`); awaiting the author's approval. Release date and version DOI: PENDING. Do not publish before reading
`docs/research/` and `paper/`.

## Why this release
Version 6.0.0 claimed that its Miller–Rabin test was deterministic below 3.3·10²⁴ while using 12 bases, for which the
proven bound is ψ₁₂ ≈ 3.19·10²³. The composite ψ₁₂ = 318 665 857 834 031 151 167 461 was reported prime. 7.0.0
corrects this and four smaller defects, and adds an independent verification and research layer.

## Highlights
* Correct primality guarantee: 13 bases (deterministic for n < ψ₁₃), strong Lucas test above, explicit certainty.
* Independent differential verification: 20 properties, 2 126 334 cases, 0 failures.
* Verification-strategy study on real defects and mutants; complexity and SAC/BIC experiments; all raw data.
* New *Research Lab 2.0* tab.
* Phase 2 re-verification: certified non-Mersenne primes for the strong Lucas test, a pre-registered blinded
  mutation experiment, equivalent-mutant sensitivity analysis, external-tool harness and (unchecked) Lean 4 sources —
  see `docs/research/phase2/PHASE2_AUDIT_REPORT.md`.
* Phase 3: output-field regression checks (probable flag, step texts, period length), multi-browser/offline run,
  methodology audit, external and Lean check scripts — see `docs/research/phase3/PHASE3_FINAL_AUDIT_REPORT.md`.
* **Known open items before publication:** `docs/research/phase3/PUBLICATION_READINESS_CHECKLIST.md`.

## Files
* `MATHCRYPT_7.0.0_source.zip` — full source, tests, research scripts, data and documentation (git archive of the
  release commit).
* `site/index.html` — the application (single file; also `offline/mathcrypt.html`, byte-identical).
* `SHA256SUMS` — checksums.

## Citation
Until Zenodo assigns the v7.0.0 version DOI, cite the concept DOI **10.5281/zenodo.24540764** (resolves to the latest
version) or the published 6.0.0 version DOI 10.5281/zenodo.24540765. No v7.0.0 DOI exists yet; none is invented here.

## Not changed
The published 6.0.0 tag, GitHub Release and Zenodo record are untouched.
