#!/usr/bin/env python3
"""Strict Avalanche Criterion (SAC) and Bit Independence Criterion (BIC) experiments (Recommendation 4).

Definitions (Webster & Tavares, CRYPTO '85, doi:10.1007/3-540-39799-X_41). For F: {0,1}^n -> {0,1}^m,
    A(i,j,x) = F_j(x) XOR F_j(x XOR e_i)
SAC estimate      p(i,j) = mean_x A(i,j,x)            (ideal 0.5 for every i, j)
Average avalanche       = mean_{i,j,x} A(i,j,x)       (a single number; NOT a substitute for SAC/BIC)
BIC (pairwise)    phi_i(j,k) = Pearson correlation of the binary variables A(i,j,.) and A(i,k,.)  (ideal 0)

Inference (sampled inputs, x i.i.d. uniform): per-cell exact two-sided binomial test of p=0.5, Wilson 95% CI;
BIC: z = phi*sqrt(N) (approx. N(0,1) under independence). Multiple comparisons: Holm (FWER) and
Benjamini-Hochberg (FDR), alpha = 0.05. Exhaustive cases (AES S-box) are exact values, not inferences.
A function that passes SAC/BIC is NOT thereby secure; these are necessary-type diffusion diagnostics only.

Usage: python3 experiments/sac_bic.py [--quick]
"""
import argparse, csv, hashlib, json, os, subprocess, sys, time
import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "sac_bic"); FIG = os.path.join(ROOT, "figures")
SEED = 20261128
U32 = np.uint64(0xFFFFFFFF)


# ---------------- functions under test ----------------
def imul(a, b):
    return (a.astype(np.uint64) * b.astype(np.uint64)) & U32

def mulberry32_first(seed):
    """First output of MATHCRYPT's M5.rng(seed) (source/modules/core.js) as a 32-bit integer, vectorised."""
    a = (seed.astype(np.uint64) + np.uint64(0x6D2B79F5)) & U32
    t = a
    t = imul(t ^ (t >> np.uint64(15)), t | np.uint64(1))
    t = t ^ ((t + imul(t ^ (t >> np.uint64(7)), t | np.uint64(61))) & U32)
    return (t ^ (t >> np.uint64(14))) & U32

def knuth_mult(x):
    """Negative control: multiplicative hashing x*2654435761 mod 2^32. Output bit j depends only on input bits <= j."""
    return (x.astype(np.uint64) * np.uint64(2654435761)) & U32

def sha256_64(x):
    """SHA-256 of the 8-byte big-endian encoding of x (hashlib; the Hash Lab uses the browser's Web Crypto SHA-256)."""
    out = np.empty((x.size, 32), dtype=np.uint8)
    for k, v in enumerate(x.tolist()):
        out[k] = np.frombuffer(hashlib.sha256(int(v).to_bytes(8, "big")).digest(), dtype=np.uint8)
    return np.unpackbits(out, axis=1)                      # (N, 256)

def aes_sbox():
    """AES S-box from its definition (multiplicative inverse in GF(2^8) mod x^8+x^4+x^3+x+1, then the affine map)."""
    def gmul(a, b):
        p = 0
        for _ in range(8):
            if b & 1: p ^= a
            hi = a & 0x80; a = (a << 1) & 0xFF
            if hi: a ^= 0x1B
            b >>= 1
        return p
    inv = [0] * 256
    for a in range(1, 256):
        for b in range(1, 256):
            if gmul(a, b) == 1: inv[a] = b; break
    rot = lambda v, s: ((v << s) | (v >> (8 - s))) & 0xFF
    S = [inv[a] ^ rot(inv[a], 1) ^ rot(inv[a], 2) ^ rot(inv[a], 3) ^ rot(inv[a], 4) ^ 0x63 for a in range(256)]
    assert S[0x00] == 0x63 and S[0x53] == 0xED and S[0xFF] == 0x16   # FIPS-197 values
    return np.array(S, dtype=np.uint64)

def bits(v, m):
    return ((v[:, None] >> np.arange(m, dtype=np.uint64)[None, :]) & np.uint64(1)).astype(np.uint8)


# ---------------- statistics ----------------
def holm(p):
    o = np.argsort(p); m = p.size; adj = np.empty(m)
    adj[o] = np.maximum.accumulate(np.minimum(1, (m - np.arange(m)) * p[o])); return adj

def bh(p):
    o = np.argsort(p); m = p.size; r = p[o] * m / np.arange(1, m + 1)
    adj = np.empty(m); adj[o] = np.minimum.accumulate(r[::-1])[::-1].clip(max=1); return adj

def wilson(k, n, z=1.959964):
    ph = k / n; d = 1 + z * z / n; c = (ph + z * z / (2 * n)) / d; h = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def analyse(name, n, m, A_of_i, N, exhaustive):
    """A_of_i(i) -> uint8 array (N, m) of A(i, j, x) over the sample."""
    P = np.zeros((n, m)); K = np.zeros((n, m), dtype=np.int64); hw = []; bic_phi = []
    for i in range(n):
        A = A_of_i(i); K[i] = A.sum(0); P[i] = K[i] / N; hw.append(A.sum(1))
        C = np.corrcoef(A.T.astype(np.float64))            # m x m phi coefficients
        iu = np.triu_indices(m, 1); ph = C[iu]
        ph = np.nan_to_num(ph, nan=0.0)                     # constant columns (p = 0 or 1) -> undefined phi; set 0 and flag
        const_cols = int(((K[i] == 0) | (K[i] == N)).sum())
        bic_phi.append((ph, const_cols))
    dev = np.abs(P - .5); hw = np.concatenate(hw) / m
    row = dict(function=name, n_in=n, m_out=m, N=N, exhaustive=exhaustive,
               avalanche_mean=float(hw.mean()), avalanche_sd=float(hw.std(ddof=1)),
               sac_mean_abs_dev=float(dev.mean()), sac_max_abs_dev=float(dev.max()),
               sac_rms_dev=float(np.sqrt((dev ** 2).mean())))
    phis = np.concatenate([p for p, _ in bic_phi]); consts = sum(c for _, c in bic_phi)
    row.update(bic_pairs=int(phis.size), bic_mean_abs_phi=float(np.abs(phis).mean()), bic_max_abs_phi=float(np.abs(phis).max()),
               bic_constant_columns=consts)
    if not exhaustive:
        p_sac = np.array([stats.binomtest(int(k), N, .5).pvalue for k in K.ravel()]) if N <= 20000 else \
            2 * stats.norm.sf(np.abs(K.ravel() - N / 2) / np.sqrt(N / 4))   # normal approx. for large N
        z = phis * np.sqrt(N); p_bic = 2 * stats.norm.sf(np.abs(z))
        row.update(sac_cells=int(p_sac.size), sac_reject_raw=int((p_sac < .05).sum()),
                   sac_reject_holm=int((holm(p_sac) < .05).sum()), sac_reject_bh=int((bh(p_sac) < .05).sum()),
                   sac_expected_raw_rejections_under_H0=round(.05 * p_sac.size, 1),
                   bic_reject_raw=int((p_bic < .05).sum()), bic_reject_holm=int((holm(p_bic) < .05).sum()),
                   bic_reject_bh=int((bh(p_bic) < .05).sum()),
                   bic_expected_raw_rejections_under_H0=round(.05 * p_bic.size, 1))
        lo, hi = wilson(K, N); row["sac_cells_ci_excluding_0.5"] = int(((lo > .5) | (hi < .5)).sum())
    sig = []
    if not exhaustive:
        iu = np.triu_indices(m, 1); ph_holm = holm(p_bic)
        for idx in np.where(ph_holm < .05)[0]:
            i, q = divmod(int(idx), iu[0].size)
            sig.append((i, int(iu[0][q]), int(iu[1][q]), float(phis[idx]), float(ph_holm[idx])))
    row["_sig"] = sig
    return row, P, K, phis


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--quick", action="store_true"); a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    rng = np.random.default_rng(SEED)
    # cross-check the Python port of mulberry32 against the shipped JavaScript (bit-exact)
    seeds = [0, 1, 42, 20261128, 0xFFFFFFFF, 123456789]
    js = subprocess.run(["node", "-e", "const M5=require(%r)(['core.js'],{quiet:true});console.log(JSON.stringify(%s.map(s=>Math.round(M5.rng(s)()*4294967296))))"
                         % (os.path.join(ROOT, "verification", "harness.js"), json.dumps(seeds))], capture_output=True, text=True, check=True).stdout
    py = mulberry32_first(np.array(seeds, dtype=np.uint64)).tolist()
    assert json.loads(js) == py, (js, py)
    print("mulberry32 Python port == shipped JS for seeds", seeds)

    Ns = [1000, 10000] if a.quick else [1000, 10000, 100000]
    rows, sac_rows, bic_rows = [], [["function", "N", "input_bit_i", "output_bit_j", "p_ij", "count", "wilson_low", "wilson_high"]], []
    keep = {}
    for N in Ns:
        X32 = rng.integers(0, 2 ** 32, N, dtype=np.uint64)
        for name, f in (("mulberry32_output (MATHCRYPT M5.rng)", mulberry32_first), ("knuth_multiplicative_hash (negative control)", knuth_mult)):
            y = bits(f(X32), 32)
            t0 = time.time()
            r, P, K, ph = analyse(name, 32, 32, lambda i: y ^ bits(f(X32 ^ np.uint64(1 << i)), 32), N, False)
            r["seconds"] = round(time.time() - t0, 2); rows.append(r); keep[(name, N)] = (P, K, ph)
            print(name, N, {k: r[k] for k in ("avalanche_mean", "sac_max_abs_dev", "sac_reject_holm", "bic_reject_holm")}, flush=True)
        X64 = rng.integers(0, 2 ** 63, N, dtype=np.uint64) ^ (rng.integers(0, 2, N, dtype=np.uint64) << np.uint64(63))
        y = sha256_64(X64); t0 = time.time()
        r, P, K, ph = analyse("sha256 (64-bit inputs)", 64, 256, lambda i: y ^ sha256_64(X64 ^ np.uint64(1 << i)), N, False)
        r["seconds"] = round(time.time() - t0, 2); rows.append(r); keep[("sha256 (64-bit inputs)", N)] = (P, K, ph)
        print("sha256", N, {k: r[k] for k in ("avalanche_mean", "sac_max_abs_dev", "sac_reject_holm", "bic_reject_holm")}, flush=True)
    S = aes_sbox(); X = np.arange(256, dtype=np.uint64); y = bits(S[X], 8)
    r, P, K, ph = analyse("aes_sbox (exhaustive)", 8, 8, lambda i: y ^ bits(S[X ^ np.uint64(1 << i)], 8), 256, True)
    rows.append(r); keep[("aes_sbox (exhaustive)", 256)] = (P, K, ph); print("aes", r)

    for (name, N), (P, K, _) in keep.items():
        if N != max(Ns) and N != 256: continue
        lo, hi = wilson(K, N)
        for i in range(P.shape[0]):
            for j in range(P.shape[1]):
                sac_rows.append([name, N, i, j, f"{P[i, j]:.6f}", int(K[i, j]), f"{lo[i, j]:.6f}", f"{hi[i, j]:.6f}"])
    with open(os.path.join(OUT, "bic_significant_pairs.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["function", "N", "input_bit_i", "output_bit_j", "output_bit_k", "k_minus_j", "phi", "holm_p"])
        for r in rows:
            if r["function"].startswith("mulberry32") or r["function"].startswith("sha256"):
                for i, j, k, ph, hp in r["_sig"]:
                    w.writerow([r["function"], r["N"], i, j, k, k - j, f"{ph:.4f}", f"{hp:.3g}"])
    for r in rows: r.pop("_sig", None)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(os.path.join(OUT, "avalanche_results.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["function", "n_in", "m_out", "N", "exhaustive", "avalanche_mean", "avalanche_sd"])
        for r in rows: w.writerow([r[k] for k in ("function", "n_in", "m_out", "N", "exhaustive", "avalanche_mean", "avalanche_sd")])
    with open(os.path.join(OUT, "sac_summary.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)
    with open(os.path.join(OUT, "sac_matrix.csv"), "w", newline="") as fh:
        csv.writer(fh).writerows(sac_rows)
    with open(os.path.join(OUT, "bic_results.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["function", "N", "pairs", "mean_abs_phi", "max_abs_phi", "reject_raw", "reject_holm", "reject_bh", "expected_raw_under_H0", "constant_columns"])
        for r in rows:
            w.writerow([r["function"], r["N"], r["bic_pairs"], f"{r['bic_mean_abs_phi']:.6f}", f"{r['bic_max_abs_phi']:.6f}",
                        r.get("bic_reject_raw", "exact"), r.get("bic_reject_holm", "exact"), r.get("bic_reject_bh", "exact"),
                        r.get("bic_expected_raw_rejections_under_H0", ""), r["bic_constant_columns"]])
    json.dump({"seed": SEED, "sample_sizes": Ns, "numpy": np.__version__, "scipy": __import__("scipy").__version__,
               "python": sys.version.split()[0], "rng": "numpy.random.default_rng (PCG64)"}, open(os.path.join(OUT, "environment.json"), "w"), indent=1)

    # ---------- figures ----------
    sys.path.insert(0, os.path.join(ROOT, "scripts")); import plotstyle as ps; import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    ps.setup()
    # diverging: blue (below 0.5) - neutral gray (0.5) - orange (above 0.5)
    cmap = LinearSegmentedColormap.from_list("div", ["#1b64be", "#e9e9e9", "#e76624"])
    panels = [(n, N) for (n, N) in keep if N in (max(Ns), 256)]
    fig, axs = plt.subplots(1, len(panels), figsize=(4.2 * len(panels), 4.2))
    for ax, key in zip(axs, panels):
        P = keep[key][0]; im = ax.imshow(P, cmap=cmap, vmin=0, vmax=1, aspect="auto", interpolation="nearest")
        ax.grid(False); ax.set_title(f"{key[0]}\nN = {key[1]}", fontsize=8, loc="left")
        ax.set_xlabel("output bit j"); ax.set_ylabel("input bit i")
    fig.colorbar(im, ax=axs, shrink=.8, label="SAC estimate p(i, j)  (ideal 0.5 = gray)")
    fig.savefig(os.path.join(FIG, "sac_heatmaps.png")); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6.4, 4))
    for k, name in enumerate(["mulberry32_output (MATHCRYPT M5.rng)", "sha256 (64-bit inputs)"]):
        d = np.abs(keep[(name, max(Ns))][0] - .5).ravel()
        ax.hist(d, bins=40, histtype="step", lw=2, color=ps.CAT[k], label=name, density=True)
    ax.set_xlabel("|p(i, j) − 0.5|"); ax.set_ylabel("density"); ax.legend(fontsize=8)
    ax.set_title(f"Distribution of SAC deviations, N = {max(Ns)}", loc="left", fontsize=11)
    fig.savefig(os.path.join(FIG, "sac_deviation_distribution.png")); plt.close(fig)


if __name__ == "__main__":
    main()
