# Mathematical issues found in MATHCRYPT 6.0.0

Audit date: 28 November 2026. Audited commit: `251c74b4767d7e779a5c3d8501acf1f47ff4c038` (branch `main`;
tag `v6.0.0` = `6871c67`, whose `site/index.html` is byte-identical to the Zenodo file, MD5 `cdb47e01…`).
Fixes live on branch `research/v7.0`. Every issue below was reproduced by running the shipped code
(`verification/differential.py --src <v6 modules>`), not inferred from reading.

Severity scale: **Critical** – a stated mathematical guarantee is false; **High** – wrong result for valid input
reachable from the UI; **Medium** – wrong/unsafe behaviour for invalid or extreme input; **Low** – inconsistency,
labelling or documentation.

| ID | Severity | Component | Status in v7.0 |
|---|---|---|---|
| M-1 | Critical | `isPrime` (core.js): Miller–Rabin base set vs. claimed deterministic bound | Fixed |
| M-2 | High | `factorBig` (m6.js): composite reported as a certain prime factor | Fixed (consequence of M-1 + constant) |
| M-3 | Medium | `modpow` (core.js): negative exponent / non-positive modulus | Fixed |
| M-4 | Medium | `isqrt` (core.js): overflow for n > 2¹⁰²⁴ | Fixed |
| M-5 | Medium | dashboard RSA `rsaCalc` (m9g.js): composite p, q accepted | Fixed |
| M-6 | Low | duplicated arithmetic (`modpowB`, `xg` in m9g.js; `mpow` in bench.js) | Documented |
| M-7 | Low | `factor` (core.js): stops trial division at 10⁷ and returns the cofactor unlabelled | Documented |
| M-8 | Low | stale build `MATHCRYPT9.html` at repo root repeats the M-1 claim | Documented (not modified: historical file) |
| V-1 | — | Specification error in *our own* first verification check (not a code defect) | Corrected, see below |

---

## M-1 (Critical) — Miller–Rabin bases do not match the claimed deterministic bound

**Code (v6.0.0).** `SP=[2n,3n,5n,7n,11n,13n,17n,19n,23n,29n,31n,37n]` — the first **12** prime bases.
**Claim (UI, terminal, benchmark note, `examples/reference.py`).** "Miller–Rabin (deterministic below 3.3·10²⁴)".

**Mathematics.** Let ψₘ be the smallest odd composite that is a strong pseudoprime to all of the first m prime
bases (OEIS A014233). Sorenson and Webster (Math. Comp. 86 (2017) 985–1003, Theorem 1.1) computed

* ψ₁₂ = 318 665 857 834 031 151 167 461 ≈ 3.19·10²³,
* ψ₁₃ = 3 317 044 064 679 887 385 961 981 ≈ 3.32·10²⁴.

So the 12 bases 2…37 are correct only for n < ψ₁₂. The bound 3.3·10²⁴ is the bound for the **13** bases 2…41.
The number of bases alone never justifies a bound: the bound belongs to a specific base *set*.

**Reproduction.** `isPrime(318665857834031151167461n)` returned `true` in v6.0.0.
Independent check (`verification/differential.py`): ψ₁₂ = 399 165 290 221 · 798 330 580 441; it passes all 12 bases
and fails base 41. ψ₁₃ = 1 287 836 182 261 · 2 575 672 364 521 passes all 13 bases.

**Fix (v7.0).** 13 bases ⇒ deterministic for n < ψ₁₃. For n ≥ ψ₁₃ no proof is claimed: the 13 rounds are combined with
a strong Lucas test (Selfridge parameters; Baillie & Wagstaff 1980), which rejects ψ₁₃, and the result is labelled
`certainty: 'probable'` by the new `M5.primality(n)`. A *composite* verdict is always certain (an explicit witness).
Note: adding base 41 alone would not have been enough above ψ₁₃, because ψ₁₃ itself passes all 13 bases.

**Verification.** All of: sieve agreement for every −5 ≤ n ≤ 2·10⁶; 73 strong base-2 pseudoprimes and 55 Carmichael
numbers ≤ 2·10⁶ rejected; ψ₁…ψ₁₃ rejected; 20 000 random odd n < 2⁶⁴ agree with an independent deterministic test
that uses a *different* base set (Sinclair's seven bases); Mersenne primes up to 2¹²⁷⁹−1 accepted. The new strong
Lucas test agrees on every odd n < 30 000 with a Python oracle that uses the plain linear recurrence (a different
algorithm from the JavaScript binary ladder); the oracle finds exactly the strong Lucas pseudoprimes 5459, 5777,
10877, 16109, 18971, 22499, 24569, 25199, which matches the start of OEIS A217255.

## M-2 (High) — `factorBig` reports a composite as a certain prime

`factorBig(ψ₁₂)` returned `{list: [[ψ₁₂, 1]], complete: true, probable: false}` — a wrong factorisation presented
as complete and certain. Causes: M-1, plus a hard-coded threshold `LIM = 3.3·10²⁴` for the "probable" flag that was
neither ψ₁₂ nor ψ₁₃. v7.0: threshold = `M5.PSI13`, comparison `≥`. Now `factorBig(ψ₁₂) = 399165290221 · 798330580441`.

## M-3 (Medium) — `modpow` with negative exponent or non-positive modulus

v6.0.0: `modpow(3n, -1n, 7n)` returned `1n` (the loop `while (e > 0n)` is skipped) — a silent wrong value instead of
the inverse 5 or an error; `m ≤ 0` led to a division error or a meaningless result. v7.0 throws `RangeError` for
`e < 0` (use `modinv`) and `m ≤ 0`. No caller in the UI relied on the old behaviour (all 248 built-in tests still pass).

## M-4 (Medium) — `isqrt` overflows above 2¹⁰²⁴

The Newton iteration was seeded with `BigInt(Math.floor(Math.sqrt(Number(n))))`; for n ≥ 2¹⁰²⁴, `Number(n)` is
`Infinity` and `BigInt(Infinity)` throws. 86 of 358 differential cases failed (all with n > 2¹⁰²⁴). v7.0 seeds from
the bit length (2^⌈bitlen/2⌉ ≥ √n, so Newton converges from above). v6.0 never called `isqrt` from `isPrime`; the v7
strong Lucas step does, which is how the defect surfaced (on 2¹²⁷⁹−1).

## M-5 (Medium) — dashboard RSA accepts composite p, q

`rsaCalc` in m9g.js (a second RSA implementation used by the dashboard widget) checked only 2 ≤ p, q ≤ 10¹².
With composite p it computed φ = (p−1)(q−1), which is not φ(n): for p = 15, q = 7, e = 5 the round trip
11 → 86 → 11 happened to succeed, but for p = 21, q = 11, e = 7 the message 100 decrypted to 67, and for p = 9,
q = 25 the message 13 decrypted to 193 — with no error shown. v7.0 rejects non-prime or equal p, q, as the main
RSA module already did.

## M-6 … M-8 (Low)

* **M-6 Duplicated arithmetic.** `m9g.js` re-implements `modpow`/`xgcd` (`modpowB`, `xg`), `bench.js` has `mpow`,
  `mrWith`. Duplicates are not independent references (same author/assistant, same algorithm) and can drift
  (M-5 existed only in one copy). Kept for now (the benchmark copies must count operations); documented.
* **M-7 `factor` in core.js** stops trial division at d < 10⁷ and appends the remaining cofactor without a flag.
  Only used for p − 1 with p ≤ 2⁴⁰ (so √(p−1) < 10⁷ and the result is exact). Documented as a precondition.
* **M-8 `MATHCRYPT9.html`** (repo root) is an older build that is not produced by `source/build.py` and still shows
  "12 bases / 3.3·10²⁴". It is not the deposited file; left unchanged as a historical artefact and flagged here.

## V-1 — specification error in our own verification (not a code defect)

The first version of the certainty check in `verification/differential.py` expected `certainty = 'probable'` for the
composite ψ₁₃ + 2. That expectation was wrong: a Miller–Rabin witness proves compositeness, so composite verdicts are
always certain. The check was corrected to test prime verdicts only (git history of `verification/differential.py`).
This is recorded because the study in `AI_VERIFICATION_STUDY.md` treats errors in *oracles and specifications* as a
real source of false alarms.

## Algorithms audited with no defect found

Euclid / extended Euclid (incl. zero and negative inputs, coefficient bound |x| ≤ |b|/g), modular inverse,
linear Diophantine solver (solvability ⇔ g | c; minimal step b/g, −a/g; a = b = 0), CRT (non-coprime moduli,
inconsistency detection, x ∈ [0, lcm)), Pell (fundamental solution minimality by brute force for y < 10⁵; perfect
squares rejected), Euler φ, Jacobi symbol, Carmichael λ — see `MATHEMATICAL_VERIFICATION.md` for the evidence.
"No defect found" means "no failure on the tested inputs", not a proof of correctness.
