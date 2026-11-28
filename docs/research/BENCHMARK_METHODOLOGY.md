# Benchmark methodology

Script: `benchmarks/complexity.js` (measurement) → `scripts/analyze_complexity.py` (statistics, figures).
Command: `node benchmarks/complexity.js && python3 scripts/analyze_complexity.py` (≈ 2 min + 5 s on the reference
machine). `--quick` gives a smoke run in ≈ 3 s.

## What is timed
The **shipped** functions `M5.gcd`, `M5.xgcd`, `M5.modpow`, `M5.isPrime`, `M5.factorBig`, loaded from
`source/modules/` by `verification/harness.js`. Nothing is rendered; the timed loop contains only calls and a
1-bit XOR into a sink (prevents dead-code elimination). UI rendering time is therefore excluded by construction.

## What is counted
Operation counts come from **instrumented copies** in the same script (`gcdCount`, `xgcdCount`, `modpowCount`,
`mrCount`). For every input the copy's result is compared with the shipped function's result; the run aborts on any
difference, so the counts describe the same computation. Counters never run inside the timed loop.

## Inputs
* Bit lengths 8, 16, 32, 64, 128, 256, 512, 1024, 2048; each input has *exactly* the stated bit length.
* PRNG: mulberry32 (the generator used by MATHCRYPT), seed `20261128 ^ (bits·7919) ^ (len(name)·104729)`.
* gcd/xgcd: two random n-bit integers; modpow: random base, exponent, odd modulus, all n-bit;
  Miller–Rabin: random n-bit primes (worst case: every round runs) and random odd n-bit integers.
* Inputs per size: 100 (≤ 256 bits), 50 (512), 20 (1024), 10 (2048).

## Repetition and statistics
* Calls per trial are doubled until one trial takes > 2 ms (timer resolution: `process.hrtime.bigint`, 1 ns).
* 3 warm-up trials discarded (JIT); then 31 trials (≤ 512 bits) or 11 trials (≥ 1024 bits).
* Reported: median ns/call, IQR, percentile-bootstrap 95 % CI of the median (2 000 resamples, NumPy PCG64 seed
  20261128). Scaling: OLS of log₂(median) on log₂(bits), 128–2048 bits, t-based 95 % CI of the slope.

## Factorisation
Balanced semiprimes p·q (|p| = ⌊bits/2⌋) at 16 … 80 bits, 5 per size, each run in a `worker_thread` that is
**terminated after 10 s**; timeouts would be recorded as `timeout` (none occurred), and `factorBig`'s own
`complete:false` is recorded as `incomplete`.

## Environment capture
`results/benchmarks/environment.json`: date, Node and V8 versions, OS, CPU model, logical CPUs, memory, seed, sizes,
trials. The run used in the documents: 28 Nov 2026, Node v22.23.5 / V8 12.4.254.21, Intel Xeon 2.10 GHz, 2 vCPU.

## Known sources of error
Shared virtual CPUs (noise; visible as wider IQRs at ≥ 1024 bits); garbage-collection pauses (mitigated by medians);
V8 version changes can alter constants and crossover points. Comparisons across machines should use the operation
counts, which are machine-independent, rather than times.
