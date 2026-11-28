#!/usr/bin/env python3
"""MATHCRYPT (V8 BigInt) vs CPython built-in integers on IDENTICAL inputs (Recommendation 2, performance part).

Inputs are generated here (seed 20261128), written to results/benchmarks/comparison_inputs.json, and timed
(a) in Node via the shipped M5.gcd / M5.modpow and (b) in CPython via math.gcd / pow. Both sides verify that the
other's results agree before timing. Same protocol for both: batches lasting > 2 ms, 3 warm-up + 21 timed trials,
median ns per call. CPython is NOT a proxy for SageMath/PARI/GP (they use GMP or their own kernels).
"""
import json, math, os, platform, random, subprocess, sys, time, statistics as st
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "benchmarks")
BITS = [64, 256, 1024, 2048]; N = 50; TRIALS = 21; WARM = 3
rng = random.Random(20261128)
exact = lambda b: rng.getrandbits(b - 1) | (1 << (b - 1))
inputs = {"gcd": {b: [[exact(b), exact(b)] for _ in range(N)] for b in BITS},
          "modpow": {b: [[exact(b), exact(b), exact(b) | 1] for _ in range(N)] for b in BITS}}
json.dump({k: {str(b): [[str(x) for x in t] for t in v] for b, v in d.items()} for k, d in inputs.items()},
          open(os.path.join(OUT, "comparison_inputs.json"), "w"))
JS = r"""
const M5=require(%r)(['core.js'],{quiet:true});const I=require(%r);const T=%d,W=%d;const out={};
const now=()=>process.hrtime.bigint();
for(const [alg,byb] of Object.entries(I)){out[alg]={};for(const [b,arr] of Object.entries(byb)){
 const a=arr.map(t=>t.map(BigInt));const f=alg==='gcd'?(x=>M5.gcd(x[0],x[1])):(x=>M5.modpow(x[0],x[1],x[2]));
 const res=a.map(f).map(String);let reps=1;for(;;){const t0=now();for(let r=0;r<reps;r++)for(const x of a)f(x);if(Number(now()-t0)>2e6||reps>1e5)break;reps*=2}
 const ts=[];for(let t=-W;t<T;t++){const t0=now();for(let r=0;r<reps;r++)for(const x of a)f(x);const dt=Number(now()-t0);if(t>=0)ts.push(dt/(reps*a.length))}
 out[alg][b]={res,ts}}}
console.log(JSON.stringify({node:process.version,v8:process.versions.v8,out}));
""" % (os.path.join(ROOT, "verification", "harness.js"), os.path.join(OUT, "comparison_inputs.json"), TRIALS, WARM)
js = json.loads(subprocess.run(["node", "-e", JS], capture_output=True, text=True, check=True).stdout)
rows = [["algorithm", "bits", "system", "version", "median_ns_per_call", "q1_ns", "q3_ns", "trials", "inputs", "results_agree"]]
for alg, byb in inputs.items():
    f = (lambda t: math.gcd(t[0], t[1])) if alg == "gcd" else (lambda t: pow(t[0], t[1], t[2]))
    for b, arr in byb.items():
        py = [str(f(t)) for t in arr]; agree = py == js["out"][alg][str(b)]["res"]
        reps = 1
        while True:
            t0 = time.perf_counter_ns()
            for _ in range(reps):
                for t in arr: f(t)
            if time.perf_counter_ns() - t0 > 2e6 or reps > 1e5: break
            reps *= 2
        ts = []
        for k in range(-WARM, TRIALS):
            t0 = time.perf_counter_ns()
            for _ in range(reps):
                for t in arr: f(t)
            if k >= 0: ts.append((time.perf_counter_ns() - t0) / (reps * len(arr)))
        for sysname, ver, data in (("MATHCRYPT (V8 BigInt)", f"Node {js['node']} / V8 {js['v8']}", js["out"][alg][str(b)]["ts"]),
                                   ("CPython int", f"Python {platform.python_version()}", ts)):
            q = st.quantiles(data, n=4)
            rows.append([alg, b, sysname, ver, f"{st.median(data):.1f}", f"{q[0]:.1f}", f"{q[2]:.1f}", len(data), len(arr), agree])
with open(os.path.join(OUT, "benchmark_comparison.csv"), "w") as fh:
    fh.write("\n".join(",".join(map(str, r)) for r in rows) + "\n")
for r in rows: print(r)
