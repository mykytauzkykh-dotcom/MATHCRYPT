# MATHCRYPT 7.0.0 — correctness and verification release

> **Status: release candidate 7.0.0-rc.1 — not released.** Publish these notes only after the author's approval.
> Before tagging the final release, re-read `docs/research/phase4/REMAINING_BLOCKERS.md`.

## Why this release
Version 6.0.0 claimed a deterministic Miller–Rabin test below 3.3·10²⁴ while using 12 bases. The proven bound for 12
bases is ψ₁₂ ≈ 3.19·10²³, so the composite ψ₁₂ = 318 665 857 834 031 151 167 461 was reported prime. All 248 built-in
tests passed on that code.

## Fixes
* **Primality:** 13 Miller–Rabin bases, deterministic below ψ₁₃; above it, a strong Lucas test and an explicit
  `probable` label (`M5.primality`).
* **Factorisation:** factors above ψ₁₃ are labelled probable.
* **`isqrt`:** no longer overflows above 2¹⁰²⁴.
* **`modpow`:** validates its exponent and modulus.
* **Dashboard RSA:** rejects composite or equal p and q.
* **`primRoots(1)`:** now returns the single root 0 of the trivial group, consistent with its count.

## Verification materials (development only; not in the app file)
* Differential verification against implementation-independent oracles: 2 126 334 cases, 0 failures.
* A study of verification strategies on the real defects and on seeded mutants, including a hash-committed,
  procedurally blinded experiment.
* Output-field checks (33 867 cases); certified test primes; complexity and SAC/BIC experiments; all raw data.
* Browser suite: 257/257 in Chrome 153 and Chromium 158, online and offline.

## Not yet verified (honest status)
* Comparison with SymPy, PARI/GP and SageMath: scripts provided, **not yet run**.
* Lean 4 proofs of models: sources provided, **not machine-checked**.
* Firefox, WebKit/Safari, Edge, and operation with the online CDN resources: **not tested**.

## Files
* `MATHCRYPT_7.0.0_source.zip` — `git archive` of the release commit (no private material).
* `site/index.html` — the application (single file; byte-identical to `offline/mathcrypt.html`).
* `SHA256SUMS` — checksums.

## Citation
Until Zenodo assigns the 7.0.0 version DOI, cite the concept DOI 10.5281/zenodo.24540764 or the 6.0.0 version DOI
10.5281/zenodo.24540765.

## AI assistance
The code, the audit and the verification materials were prepared with AI assistants under the author's direction.
The audits are AI-assisted and are not independent human review.
