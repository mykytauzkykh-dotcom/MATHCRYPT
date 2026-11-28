# Bit Independence Criterion experiments (Recommendation 4)

Script: `experiments/sac_bic.py`. Data: `results/sac_bic/bic_results.csv` (per function and N),
`bic_significant_pairs.csv` (every pair rejected after Holm correction, with i, j, k, k − j, φ and adjusted p).
Functions, sampling and seed: as in `SAC_EXPERIMENTS.md`.

## Definition and statistic

For each input bit i and each pair of output bits j < k, BIC asks whether the avalanche variables
A(i, j, ·) and A(i, k, ·) are independent. For two binary variables the Pearson correlation is the φ coefficient

    φ = (N·n₁₁ − n_j·n_k) / √( n_j (N − n_j) · n_k (N − n_k) )

where n_j, n_k count how often each output bit changed and n₁₁ how often both changed. Under independence
z = φ√N is approximately standard normal. Holm (FWER) and Benjamini–Hochberg (FDR) corrections are applied over all
n·m(m − 1)/2 pairs (15 872 for 32-bit functions, 2 088 960 for SHA-256). If a column is constant (p = 0 or 1), φ is
undefined; such pairs are counted (`constant_columns`) and not tested. Pairwise φ = 0 does not imply full
independence; BIC as used here is the pairwise criterion.

**BIC is not the average avalanche effect.** A function can change exactly half of its output bits on average while
the changes of specific bits are perfectly coupled — this is exactly what we observe below.

## Results

| Function | N | pairs | mean \|φ\| | max \|φ\| | raw p < 0.05 (expected by chance) | Holm | BH |
|---|---|---|---|---|---|---|---|
| mulberry32 (MATHCRYPT `M5.rng`) | 1 000 | 15 872 | 0.0270 | **1.000** | 849 (793.6) | **27** | 31 |
| | 10 000 | 15 872 | 0.0096 | **1.000** | 837 (793.6) | **29** | 31 |
| | 100 000 | 15 872 | 0.0042 | **1.000** | 807 (793.6) | **31** | 37 |
| SHA-256 (64-bit inputs) | 1 000 | 2 088 960 | 0.0253 | 0.173 | 105 500 (104 448) | 0 | 0 |
| | 10 000 | 2 088 960 | 0.0080 | 0.050 | 104 261 (104 448) | 0 | 0 |
| | 100 000 | 2 088 960 | 0.0025 | 0.017 | 104 355 (104 448) | 0 | 0 |
| negative control | 100 000 | 15 872 | 0.0288 | 0.694 | 2 635 | 2 142 | 2 398 |
| AES S-box (exact, all 256 inputs) | 256 | 224 | 0.0522 | 0.134 | — | — | — |

* **SHA-256 satisfies pairwise BIC** within sampling error at every N: raw rejections equal the chance level, the
  maximum |φ| shrinks ∝ 1/√N, and nothing survives correction.
* **MATHCRYPT's mulberry32 fails BIC.** At N = 100 000 all **31** Holm-significant pairs have **k − j = 14**;
  21 of them have |φ| > 0.99 (exactly ±1 for many), 4 have |φ| ≈ 0.90, and 4 are small but significant
  (0.02–0.14). They occur for flips of the *high* input bits (i = 26 … 31 account for 21 of the 31 pairs), e.g.
  (i = 31, j = 4, k = 18): φ = +1.
* **Explanation.** mulberry32's final step is `out = t ^ (t >>> 14)`, so output bit j = t_j ⊕ t_{j+14}. When a flip of
  a high input bit changes only a narrow band of high bits of t, the changes of output bits j and j + 14 are forced
  to coincide (or to be complementary). This is a structural property, which is why it is already detected at
  N = 1 000 and does not grow with N.
* **Negative control** fails massively (and 544 pairs involve constant columns, because output bit j cannot depend
  on input bits above j).
* **AES S-box**: exact pairwise |φ| ≤ 0.134 (mean 0.052). Reported as exact properties, without a test.

## Interpretation and limits

The mulberry32 finding is a statement about a **non-cryptographic** pseudo-random generator that MATHCRYPT uses to make
experiments reproducible. It is not a security vulnerability of MATHCRYPT and should not be described as one. It is
relevant to experiment design: two output bits of the generator are not independent for related seeds; MATHCRYPT
draws whole 32-bit outputs from a sequence, not single bits from related seeds, so its experiments are not directly
affected — but this has not been tested separately.

Passing BIC (SHA-256) is consistent with good diffusion; it is **not** a proof of security.

## Reproduce
`python3 experiments/sac_bic.py`; in the app: *Research Lab 2.0 → BIC Analysis* (live, N ≤ 20 000; mulberry32 pairs
at k − j = 14 appear at N = 3 000).
