#!/usr/bin/env python3
"""Summarise results/benchmarks/*.csv -> benchmark_summary.csv, scaling_fits.csv and figures/complexity_*.png.

Statistics: per (algorithm, bits) the median of per-trial ns/call, IQR, and a percentile-bootstrap 95% CI of the
median (2000 resamples, fixed seed). Scaling exponents: OLS fit of log2(y) on log2(bits) over bits >= 128, with a
95% CI from the t distribution. An empirical slope is *descriptive* — it is not evidence of an asymptotic bound.
"""
import csv, json, os, sys
import numpy as np
from scipy import stats
sys.path.insert(0, os.path.dirname(__file__))
import plotstyle as ps
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "results", "benchmarks"); F = os.path.join(ROOT, "figures")
rng = np.random.default_rng(20261128)
raw = list(csv.DictReader(open(os.path.join(D, "benchmark_raw_data.csv"))))
ops = list(csv.DictReader(open(os.path.join(D, "operation_counts.csv"))))
algs = list(dict.fromkeys(r["algorithm"] for r in raw))
summ, series = [], {}
for a in algs:
    for b in sorted({int(r["bits"]) for r in raw if r["algorithm"] == a}):
        t = np.array([float(r["ns_per_call"]) for r in raw if r["algorithm"] == a and int(r["bits"]) == b])
        o = np.array([float(r["ops"]) for r in ops if r["algorithm"] == a and int(r["bits"]) == b])
        bo = np.array([float(r["bitops_model"]) for r in ops if r["algorithm"] == a and int(r["bits"]) == b])
        boot = np.median(rng.choice(t, (2000, t.size)), axis=1)
        q1, q3 = np.percentile(t, [25, 75])
        row = dict(algorithm=a, bits=b, trials=t.size, median_ns=np.median(t), iqr_ns=q3 - q1,
                   ci95_low_ns=np.percentile(boot, 2.5), ci95_high_ns=np.percentile(boot, 97.5),
                   mean_ops=o.mean(), max_ops=o.max(), ops_per_bit=o.mean() / b, mean_bitops_model=bo.mean())
        summ.append(row); series.setdefault(a, []).append(row)
with open(os.path.join(D, "benchmark_summary.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(summ[0])); w.writeheader()
    for r in summ:
        w.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in r.items()})

def fit(x, y):
    x, y = np.log2(x), np.log2(y); res = stats.linregress(x, y)
    h = stats.t.ppf(.975, len(x) - 2) * res.stderr
    return res.slope, res.slope - h, res.slope + h, res.rvalue ** 2
fits = []
for a, rs in series.items():
    rs = [r for r in rs if r["bits"] >= 128]
    if len(rs) < 3: continue
    x = np.array([r["bits"] for r in rs])
    for metric, key in (("time", "median_ns"), ("operations", "mean_ops"), ("bit-cost model", "mean_bitops_model")):
        y = np.array([r[key] for r in rs])
        if (y <= 0).any(): continue
        s, lo, hi, r2 = fit(x, y)
        fits.append(dict(algorithm=a, metric=metric, bits_range=f"{x.min()}-{x.max()}", slope=round(s, 3),
                         ci95_low=round(lo, 3), ci95_high=round(hi, 3), r2=round(r2, 4)))
with open(os.path.join(D, "scaling_fits.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(fits[0])); w.writeheader(); w.writerows(fits)

ps.setup()
names = {"euclid_gcd": "Euclid gcd", "extended_euclid": "Extended Euclid", "modpow": "Modular exponentiation",
         "miller_rabin_prime": "Miller–Rabin (prime inputs)", "miller_rabin_random_odd": "Miller–Rabin (random odd)"}
def panel(key, ylabel, fname, title, yerr=False):
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for i, (a, rs) in enumerate(series.items()):
        x = [r["bits"] for r in rs]; y = [r[key] for r in rs]
        ax.plot(x, y, marker=ps.MARKERS[i], color=ps.CAT[i], label=names.get(a, a))
        if yerr:
            ax.fill_between(x, [r["ci95_low_ns"] for r in rs], [r["ci95_high_ns"] for r in rs], color=ps.CAT[i], alpha=.15, lw=0)
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_xlabel("input size (bits)"); ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", fontsize=11); ax.legend(fontsize=8)
    fig.savefig(os.path.join(F, fname)); plt.close(fig)
panel("median_ns", "median time per call (ns, log scale)", "complexity_time.png",
      "Input size vs. execution time (Node/V8, median, 95% bootstrap CI)", yerr=True)
panel("mean_ops", "mean operation count (log scale)", "complexity_operations.png",
      "Input size vs. arithmetic operations (iterations / modular multiplications)")
panel("mean_bitops_model", "estimated bit operations (schoolbook model, log scale)", "complexity_bitcost.png",
      "Input size vs. estimated bit complexity (model, not measured)")
# theory vs empirical: normalised to 128 bits
fig, ax = plt.subplots(figsize=(6.4, 4.2))
th = {"euclid_gcd": 2, "modpow": 3}
for i, a in enumerate(["euclid_gcd", "modpow"]):
    rs = [r for r in series[a] if r["bits"] >= 128]; x = np.array([r["bits"] for r in rs]); y = np.array([r["median_ns"] for r in rs])
    ax.plot(x, y / y[0], marker=ps.MARKERS[i], color=ps.CAT[i], label=f"{names[a]} — measured")
    ax.plot(x, (x / x[0]) ** th[a], ls="--", color=ps.CAT[i], lw=1.2, label=f"{names[a]} — schoolbook theory n^{th[a]}")
ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_xlabel("input size (bits)"); ax.set_ylabel("time relative to 128 bits")
ax.set_title("Theoretical vs. empirical scaling (normalised at 128 bits)", loc="left", fontsize=11); ax.legend(fontsize=8)
fig.savefig(os.path.join(F, "complexity_theory_vs_empirical.png")); plt.close(fig)
print(json.dumps(fits, indent=1))
fac = list(csv.DictReader(open(os.path.join(D, "factorization_timeouts.csv"))))
for b in sorted({int(r["bits"]) for r in fac}):
    rs = [r for r in fac if int(r["bits"]) == b]
    print(b, [r["status"] for r in rs], [r["ms"] for r in rs])
