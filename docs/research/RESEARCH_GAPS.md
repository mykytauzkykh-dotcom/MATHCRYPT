# Research gaps (status after the v7.0 work)

| # | Gap in 6.0.0 | Expert recommendation | What v7.0 did | Still open |
|---|---|---|---|---|
| G1 | Broad platform description, no specific research question | 1 | Two RQs with hypotheses, variables, controls, criteria (`RESEARCH_QUESTIONS.md`) | Novelty not established beyond a case study; literature search not systematic |
| G2 | No comparison with established systems | 2 | Functional comparison from documentation; MATHCRYPT vs CPython on identical inputs | SageMath / PARI/GP / SymPy not run (no installs possible here); commands prepared |
| G3 | Primality guarantee not tied to a source | 3 | Bound tied to Sorenson–Webster; 13 bases; strong Lucas above ψ₁₃; certainty labels | No primality certificates (ECPP/APR-CL) above ψ₁₃ |
| G4 | Avalanche = one average | 4 | SAC matrices, BIC, multiple-comparison control, negative control, exhaustive S-box | Higher-order criteria (e.g. nonlinearity, differential uniformity) not implemented |
| G5 | Complexity mixed with time | 5 | Four quantities measured/modelled separately with raw data | One machine; worst-case inputs not timed |
| G6 | Reproducibility at app level only | 6 | Seeds, versions, raw data, scripts, SHA-256 manifest, CI | Release and Zenodo version pending author approval |
| G7 | No evidence about verification of AI-assisted code | 7 | Controlled study with real defects, mutants, control | Blind manual-review arm; second code base; formal verification arm |
| G8 | "Independent" references not independent | 3, 7 | Python oracles with different algorithms; independence discussed per oracle | PARI/GP as an external oracle |
| G9 | Duplicate implementations (m9g.js, bench.js) | — | Bug fixed in the duplicate; documented | Consolidate onto core functions (needs UI regression testing) |
