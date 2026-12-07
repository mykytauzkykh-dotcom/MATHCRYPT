> **SUPERSEDED (7 Dec 2026).** Written for the release candidate (Phases 2–4); kept only as a record. For the final
> 7.0.0 release use `ZENODO_METADATA_FINAL.json` (field `metadata.description`). Where the two differ, the newer file applies.

# Zenodo description — MATHCRYPT 7.0.0 (text for the "Description" field)

MATHCRYPT 7.0.0 is a bilingual (Ukrainian/English) browser-based educational and research platform for Diophantine
equations, number theory and cryptography. It is distributed as a single offline-capable HTML file, together with its
verification and research materials.

**Corrections relative to 6.0.0.**
* Version 6.0.0 used 12 Miller–Rabin bases but claimed the deterministic bound that is known only for 13 bases, so the
  composite ψ₁₂ = 318665857834031151167461 was reported prime.
* Version 7.0.0 uses 13 bases (deterministic below ψ₁₃) and a strong Lucas test above, with an explicit certainty
  label.
* It also fixes five smaller defects: factorisation certainty, `isqrt` overflow above 2¹⁰²⁴, `modpow` validation, an
  RSA input check, and `primRoots(1)`.

**Included verification materials.**
* Differential verification against implementation-independent oracles (2,126,334 cases).
* A comparison of seven verification strategies on real defects and seeded mutants, including a hash-committed,
  procedurally blinded mutation experiment.
* Output-field checks, certified test primes, complexity and SAC/BIC experiments, raw data and reproducibility
  guides.

**Status of external and formal checks at deposit.** [Choose one before upload.]
* (a) The comparison scripts for SymPy, PARI/GP and SageMath and the Lean 4 sources are included but were not
  executed or machine-checked; see REMAINING_BLOCKERS.md.
* (b) [results of the author's runs].

**AI assistance.** The software and the verification materials were developed with the help of AI assistants under
the author's direction. The audits are AI-assisted and are not independent human review.

Educational and research software: the cryptographic modules are not intended for production security.
