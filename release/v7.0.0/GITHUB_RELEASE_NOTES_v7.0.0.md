# MATHCRYPT 7.0.0 — correctness and verification release

> **Draft — not published.** Publish only after the author's approval. Release date: PENDING.
> Version DOI: PENDING (assigned by Zenodo; until then cite the concept DOI 10.5281/zenodo.24540764).

## Why this release
Version 6.0.0 claimed a deterministic Miller–Rabin test below 3.3·10²⁴ while using 12 bases. The proven bound for 12
bases is ψ₁₂ ≈ 3.19·10²³, so the composite ψ₁₂ = 318 665 857 834 031 151 167 461 was reported prime. All 248 built-in
tests passed on that code.

## Mathematical fixes (since 6.0.0)
* **Primality:** 13 Miller–Rabin bases, deterministic below ψ₁₃; above it a strong Lucas test and an explicit
  `probable` label (`M5.primality`).
* **Factorisation:** ψ₁₂ is factored correctly; results above ψ₁₃ are labelled probable.
* **`isqrt`:** no longer overflows above 2¹⁰²⁴. **`modpow`:** rejects negative exponents and non-positive moduli.
* **Dashboard RSA:** rejects composite or equal p and q.
* **`primRoots(1)`:** returns the single root 0 of the trivial group, consistent with its count.

## Interface and deployment fixes (since 7.0.0-rc.1)
* Header shows "version 7.0.0" (the candidate showed "7.0.0-dev").
* English interface: the task generator no longer freezes the page; theory topics are selectable; the original tabs
  (Diophantine equations, RSA, primes, practice, history, history of mathematics) and remaining fragments are translated.
* Pell equation: large solutions no longer clip the y-column.
* Web version: the service-worker cache was renamed, so browsers that cached 6.0 receive 7.0.0.
* Citation metadata describe 7.0.0.
No mathematical function changed between 7.0.0-rc.1 and 7.0.0.

## Tests run on the final build (2 Dec 2026)
* Built-in suite: 257/257 in Chrome 153 and Chromium 158, online and with all network blocked, both builds; also in the
  English interface.
* Differential verification against independent Python oracles: 20 properties, 2 126 334 cases, 0 failures
  (identical to the candidate).
* Output-field checks: 33 867 cases, 0 failures. pytest: 38/38 (including new independent regression tests for
  Miller–Rabin/Lucas boundaries and all earlier defects).
* All 44 tabs: 16 configurations (2 engines × online/offline × desktop/phone × 2 builds), 0 errors.
* Reproducible build: a fresh clone rebuilds byte-identical files.

## Not verified (honest status)
* Firefox, WebKit, Safari, Edge: **not tested**. Operation with a live internet connection: **not tested**.
* Comparison with SymPy, PARI/GP and SageMath: scripts provided, **not run**.
* Lean 4 models: sources provided, **not machine-checked**.
* No independent human review.

## Files
* `MATHCRYPT_7.0.0_source.zip` — `git archive` of the release commit (no private material).
* `mathcrypt-7.0.0.html` — the application (single file; identical to `site/index.html` and `offline/mathcrypt.html`).
* `SHA256SUMS` — checksums.

## AI assistance
The code, the audits and the verification materials were prepared with AI assistants (Claude, Anthropic; ChatGPT,
OpenAI) under the author's direction. The audits are AI-assisted and are not independent human review.

Educational and research software: the cryptographic modules must not be used to protect real data.
