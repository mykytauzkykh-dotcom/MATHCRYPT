# Comparison methodology

## Functional comparison
Each capability is marked from the **official documentation or source code** of each system (sources listed in
`PLATFORM_COMPARISON.md`), accessed 28 Nov 2026. We did not run SageMath, PARI/GP, CrypTool or SymPy; marks for them
mean "documented", not "verified by us". MATHCRYPT entries are verified by running the code.

## Performance comparison (rules)
1. **Same inputs.** `benchmarks/compare_cpython.py` generates the inputs once (seed 20261128) and stores them in
   `results/benchmarks/comparison_inputs.json`; every system must read that file.
2. **Comparable algorithms.** Only operations with the same mathematical result are compared (gcd; modular
   exponentiation). Results are cross-checked between systems before timing (`results_agree` column).
3. **Fixed versions.** The CSV records the exact runtime versions.
4. **Same protocol.** Batches > 2 ms, 3 warm-up trials, 21 timed trials, median ns/call and quartiles.
5. **No extrapolation.** A system that was not run gets no number.

## Extending to PARI/GP and SageMath (to be done on a machine where they are installed)
PARI/GP (gp ≥ 2.17): read the JSON with any JSON-to-GP converter or the small Python helper below, then time
`gcd(a, b)` and `Mod(b, m)^e` with `gettime()` over the same batches. SageMath: `gcd(a, b)` and `power_mod(b, e, m)`
inside `timeit` on the same lists. Record the version (`version()` in GP, `version()` in Sage) in the CSV.

```python
import json; I = json.load(open("results/benchmarks/comparison_inputs.json"))
pairs = [[int(x) for x in t] for t in I["gcd"]["1024"]]   # same for "modpow"
```

Until that is done, the performance comparison covers only MATHCRYPT vs CPython, and it is reported as such.
