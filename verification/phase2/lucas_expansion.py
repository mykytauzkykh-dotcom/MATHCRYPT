#!/usr/bin/env python3
"""Phase 2 — expanded strong Lucas verification (task 2).

Motivation: in Phase 1 every large prime used above psi_13 was a Mersenne prime 2^p - 1. For those n + 1 = 2^p,
so d = 1 and the binary Lucas ladder in core.js never executes; five ladder/acceptance mutants survived every
strategy (MUTATION_CATALOG.md). This script adds:

  A. Large NON-Mersenne primes whose primality is established independently of MATHCRYPT:
     A1  primes generated with a Pocklington certificate (Maurer-style recursive construction) and re-checked by a
         separate certificate verifier in this file;
     A2  standard primes from published specifications (curve fields), each additionally re-proved here with a
         Pocklington certificate when the factorisation of n - 1 can be completed (otherwise reported as
         "specification + independent BPSW agreement", never as proven).
  B. Structured composites: strong Lucas pseudoprimes (by an independent oracle), balanced semiprimes above psi_13,
     twin-prime products p(p+2), Chernick Carmichael numbers above psi_13, psi_12 and psi_13, prime squares,
     Proth-form composites, multiples of small Selfridge D values.
  C. Differential check of the shipped strongLucas() and primality() against an independent Python oracle that
     computes U_k, V_k by 2x2 matrix powers (a different algorithm from the JS doubling ladder), itself validated
     against the Phase 1 linear-recurrence oracle for every odd n < 30 000.
  D. Re-evaluation of every strong-Lucas mutant that survived Phase 1 (H20, A010, A022, A028, A050, A060) on
     temporary copies, using the same anchors as verification/mutation_study.py.

Usage: python3 verification/phase2/lucas_expansion.py [--out DIR]
"""
import argparse, csv, json, math, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "verification"))
import differential as DF          # Runner (calls verification/js_eval.js)
import mutation_study as MS        # HAND, auto_mutants, materialise, SEED

SEED = 20261128
PSI12, PSI13 = MS.PSI12, MS.PSI13
SMALL_PRIMES = [p for p in range(2, 20000) if all(p % q for q in range(2, math.isqrt(p) + 1))]


# ------------------------------------------------------------------ independent oracles
def jacobi(a, n):
    assert n > 0 and n % 2
    a %= n; t = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5): t = -t
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3: t = -t
        a %= n
    return t if n == 1 else 0


def _matpow_U(P, Q, k, n):
    """(U_k, U_{k+1}) mod n via powers of [[P, -Q], [1, 0]] (no doubling formulas, no division by 2)."""
    def mul(A, B):
        return [[(A[0][0] * B[0][0] + A[0][1] * B[1][0]) % n, (A[0][0] * B[0][1] + A[0][1] * B[1][1]) % n],
                [(A[1][0] * B[0][0] + A[1][1] * B[1][0]) % n, (A[1][0] * B[0][1] + A[1][1] * B[1][1]) % n]]
    R = [[1, 0], [0, 1]]; M = [[P % n, (-Q) % n], [1, 0]]
    while k:
        if k & 1: R = mul(R, M)
        M = mul(M, M); k >>= 1
    # [U_{k+1}, U_k]^T = M^k [U_1, U_0]^T = M^k [1, 0]^T
    return R[1][0] % n, R[0][0] % n


def oracle_strong_lucas(n):
    """Strong Lucas PRP test with Selfridge method A (Baillie & Wagstaff 1980), matrix-power implementation.
    Same specification as core.js (incl. its conventions for n < 3, even n, squares, Jacobi = 0)."""
    if n < 3 or n % 2 == 0:
        return n == 2
    r = math.isqrt(n)
    if r * r == n:
        return False
    D, sg = 5, 1
    while True:
        Dv = D * sg; j = jacobi(Dv % n, n)
        if j == -1: break
        if j == 0 and abs(Dv) != n: return False
        D += 2; sg = -sg
    P, Q = 1, (1 - Dv) // 4
    d, s = n + 1, 0
    while d % 2 == 0: d //= 2; s += 1
    Ud, Ud1 = _matpow_U(P, Q, d, n)
    Vd = (2 * Ud1 - P * Ud) % n
    if Ud == 0 or Vd == 0:
        return True
    V, Qk = Vd, pow(Q % n, d, n)
    for _ in range(1, s):
        V = (V * V - 2 * Qk) % n; Qk = Qk * Qk % n
        if V == 0: return True
    return False


def sprp(n, a):
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    x = pow(a, d, n)
    if x in (1, n - 1): return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1: return True
    return False


def oracle_primality_spec(n):
    """Expected (prime, certainty) under MATHCRYPT 7.0's *specification*, computed here independently:
    trial division by 2..41, MR to bases 2..41, deterministic below psi_13, else strong Lucas with label 'probable'."""
    if n < 2: return False, "deterministic"
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41):
        if n == p: return True, "deterministic"
        if n % p == 0: return False, "deterministic"
    if not all(sprp(n, a) for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)):
        return False, "deterministic"
    if n < PSI13: return True, "deterministic"
    L = oracle_strong_lucas(n)
    return L, ("probable" if L else "deterministic")


# ------------------------------------------------------------------ Pocklington certificates
def trial_prime(n):
    if n < 2: return False
    for p in SMALL_PRIMES:
        if p * p > n: return True
        if n % p == 0: return n == p
    r = math.isqrt(n); d = SMALL_PRIMES[-1] + 2
    while d <= r:
        if n % d == 0: return False
        d += 2
    return True


def verify_certificate(cert, depth=0):
    """cert = {'n': n, 'a': a, 'F': [(q, e, cert_q or None)]}; returns True only if Pocklington's theorem applies:
    n - 1 = F * R with F = prod q^e fully listed, F > sqrt(n), a^(n-1) = 1 (mod n), gcd(a^((n-1)/q) - 1, n) = 1 for all q,
    and every q is itself certified (recursively) or below 10^12 and proved by trial division."""
    n, a = cert["n"], cert["a"]
    if n < 10 ** 12: return trial_prime(n)
    F = 1
    for q, e, sub in cert["F"]:
        if (n - 1) % (q ** e): return False
        F *= q ** e
        if q < 10 ** 12:
            if not trial_prime(q): return False
        elif sub is None or sub["n"] != q or not verify_certificate(sub, depth + 1):
            return False
    if F * F <= n: return False
    if pow(a, n - 1, n) != 1: return False
    return all(math.gcd(pow(a, (n - 1) // q, n) - 1, n) == 1 for q, _, _ in cert["F"])


def maurer_prime(bits, rng):
    """Random provable prime of exactly `bits` bits with a Pocklington certificate (recursive, Maurer 1995 style)."""
    if bits <= 36:
        while True:
            c = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
            if trial_prime(c): return {"n": c, "a": None, "F": []}
    qbits = bits // 2 + 2
    sub = maurer_prime(qbits, rng); q = sub["n"]
    lo, hi = (1 << (bits - 1)) // (2 * q) + 1, ((1 << bits) - 1) // (2 * q)
    while True:
        R = rng.randrange(lo, hi + 1); n = 2 * R * q + 1
        if any(n % p == 0 for p in SMALL_PRIMES[:200] if p < n): continue
        if pow(2, n - 1, n) != 1: continue
        for a in (2, 3, 5, 7, 11, 13):
            if pow(a, n - 1, n) == 1 and math.gcd(pow(a, (n - 1) // q, n) - 1, n) == 1:
                cert = {"n": n, "a": a, "F": [(q, 1, sub if q >= 10 ** 12 else None)]}
                if verify_certificate(cert): return cert
                break


def pollard_rho(n, rng, budget=2_000_000):
    if n % 2 == 0: return 2
    for _ in range(20):
        c = rng.randrange(1, n); f = lambda x: (x * x + c) % n
        x = y = rng.randrange(2, n); dd = 1; it = 0
        while dd == 1 and it < budget:
            x = f(x); y = f(f(y)); dd = math.gcd(abs(x - y), n); it += 1
        if 1 < dd < n: return dd
    return None


def try_certify(n, rng, depth=0, deadline=None):
    """Try to build a Pocklington certificate for a given n by factoring n - 1 far enough. Returns cert or None."""
    if n < 10 ** 12: return {"n": n, "a": None, "F": []} if trial_prime(n) else None
    if deadline and time.time() > deadline: return None
    m = n - 1; fac = {}
    for p in SMALL_PRIMES:
        while m % p == 0: fac[p] = fac.get(p, 0) + 1; m //= p
    stack = [m] if m > 1 else []
    rest = []
    while stack:
        x = stack.pop()
        if x == 1: continue
        if x < 10 ** 12 and trial_prime(x): fac[x] = fac.get(x, 0) + 1; continue
        if all(sprp(x, a) for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)):
            fac[x] = fac.get(x, 0) + 1; continue        # candidate prime factor; must itself be certified below
        dd = pollard_rho(x, rng, 300_000)
        if dd is None: rest.append(x); continue
        stack += [dd, x // dd]
    # choose a fully-certifiable subset F with F^2 > n
    items, F = [], 1
    for q in sorted(fac, reverse=True):
        sub = None
        if q >= 10 ** 12:
            sub = try_certify(q, rng, depth + 1, deadline)
            if sub is None: continue
        items.append((q, fac[q], sub)); F *= q ** fac[q]
    if F * F <= n: return None
    for a in range(2, 200):
        if pow(a, n - 1, n) != 1: return None             # composite witness
        if all(math.gcd(pow(a, (n - 1) // q, n) - 1, n) == 1 for q, _, _ in items):
            cert = {"n": n, "a": a, "F": items}
            return cert if verify_certificate(cert) else None
    return None


STANDARD_PRIMES = [   # (name, value, published source)
    ("NIST P-192 field prime", 2 ** 192 - 2 ** 64 - 1, "FIPS 186-4 App. D / NIST SP 800-186"),
    ("NIST P-224 field prime", 2 ** 224 - 2 ** 96 + 1, "NIST SP 800-186"),
    ("NIST P-256 field prime", 2 ** 256 - 2 ** 224 + 2 ** 192 + 2 ** 96 - 1, "NIST SP 800-186"),
    ("NIST P-384 field prime", 2 ** 384 - 2 ** 128 - 2 ** 96 + 2 ** 32 - 1, "NIST SP 800-186"),
    ("secp256k1 field prime", 2 ** 256 - 2 ** 32 - 977, "SEC 2 v2.0"),
    ("Curve25519 field prime", 2 ** 255 - 19, "RFC 7748"),
    ("Curve448 field prime", 2 ** 448 - 2 ** 224 - 1, "RFC 7748"),
    ("NIST P-256 group order", 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551, "NIST SP 800-186"),
    ("secp256k1 group order", 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141, "SEC 2 v2.0"),
    ("Curve25519 group order", 2 ** 252 + 27742317777372353535851937790883648493, "RFC 7748"),
]


# ------------------------------------------------------------------ structured composites
def structured_composites(rng, primes_big):
    C = []
    C += [("psi_12", PSI12), ("psi_13", PSI13)]
    # strong Lucas pseudoprimes (composite, pass strong Lucas): computed by the oracle up to 2*10^5
    slpsp = [n for n in range(5, 200001, 2) if not trial_prime(n) and oracle_strong_lucas(n)]
    C += [("strong Lucas pseudoprime", n) for n in slpsp]
    # balanced semiprimes above psi_13 from certified primes
    for i in range(0, len(primes_big) - 1, 2):
        C.append(("semiprime of certified primes", primes_big[i] * primes_big[i + 1]))
    # twin-prime products p(p+2) above psi_13
    found = 0
    while found < 12:
        p = rng.getrandbits(48) | (1 << 47) | 1
        if trial_prime(p) and trial_prime(p + 2):
            C.append(("twin-prime product p(p+2)", p * (p + 2))); found += 1
    # Chernick Carmichael numbers (6k+1)(12k+1)(18k+1) above psi_13
    found, k = 0, 10 ** 8
    while found < 10:
        k += 1
        a, b, c = 6 * k + 1, 12 * k + 1, 18 * k + 1
        if trial_prime(a) and trial_prime(b) and trial_prime(c):
            C.append(("Chernick Carmichael (6k+1)(12k+1)(18k+1)", a * b * c)); found += 1
    # squares and cubes of large certified primes
    for p in primes_big[:6]:
        C.append(("prime square", p * p)); C.append(("prime cube", p ** 3))
    # Proth-form composites k*2^m+1 > psi_13
    found = 0
    while found < 20:
        kk, m = rng.randrange(3, 10 ** 6, 2), rng.randrange(90, 400)
        n = kk * 2 ** m + 1
        if pow(3, n - 1, n) != 1: C.append(("Proth-form composite k*2^m+1", n)); found += 1
    # n = q * D-multiple forcing Jacobi(D, n) = 0 early (q large prime, D small Selfridge value)
    for Dv in (5, 7, 11, 13, 17, 19):
        for p in primes_big[:3]:
            C.append((f"multiple of Selfridge value {Dv}", Dv * p))
    return C


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=os.path.join(ROOT, "results", "phase2", "lucas"))
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    rng = random.Random(f"{SEED}:phase2:lucas"); t0 = time.time()

    # C0: validate the matrix oracle against the Phase 1 linear-recurrence oracle definition for odd n < 30000
    def linear_ref(n):
        r = math.isqrt(n)
        if r * r == n: return False
        D, sg = 5, 1
        while True:
            Dv = D * sg; j = jacobi(Dv % n, n)
            if j == -1: break
            if j == 0 and abs(Dv) != n: return False
            D += 2; sg = -sg
        P, Q = 1, (1 - Dv) // 4; d, s = n + 1, 0
        while d % 2 == 0: d //= 2; s += 1
        U = [0, 1]; V = [2, P]
        for _ in range(2, n + 2):
            U.append((P * U[-1] - Q * U[-2]) % n); V.append((P * V[-1] - Q * V[-2]) % n)
        return U[d] % n == 0 or any(V[d * 2 ** r] % n == 0 for r in range(s))
    mism = [n for n in range(5, 30000, 2) if not trial_prime(n) and linear_ref(n) != oracle_strong_lucas(n)]
    mism += [n for n in range(5, 30000, 2) if trial_prime(n) and not oracle_strong_lucas(n)]
    print("C0 oracle self-check mismatches:", mism, flush=True)

    # A1: certified primes of many sizes (all > psi_13 ~ 2^81.5), non-Mersenne
    sizes = [84, 90, 96, 112, 128, 160, 192, 256, 320, 384, 512, 768, 1024, 1536, 2048]
    certs = []
    for b in sizes:
        for _ in range(4 if b <= 512 else 2):
            certs.append(maurer_prime(b, rng))
    certified = [c["n"] for c in certs]
    assert all(verify_certificate(c) for c in certs) and all(n > PSI13 for n in certified)
    # A2: standard primes
    std_rows = []
    for name, n, src in STANDARD_PRIMES:
        cert = try_certify(n, random.Random(n), deadline=time.time() + 120)
        std_rows.append(dict(name=name, n=str(n), bits=n.bit_length(), source=src,
                             pocklington_certificate=bool(cert), bpsw_python=oracle_primality_spec(n)[0]))
        print("A2", name, "certified" if cert else "NOT certified here", flush=True)
    std_primes = [int(r["n"]) for r in std_rows]
    proven_std = [int(r["n"]) for r in std_rows if r["pocklington_certificate"]]

    comps = structured_composites(rng, certified)
    inputs = ([("certified prime (Pocklington)", n) for n in certified] +
              [("standard prime: " + r["name"], int(r["n"])) for r in std_rows] + comps)

    # metadata on the Lucas parameters of each prime input (to show the ladder is exercised)
    def lucas_params(n):
        d, s = n + 1, 0
        while d % 2 == 0: d //= 2; s += 1
        return d.bit_length(), s
    with open(os.path.join(a.out, "lucas_inputs.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["category", "n", "bits", "d_bits_of_(n+1)/2^s", "s", "oracle_strongLucas", "oracle_primality", "oracle_certainty"])
        for lab, n in inputs:
            db, s = lucas_params(n); pr, ce = oracle_primality_spec(n)
            w.writerow([lab, str(n), n.bit_length(), db, s, oracle_strong_lucas(n), pr, ce])
    with open(os.path.join(a.out, "pocklington_certificates.json"), "w") as fh:
        def ser(c): return {"n": str(c["n"]), "a": c["a"], "F": [[str(q), e, ser(s) if s else None] for q, e, s in c["F"]]}
        json.dump([ser(c) for c in certs], fh)
    with open(os.path.join(a.out, "standard_primes.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(std_rows[0])); w.writeheader(); w.writerows(std_rows)

    # C: shipped code vs oracles
    def run_suite(srcdir):
        R = DF.Runner(srcdir)
        res_l = R.run([["strongLucas", [str(n)]] for _, n in inputs])
        res_p = R.run([["primality", [str(n)]] for _, n in inputs])
        fails = []
        for (lab, n), rl, rp in zip(inputs, res_l, res_p):
            el = oracle_strong_lucas(n); ep, ec = oracle_primality_spec(n)
            if not (rl["ok"] and rl["v"] == el):
                fails.append(("strongLucas", lab, str(n), rl.get("v", rl.get("err")), el))
            if not (rp["ok"] and rp["v"] and rp["v"]["prime"] == ep and rp["v"]["certainty"] == ec):
                fails.append(("primality", lab, str(n), rp.get("v", rp.get("err")), [ep, ec]))
        # strongLucas small-n API contract incl. n = 3 (A022 region): odd 3 <= n < 2000 + n in {1,2}
        small = [1, 2] + list(range(3, 2000, 2))
        rs = R.run([["strongLucas", [str(n)]] for n in small])
        for n, r in zip(small, rs):
            e = oracle_strong_lucas(n)
            if not (r["ok"] and r["v"] == e): fails.append(("strongLucas-small", "API contract", str(n), r.get("v", r.get("err")), e))
        return fails

    ref_fail = run_suite(None)
    print("shipped v7.0 failures:", len(ref_fail), ref_fail[:3], flush=True)

    # D: Phase 1 Lucas survivors
    auto, _ = MS.auto_mutants(60, random.Random(SEED))
    auto = {i: e for i, _, _, e in auto}
    hand = {i: (f, o, n) for i, _, _, f, o, n in MS.HAND}
    survivors = {"H20": [hand["H20"]], "A010": [auto["A010"]], "A022": [auto["A022"]], "A028": [auto["A028"]],
                 "A050": [auto["A050"]], "A060": [auto["A060"]]}
    rows = []
    for vid, edits in survivors.items():
        d = MS.materialise(edits)
        f = run_suite(d)
        cats = sorted({x[1] for x in f})
        rows.append(dict(variant=vid, detected=bool(f), failing_cases=len(f), by_function=";".join(sorted({x[0] for x in f})),
                         categories=" | ".join(cats)[:400], example=json.dumps(f[0], default=str)[:300] if f else ""))
        print(vid, "detected" if f else "SURVIVED", len(f), cats[:4], flush=True)
        import shutil; shutil.rmtree(d)
    with open(os.path.join(a.out, "lucas_survivor_reevaluation.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    summary = dict(seed=SEED, oracle_selfcheck_mismatches=len(mism), certified_primes=len(certified),
                   certified_sizes_bits=sizes, standard_primes=len(std_primes), standard_primes_certified_here=len(proven_std),
                   structured_composites=len(comps), inputs_total=len(inputs),
                   strong_lucas_pseudoprimes_found=[n for l, n in comps if l == "strong Lucas pseudoprime"],
                   shipped_v7_failures=len(ref_fail), shipped_v7_failure_examples=ref_fail[:5],
                   survivors=rows, seconds=round(time.time() - t0, 1))
    json.dump(summary, open(os.path.join(a.out, "lucas_summary.json"), "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("survivors", "strong_lucas_pseudoprimes_found")}, default=str))
    return 1 if ref_fail else 0


if __name__ == "__main__":
    sys.exit(main())
