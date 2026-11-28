# Strict Avalanche Criterion experiments (Recommendation 4)

Script: `experiments/sac_bic.py` (seed 20261128, NumPy PCG64). Data: `results/sac_bic/avalanche_results.csv`,
`sac_summary.csv`, `sac_matrix.csv` (every p(i, j) with count and Wilson CI for N = 100 000 and the exhaustive case),
`environment.json`. Figures: `figures/sac_heatmaps.png`, `figures/sac_deviation_distribution.png`.

## Definitions (Webster & Tavares, CRYPTO '85, LNCS 218, pp. 523–534)

For F: {0,1}ⁿ → {0,1}ᵐ and e_i the unit vector of input bit i:

    A(i, j, x) = F_j(x) ⊕ F_j(x ⊕ e_i)
    SAC estimate        p(i, j) = mean over x of A(i, j, x)            ideal: 0.5 for every (i, j)
    Average avalanche          = mean over i, j, x of A(i, j, x)        one number

The average avalanche can be 0.5 while individual p(i, j) are far from 0.5 — the average is **not** SAC.

## Functions and why SAC is meaningful for them

| Function | n → m | Role | Why it is a valid SAC target |
|---|---|---|---|
| `mulberry32` output (MATHCRYPT `M5.rng`, core.js) | 32 → 32 | **the project's own** mixing function (first output as a function of the seed) | a bit-mixing function; diffusion is its purpose. Python port verified bit-exact against the shipped JS for 6 seeds |
| SHA-256 on 64-bit inputs | 64 → 256 | positive control; the Hash Lab uses the browser's SHA-256 | cryptographic hash; SAC expected to hold |
| AES S-box (FIPS-197) | 8 → 8 | canonical S-box; **exhaustive** (all 256 inputs) | the setting in which SAC was defined |
| x · 2654435761 mod 2³² | 32 → 32 | **negative control** | output bit j depends only on input bits ≤ j, so p(i, j) = 0 for i > j by construction |

**Not applicable (with justification).** Textbook RSA: its input domain is ℤₙ, not bit strings, and its output on
nearby inputs is deliberately structured (multiplicative: (m₁m₂)ᵉ = m₁ᵉm₂ᵉ); SAC says nothing about its security,
which rests on factoring. Classical ciphers (Caesar, Vigenère, affine, Atbash): they act character-wise, so a 1-bit
input change affects one output character by design; SAC "failure" is a definition, not a finding.

## Results

Sample sizes N = 1 000, 10 000, 100 000 (independent random inputs); AES exhaustive. "Rejected" = cells where
H₀: p = 0.5 is rejected at α = 0.05 after Holm (family-wise) correction; raw counts are shown for comparison with the
number expected by chance (5 % of cells).

| Function | N | average avalanche | mean \|p − ½\| | max \|p − ½\| | cells | raw rejections (expected by chance) | Holm rejections |
|---|---|---|---|---|---|---|---|
| mulberry32 (MATHCRYPT) | 1 000 | 0.5001 | 0.0130 | 0.0590 | 1 024 | 52 (51.2) | **0** |
| | 10 000 | 0.4995 | 0.0040 | 0.0200 | 1 024 | 48 (51.2) | **0** |
| | 100 000 | 0.5000 | 0.0013 | 0.0051 | 1 024 | 50 (51.2) | **0** |
| SHA-256 | 1 000 | 0.5001 | 0.0126 | 0.0720 | 16 384 | 804 (819.2) | **0** |
| | 10 000 | 0.5000 | 0.0040 | 0.0210 | 16 384 | 770 (819.2) | **0** |
| | 100 000 | 0.5000 | 0.0013 | 0.0059 | 16 384 | 867 (819.2) | **0** |
| negative control | 1 000 | 0.2703 | 0.3764 | 0.5000 | 1 024 | 968 | **939** |
| | 100 000 | 0.2705 | 0.3750 | 0.5000 | 1 024 | 999 | **994** |
| AES S-box (exact) | all 256 | 0.5049 | 0.0264 | 0.0625 | 64 | — (exact values) | — |

Interpretation:
* **mulberry32 and SHA-256 satisfy SAC within sampling error.** Raw rejections match the chance level and the maximum
  deviation shrinks roughly as 1/√N (0.059 → 0.020 → 0.005 for mulberry32), as expected under H₀.
* **The negative control fails clearly** (994 of 1 024 cells after Holm correction): the method detects poor diffusion.
* **AES S-box**: exact SAC values deviate from ½ by at most 1/16 (0.0625). This is an exact property of this S-box,
  not a sampling effect. The S-box was designed against differential and linear cryptanalysis, not to meet SAC
  exactly; we report the numbers without judging the S-box from them.
* **A pass is not a proof of security.** SHA-256's security is not established by SAC, and mulberry32 — which passes
  SAC — is not a cryptographic generator (see BIC).

## Multiple comparisons

With 16 384 cells, about 819 raw p < 0.05 are expected even if SAC holds exactly; a naïve reading would "find" 800
failures in SHA-256. Holm controls the probability of *any* false rejection; Benjamini–Hochberg (also in
`sac_summary.csv`) controls the expected share of false rejections; both give 0 for SHA-256 and mulberry32.

## Reproduce

`python3 experiments/sac_bic.py` (≈ 1 min on 2 vCPU); `--quick` for N ≤ 10 000.
