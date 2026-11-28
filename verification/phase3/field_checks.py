#!/usr/bin/env python3
"""Phase 3, task 1: checks of returned fields that the Phase 1/2 strategies did not verify.

Each check compares a COMPLETE output of the shipped code (verification/phase3/field_eval.js) with an independent
Python oracle (no code shared with MATHCRYPT):

  factorBig : list (by construction from known primes), complete, and the `probable` flag
              (rule: probable is true iff some listed prime factor is >= psi13)
  crtSolve  : x, M, ok, `coprime`, `cp` (pairwise non-coprime moduli), and the step texts
              (no NaN/undefined; every "inverse of A (mod B) = C" claim satisfies A*C = 1 mod B)
  pellSolve : x, y (fundamental solution), `periodLen` (period of the continued fraction of sqrt D),
              the partial quotients a_i and the check value v = h^2 - D k^2 of every step

Primes above 10^12 are taken from Pocklington certificates (results/phase2/lucas/pocklington_certificates.json,
re-verified here with the Phase 2 verifier) or generated with Maurer's method; nothing relies on a probable-prime test.
Usage: python3 verification/phase3/field_checks.py [--src DIR] [--quick]   (exit 1 on any failure)
"""
import argparse, json, math, os, random, re, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
from verification.phase2.lucas_expansion import verify_certificate, maurer_prime  # noqa: E402

PSI13 = 3317044064679887385961981
EVAL = os.path.join(ROOT, "verification", "phase3", "field_eval.js")


def trial_prime(n):
    if n < 2: return False
    if n % 2 == 0: return n == 2
    for d in range(3, math.isqrt(n) + 1, 2):
        if n % d == 0: return False
    return True


def _intify(c):
    """JSON certificate (decimal strings) -> verifier format (ints, tuples)."""
    if c is None: return None
    return {"n": int(c["n"]), "a": c["a"], "F": [(int(q), e, _intify(sub)) for q, e, sub in c["F"]]}


def certified_primes(rng):
    """Certified primes on both sides of psi13 and inside [psi13, 1000*psi13) (1000*psi13 has 92 bits)."""
    out = []
    for c in json.load(open(os.path.join(ROOT, "results", "phase2", "lucas", "pocklington_certificates.json"))):
        cert = _intify(c)
        if cert["n"].bit_length() <= 200:
            assert verify_certificate(cert), "stored certificate failed"
            out.append(cert["n"])
    for bits in (60, 70, 78, 81, 83, 86, 90):   # 81-bit numbers are < psi13 (82 bits)
        cert = maurer_prime(bits, rng); assert verify_certificate(cert); out.append(cert["n"])
    return sorted(set(out))


def factor_cases(rng, quick):
    big = certified_primes(rng)
    small = [p for p in range(17, 5000) if trial_prime(p)]
    mid = [p for p in range(100003, 101000, 2) if trial_prime(p)]
    cases = []
    for n in range(1, 400 if quick else 3000):
        cases.append(n)
    for P in big:
        for k in (1, 2, 17 * 19, 6):
            cases.append(k * P)
    for _ in range(40 if quick else 300):
        cases.append(rng.choice(mid) * rng.choice(mid))
    for _ in range(30 if quick else 200):
        cases.append(rng.choice(small) ** 2 * rng.choice(small))
    known = set(big) | set(mid) | set(small)
    return cases, known


SMALLP = [p for p in range(2, 101000) if trial_prime(p)]


def factor_expected(n, known):
    """Factorisation by trial division by all primes < 101000, then a known (certified or trial-proved) cofactor."""
    f = {}
    for p in SMALLP:
        if p * p > n: break
        while n % p == 0:
            f[p] = f.get(p, 0) + 1; n //= p
    if n > 1:
        if n in known or (n < 10 ** 12 and trial_prime(n)): f[n] = f.get(n, 0) + 1
        else: return None
    return sorted(f.items())


def crt_cases(rng, quick):
    cs = []
    rng2 = range(1, 9 if quick else 13)
    for m1 in rng2:
        for m2 in rng2:
            for r1 in range(m1):
                for r2 in range(m2):
                    cs.append([[r1, m1], [r2, m2]])
    for _ in range(300 if quick else 3000):
        cs.append([[rng.randrange(-30, 30), rng.randint(1, 40)] for _ in range(rng.randint(2, 4))])
    return cs


def crt_oracle(eqs):
    x, M = 0, 1
    for r, m in eqs:
        r %= m
        g = math.gcd(M, m)
        if (r - x) % g: return None
        # brute-force merge (independent of the extended Euclidean algorithm)
        L = M // g * m
        t = next(t for t in range(m // g) if (x + M * t) % m == r)   # brute force over at most m/g values
        x, M = (x + M * t) % L, L
    return x, M


def cf_sqrt(D):
    a0 = math.isqrt(D); m, d, a = 0, 1, a0; seq = []
    while True:
        m = d * a - m; d = (D - m * m) // d; a = (a0 + m) // d; seq.append(a)
        if a == 2 * a0: return a0, seq


def pell_oracle(D):
    a0, per = cf_sqrt(D)
    quot = [a0] + (per * 2)
    h1, h0, k1, k0 = 1, a0, 0, 1
    i = 0
    while h0 * h0 - D * k0 * k0 != 1:
        i += 1; a = quot[i]; h1, h0 = h0, a * h0 + h1; k1, k0 = k0, a * k0 + k1
    return h0, k0, len(per), quot


INV = re.compile(r"(?:inverse of|обернений до) (-?\d+) \(mod (\d+)\) = (-?\d+)")


RUN_TIMEOUT = 1800


def run(tasks, src):
    with tempfile.TemporaryDirectory() as td:
        ti, to = os.path.join(td, "t.json"), os.path.join(td, "o.json")
        json.dump(tasks, open(ti, "w"))
        cmd = ["node", EVAL, ti, to] + ([src] if src else [])
        subprocess.run(cmd, check=True, timeout=RUN_TIMEOUT)
        return json.load(open(to))


def check_all(src=None, quick=False, seed=20261128):
    rng = random.Random(f"{seed}:phase3:fields")
    fails = {}
    def fail(k, msg):
        fails.setdefault(k, []).append(msg)

    fc, known = factor_cases(rng, quick)
    exp = {n: factor_expected(n, known) for n in fc}
    fc = [n for n in fc if exp[n] is not None]
    res = run([["factorBig", [str(n)]] for n in fc], src)
    for n, r in zip(fc, res):
        if not r["ok"]: fail("factorBig.exception", f"{n}: {r['err']}"); continue
        v = r["v"]; got = [(int(p), e) for p, e in v["list"]]
        if not v["complete"]:
            continue  # incompleteness is reported elsewhere; probable is only defined for complete results here
        if got != exp[n]: fail("factorBig.list", f"{n}: {got} != {exp[n]}")
        want = any(p >= PSI13 for p, _ in exp[n])
        if v["probable"] != want: fail("factorBig.probable", f"{n}: probable={v['probable']}, expected {want}")

    cc = crt_cases(rng, quick)
    res = run([["crt", [[[str(r), str(m)] for r, m in e]]] for e in cc], src)
    for e, r in zip(cc, res):
        if not r["ok"]: fail("crt.exception", f"{e}: {r['err']}"); continue
        v = r["v"]; o = crt_oracle(e)
        if (o is None) == v["ok"]: fail("crt.ok", f"{e}"); continue
        if o and (int(v["x"]), int(v["M"])) != o: fail("crt.value", f"{e}: {v['x']},{v['M']} != {o}")
        pairs = [[i, j, math.gcd(e[i][1], e[j][1])] for i in range(len(e)) for j in range(i + 1, len(e)) if math.gcd(e[i][1], e[j][1]) != 1]
        if [[a, b, int(g)] for a, b, g in v["cp"]] != pairs: fail("crt.cp", f"{e}: {v['cp']} != {pairs}")
        if v["coprime"] != (not pairs): fail("crt.coprime", f"{e}: {v['coprime']}")
        for s in v["steps"]:
            if "NaN" in s or "undefined" in s: fail("crt.steps.text", f"{e}: {s[:80]}"); break
            for a, b, c in INV.findall(s):
                a, b, c = int(a), int(b), int(c)
                if b > 1 and (a * c - 1) % b: fail("crt.steps.inverse", f"{e}: {a}*{c} != 1 mod {b}")

    Ds = [D for D in range(2, 300 if quick else 1500) if math.isqrt(D) ** 2 != D]
    res = run([["pell", [str(D)]] for D in Ds], src)
    for D, r in zip(Ds, res):
        if not r["ok"]: fail("pell.exception", f"{D}: {r['err']}"); continue
        v = r["v"]
        if v.get("error"): fail("pell.error", f"{D}: {v['error']}"); continue
        x, y, pl, quot = pell_oracle(D)
        if (int(v["x"]), int(v["y"])) != (x, y): fail("pell.value", f"{D}")
        if v["periodLen"] != pl: fail("pell.periodLen", f"{D}: {v['periodLen']} != {pl}")
        for s in v["steps"]:
            i, a, h, k, val = s["i"], int(s["a"]), int(s["h"]), int(s["k"]), int(s["v"])
            if val != h * h - D * k * k: fail("pell.steps.v", f"D={D} i={i}"); break
            if i < len(quot) and a != quot[i]: fail("pell.steps.a", f"D={D} i={i}"); break
    # ---- functions outside the Phase 1/2 differential evaluator ----
    N = 600 if quick else 3000
    ns = list(range(1, N + 1))
    tasks = [["mu", [str(n)]] for n in ns] + [["tau", [str(n)]] for n in ns] + [["sigma", [str(n)]] for n in ns]
    ps = [p for p in range(3, 400 if quick else 1200) if trial_prime(p)]
    tasks += [["legendre", [str(a), str(p)]] for p in ps[:40] for a in range(-5, p + 3)]
    prn = list(range(2, 150 if quick else 400))  # n = 1: known finding, see tests/python/test_output_fields_phase3.py
    tasks += [["primRoots", [str(n)]] for n in prn]
    fr = [(rng.randint(-10 ** 6, 10 ** 6), rng.randint(1, 10 ** 6)) for _ in range(300 if quick else 2000)]
    tasks += [["cfRational", [str(a), str(b)]] for a, b in fr]
    fl = list(range(0, 200))
    tasks += [["fibLuc", [str(n)]] for n in fl] + [["sieveE", [N]]]
    cn = list(range(1, 800 if quick else 3000))
    tasks += [["carm", [str(n)]] for n in cn]
    cv = [[rng.randint(-50, 50)] + [rng.randint(1, 60) for _ in range(rng.randint(0, 12))] for _ in range(200 if quick else 1500)]
    tasks += [["convergents", [[str(t) for t in a]]] for a in cv]
    res = iter(run(tasks, src))
    def divs(n): return [d for d in range(1, n + 1) if n % d == 0]
    def mu(n):
        k, m = 0, n
        for p in range(2, n + 1):
            if m % p == 0:
                m //= p; k += 1
                if m % p == 0: return 0
        return (-1) ** k
    for kind, f in (("mu", mu), ("tau", lambda n: len(divs(n))), ("sigma", lambda n: sum(divs(n)))):
        for n in ns:
            r = next(res); want = f(n)
            if not r["ok"] or int(r["v"]) != want: fail(f"{kind}.value", f"{n}: {r.get('v', r.get('err'))} != {want}")
    for p in ps[:40]:
        for a in range(-5, p + 3):
            r = next(res); want = 0 if a % p == 0 else (1 if any((x * x - a) % p == 0 for x in range(p)) else -1)
            if not r["ok"] or r["v"] != want: fail("legendre.value", f"({a}/{p}): {r.get('v')} != {want}")
    for n in prn:
        r = next(res)
        units = [a for a in range(1, n + 1) if math.gcd(a, n) == 1] if n > 1 else [0]
        phi = len([a for a in range(1, n + 1) if math.gcd(a, n) == 1])
        def order(a):
            k, x = 1, a % n
            while x != 1 % n: x = x * a % n; k += 1
            return k
        roots = [a for a in range(1, n) if math.gcd(a, n) == 1 and order(a) == phi] if n > 2 else ([0] if n == 1 else [1])
        if not r["ok"]: fail("primRoots.exception", f"{n}: {r['err']}"); continue
        v = r["v"]; got = sorted(int(x) % n if n > 1 else 0 for x in v.get("roots", []))
        if v.get("exists") != bool(roots): fail("primRoots.exists", f"{n}: {v.get('exists')} vs {bool(roots)}")
        elif roots and got != sorted(x % n if n > 1 else 0 for x in roots): fail("primRoots.roots", f"{n}: {got[:6]} vs {roots[:6]}")
        if v.get("exists") and int(v.get("phi", -1)) != phi: fail("primRoots.phi", f"{n}: {v.get('phi')} vs {phi}")
        if "count" in v and roots and int(v["count"]) != len(roots): fail("primRoots.count", f"{n}: {v['count']} vs {len(roots)}")
    for a, b in fr:
        r = next(res); x, y, cf = a, b, []
        while y: q = x // y; cf.append(q); x, y = y, x - q * y
        if not r["ok"] or [int(t) for t in r["v"]] != cf: fail("cfRational.value", f"{a}/{b}")
    F = [0, 1]
    for _ in range(205): F.append(F[-1] + F[-2])
    L = [2, 1]
    for _ in range(205): L.append(L[-1] + L[-2])
    for n in fl:
        r = next(res)
        if not r["ok"] or (int(r["v"]["F"]), int(r["v"]["L"])) != (F[n], L[n]): fail("fibLuc.value", f"{n}")
    r = next(res)
    comp = [0 if (k >= 2 and trial_prime(k)) else 1 for k in range(N + 1)]
    if not r["ok"] or r["v"] != comp: fail("sieveE.value", "mismatch")
    # Carmichael lambda by brute force: lcm of multiplicative orders of all units (independent of the formula used by MATHCRYPT)
    for n in cn:
        r = next(res)
        lam = 1
        for a in range(1, n + 1):
            if math.gcd(a, n) == 1:
                k, x = 1, a % n
                while x != 1 % n: x = x * a % n; k += 1
                lam = lam * k // math.gcd(lam, k)
        if not r["ok"] or int(r["v"]) != lam: fail("carm.value", f"{n}: {r.get('v', r.get('err'))} != {lam}")
    # convergents via exact rational evaluation of every prefix of the continued fraction (Fraction, no recurrence)
    from fractions import Fraction
    for a in cv:
        r = next(res)
        if not r["ok"]: fail("convergents.exception", f"{a}: {r['err']}"); continue
        hk = list(zip(map(int, r["v"]["h"]), map(int, r["v"]["k"])))
        for i in range(len(a)):
            v = Fraction(a[i])
            for t in reversed(a[:i]): v = t + 1 / v
            h, k = hk[i]
            if Fraction(h, k) != v or math.gcd(h, k) != 1 or k <= 0: fail("convergents.value", f"{a[:i+1]}: {h}/{k} != {v}"); break
    counts = dict(factorBig=len(fc), crt=len(cc), pell=len(Ds), mu_tau_sigma=3 * len(ns), legendre=sum(p + 8 for p in ps[:40]),
                  primRoots=len(prn), cfRational=len(fr), fibLuc=len(fl), sieveE=1, carm=len(cn), convergents=len(cv))
    return fails, counts


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--src"); ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    fails, counts = check_all(a.src, a.quick)
    print("cases:", counts)
    for k, v in sorted(fails.items()):
        print(f"FAIL {k}: {len(v)} (first: {v[0]})")
    print("OK" if not fails else f"{sum(map(len, fails.values()))} failures")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
