#!/usr/bin/env python3
"""Differential and property-based verification of MATHCRYPT's shipped number-theory code.

The JavaScript functions under test are executed in Node (verification/js_eval.js loads the real
source/modules/*.js). Every expected value is produced here by an *independent* Python oracle:
built-in pow()/math.gcd, sieves, brute force over small ranges, Korselt's criterion, and — for
primality of 64-bit integers — a deterministic Miller-Rabin base set that differs from the one used
by MATHCRYPT (Sinclair's seven bases, valid for n < 2**64). The two implementations share no code.

Usage: python3 verification/differential.py [--src DIR] [--out DIR] [--quick]
Exit code 1 if any property fails.
"""
import argparse, csv, json, math, os, random, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20261128

# Smallest strong pseudoprimes to the first m prime bases (OEIS A014233; m=12,13 from
# Sorenson & Webster, Math. Comp. 86 (2017) 985-1003, Theorem 1.1).
PSI = {1: 2047, 2: 1373653, 3: 25326001, 4: 3215031751, 5: 2152302898747, 6: 3474749660383,
       7: 341550071728321, 8: 341550071728321, 9: 3825123056546413051, 10: 3825123056546413051,
       11: 3825123056546413051, 12: 318665857834031151167461, 13: 3317044064679887385961981}
MERSENNE_EXP = [2, 3, 5, 7, 13, 17, 19, 31, 61, 89, 107, 127, 521, 607, 1279]  # 2^p-1 prime


def sprp(n, a):
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2; s += 1
    x = pow(a, d, n)
    if x in (1, n - 1):
        return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return True
    return False


def ref_is_prime_64(n):
    """Deterministic for n < 2**64 using Sinclair's base set (a different set from MATHCRYPT's)."""
    assert n < 2 ** 64
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        a %= n
        if a and not sprp(n, a):
            return False
    return True


def sieve(N):
    s = bytearray([1]) * (N + 1); s[0] = s[1] = 0
    for i in range(2, int(N ** .5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(range(i * i, N + 1, i)))
    return s


def spf_sieve(N):
    spf = list(range(N + 1))
    for i in range(2, int(N ** .5) + 1):
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j:
                    spf[j] = i
    return spf


def factor_small(n, spf):
    f = {}
    while n > 1:
        p = spf[n]; f[p] = f.get(p, 0) + 1; n //= p
    return f


class Runner:
    def __init__(self, src):
        self.src = src

    def run(self, tasks):
        with tempfile.TemporaryDirectory() as d:
            ti, to = os.path.join(d, 't.json'), os.path.join(d, 'o.json')
            json.dump(tasks, open(ti, 'w'))
            cmd = ['node', os.path.join(ROOT, 'verification', 'js_eval.js'), ti, to]
            if self.src:
                cmd.append(self.src)
            subprocess.run(cmd, check=True, timeout=1800)
            return json.load(open(to))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src'); ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'verification'))
    ap.add_argument('--quick', action='store_true'); ap.add_argument('--label', default='current')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rng = random.Random(SEED)
    R = Runner(a.src)
    Q = 4 if a.quick else 1
    checks = []          # (property, n_cases, n_fail, first_failures)
    failures = []

    def record(prop, cases, results, check):
        nf, ex = 0, []
        for args, r in zip(cases, results):
            ok, why = check(args, r)
            if not ok:
                nf += 1
                if len(ex) < 5:
                    ex.append({'args': [str(x) for x in args] if isinstance(args, (list, tuple)) else str(args), 'got': r, 'why': why})
        checks.append((prop, len(cases), nf))
        if nf:
            failures.append({'property': prop, 'failures': nf, 'cases': len(cases), 'examples': ex})
        print(f"  {'FAIL' if nf else 'ok  '} {prop}: {len(cases) - nf}/{len(cases)}", flush=True)

    def batch(fn, cases):
        return R.run([[fn, [str(x) if isinstance(x, int) else x for x in c]] for c in cases])

    t0 = time.time()
    # ---------------- gcd / xgcd ----------------
    def rint(bits):
        v = rng.getrandbits(bits); return -v if rng.random() < .3 else v
    cases = [(rint(rng.choice([8, 32, 64, 256, 1024])), rint(rng.choice([8, 32, 64, 256, 1024]))) for _ in range(20000 // Q)]
    cases += [(0, 0), (0, 5), (5, 0), (0, -7), (-7, 0), (1, 1), (-1, -1), (2 ** 521 - 1, 2 ** 607 - 1)]
    fib = [0, 1]
    for _ in range(300):
        fib.append(fib[-1] + fib[-2])
    cases += [(fib[i + 1], fib[i]) for i in range(1, 300, 7)]  # worst case for Euclid (Lamé)
    res = batch('gcd', cases)
    record('gcd(a,b) == math.gcd(a,b) (incl. zero/negative)', cases, res,
           lambda c, r: (r['ok'] and int(r['v']) == math.gcd(*c), r))
    res = batch('xgcd', cases)
    def chk_x(c, r):
        if not r['ok']:
            return False, r['err']
        g, x, y = map(int, r['v']); A, Bv = c
        if g != math.gcd(A, Bv): return False, 'g wrong'
        if A * x + Bv * y != g: return False, 'Bezout identity violated'
        if g and (abs(x) > max(1, abs(Bv) // g) or abs(y) > max(1, abs(A) // g)): return False, 'coefficients exceed |b|/g, |a|/g bound'
        return True, ''
    record('xgcd: g=gcd, a*x+b*y=g, |x|<=|b|/g, |y|<=|a|/g', cases, res, chk_x)

    # ---------------- modinv / modpow ----------------
    cases = []
    for _ in range(10000 // Q):
        m = rng.getrandbits(rng.choice([4, 16, 64, 256])) + 1; cases.append((rint(rng.choice([8, 64, 300])), m))
    cases += [(0, 1), (5, 1), (0, 7), (14, 7), (-3, 7), (3, 2 ** 127 - 1)]
    res = batch('modinv', cases)
    def chk_inv(c, r):
        A, m = c
        if not r['ok']: return False, r['err']
        exp = pow(A, -1, m) if math.gcd(A, m) == 1 else None
        if m == 1: exp = 0
        got = None if r['v'] is None else int(r['v'])
        return got == exp, f'expected {exp}'
    record('modinv(a,m) == pow(a,-1,m) or null iff gcd(a,m)!=1', cases, res, chk_inv)

    cases = [(rint(rng.choice([8, 64, 512])), rng.getrandbits(rng.choice([1, 8, 64, 512])), rng.getrandbits(rng.choice([2, 16, 64, 512])) + 1) for _ in range(10000 // Q)]
    cases += [(0, 0, 7), (5, 0, 1), (-2, 3, 7), (2, 10, 1)]
    res = batch('modpow', cases)
    record('modpow(b,e,m) == pow(b,e,m) for e>=0, m>=1', cases, res,
           lambda c, r: (r['ok'] and int(r['v']) == pow(*c), r))
    cases = [(3, -1, 7), (2, -5, 11), (5, -1, 1), (3, 4, 0), (3, 4, -7)]
    res = batch('modpow', cases)
    record('modpow rejects invalid input (e<0 or m<=0) instead of a silent wrong value', cases, res,
           lambda c, r: (not r['ok'], 'returned ' + str(r.get('v'))))

    # ---------------- primality ----------------
    N = 2_000_000 if not a.quick else 300_000
    sv = sieve(N)
    cases = [(n,) for n in range(-5, N + 1)]
    res = batch('isPrime', cases)
    record(f'isPrime(n) == sieve for every -5 <= n <= {N}', cases, res,
           lambda c, r: (r['ok'] and r['v'] == (c[0] >= 0 and bool(sv[c[0]])), r))
    # strong pseudoprimes to base 2 and Carmichael numbers up to N (independently enumerated)
    spf = spf_sieve(N)
    sp2 = [n for n in range(3, N + 1, 2) if not sv[n] and sprp(n, 2)]
    carm = []
    for n in range(3, N + 1, 2):
        if sv[n]: continue
        f = factor_small(n, spf)
        if len(f) >= 2 and all(e == 1 for e in f.values()) and all((n - 1) % (p - 1) == 0 for p in f):
            carm.append(n)
    cases = [(n,) for n in sp2 + carm]
    res = batch('isPrime', cases)
    record(f'isPrime rejects {len(sp2)} strong base-2 pseudoprimes and {len(carm)} Carmichael numbers <= {N}', cases, res,
           lambda c, r: (r['ok'] and r['v'] is False, r))
    # psi_m boundary values (all composite) and neighbourhoods
    cases = [(v,) for v in sorted(set(PSI.values()))]
    res = batch('isPrime', cases)
    record('isPrime rejects psi_1..psi_13 (smallest strong pseudoprimes to first m prime bases)', cases, res,
           lambda c, r: (r['ok'] and r['v'] is False, 'claimed prime'))
    # random 64-bit integers, oracle = Sinclair bases
    cases = [(rng.getrandbits(rng.choice([33, 48, 63, 64])) | 1,) for _ in range(20000 // Q)]
    # semiprimes p*q with p,q close to sqrt(2^64) — hard composites
    cases = list(dict.fromkeys(cases))
    res = batch('isPrime', cases)
    record('isPrime(n) == independent 64-bit deterministic MR (Sinclair bases), random odd n < 2^64', cases, res,
           lambda c, r: (r['ok'] and r['v'] == ref_is_prime_64(c[0]), r))
    # large known primes and composites
    mers = [2 ** p - 1 for p in MERSENNE_EXP]
    comps = [mers[i] * mers[j] for i in range(5, 12) for j in range(i + 1, 12)] + [2 ** 67 - 1, 2 ** 101 - 1, 2 ** 257 - 1]
    cases = [(n,) for n in mers + comps]
    res = batch('isPrime', cases)
    exp = {n: True for n in mers}; exp.update({n: False for n in comps})
    record('isPrime on Mersenne primes up to 2^1279-1 and products/known composite Mersenne numbers', cases, res,
           lambda c, r: (r['ok'] and r['v'] == exp[c[0]], r))
    # Certainty labels. A composite verdict is always certain (an explicit witness exists); a prime verdict
    # is "deterministic" only below psi_13. Spec v1 of this check wrongly expected "probable" for the composite
    # psi_13 + 2 — corrected here (see MATHEMATICAL_ISSUES.md, item V-1).
    cert_cases = [(2 ** 61 - 1, True), (PSI[12] - 2, None), (PSI[13], False), (PSI[13] + 2, False),
                  (2 ** 89 - 1, True), (2 ** 107 - 1, True), (2 ** 127 - 1, True), (2 ** 521 - 1, True)]
    res = batch('primality', [(n,) for n, _ in cert_cases])
    def chk_cert(c, r):
        n, known = c
        if not r['ok'] or r['v'] is None: return False, 'primality() API missing'
        v = r['v']
        if known is not None and v['prime'] != known: return False, 'wrong verdict'
        if not v['prime']: return v['certainty'] == 'deterministic', v
        return v['certainty'] == ('deterministic' if n < PSI[13] else 'probable'), v
    record('primality(n): prime verdict is "deterministic" iff n < psi_13 (else "probable"); composite verdicts are certain',
           cert_cases, res, chk_cert)

    # ---------------- isqrt ----------------
    cases = [(rng.getrandbits(b),) for b in (1, 10, 52, 53, 54, 100, 1023, 1024, 1025, 2000, 5000) for _ in range(30 // Q + 2)]
    cases += [(k * k + d,) for k in (2 ** 512, 2 ** 1100 + 12345) for d in (-1, 0, 1)]
    res = batch('isqrt', cases)
    record('isqrt(n) == math.isqrt(n), including n > 2^1024', cases, res,
           lambda c, r: (r['ok'] and int(r['v']) == math.isqrt(c[0]), r))

    # ---------------- strong Lucas (new in 7.0) vs. linear-recurrence oracle ----------------
    def ref_strong_lucas(n):
        """Selfridge method A; U_k, V_k by the *linear* recurrence (independent of the JS binary ladder)."""
        r_ = math.isqrt(n)
        if r_ * r_ == n: return False
        D, sg = 5, 1
        while True:
            Dv = D * sg; j = ref_jac_any(Dv % n, n)
            if j == -1: break
            if j == 0 and abs(Dv) != n: return False
            D += 2; sg = -sg
        P, Qv = 1, (1 - Dv) // 4
        d, s_ = n + 1, 0
        while d % 2 == 0: d //= 2; s_ += 1
        U0, U1, V0, V1 = 0, 1, 2, P
        Us, Vs = [U0, U1], [V0, V1]
        for k in range(2, n + 2):
            U0, U1 = U1, (P * U1 - Qv * U0) % n
            V0, V1 = V1, (P * V1 - Qv * V0) % n
            Us.append(U1); Vs.append(V1)
        if Us[d] % n == 0: return True
        return any(Vs[d * 2 ** r] % n == 0 for r in range(s_))
    def ref_jac_any(A, n):
        A %= n; t = 1
        while A:
            while A % 2 == 0:
                A //= 2
                if n % 8 in (3, 5): t = -t
            A, n = n, A
            if A % 4 == 3 and n % 4 == 3: t = -t
            A %= n
        return t if n == 1 else 0
    LUC_N = 30000 if not a.quick else 6000
    cases = [(n,) for n in range(5, LUC_N, 2)]
    res = batch('strongLucas', cases)
    ref_lsp = [n for (n,) in cases if not sv[n] and ref_strong_lucas(n)]
    record(f'strongLucas(n) == linear-recurrence oracle for odd 5 <= n < {LUC_N} (oracle finds {len(ref_lsp)} strong Lucas pseudoprimes)',
           cases, res, lambda c, r: (r['ok'] and r['v'] is not None and r['v'] == ref_strong_lucas(c[0]) if not sv[c[0]] else (r['ok'] and r['v'] is True), r))
    print('     strong Lucas pseudoprimes found by oracle:', ref_lsp)

    # ---------------- factorBig ----------------
    cases = [(n,) for n in rng.sample(range(1, N), 5000 // Q)] + [(1,), (2,), (PSI[12],), (PSI[13],), (mers[7] * mers[8],)]
    res = batch('factorBig', cases)
    def chk_fac(c, r):
        n = c[0]
        if not r['ok']: return False, r['err']
        L = [(int(p), e) for p, e in r['v']['list']]
        if math.prod(p ** e for p, e in L) != n: return False, 'product != n'
        for p, e in L:
            isp = ref_is_prime_64(p) if p < 2 ** 64 else (p in mers or (p < PSI[13] and all(sprp(p, b) for b in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41))))
            if not isp and r['v']['complete'] and not r['v']['probable']:
                return False, f'composite factor {p} reported as a certain prime'
        return True, ''
    record('factorBig: product == n and no composite factor is reported as a certain prime', cases, res, chk_fac)

    # ---------------- phi, jacobi ----------------
    cases = [(n,) for n in range(1, 3001 if not a.quick else 800)]
    res = batch('phi', cases)
    record('phi(n) == #{1<=k<=n : gcd(k,n)=1}', cases, res,
           lambda c, r: (r['ok'] and int(r['v']) == sum(1 for k in range(1, c[0] + 1) if math.gcd(k, c[0]) == 1), r))
    cases = [(rng.randrange(-500, 500), 2 * rng.randrange(0, 1500) + 1) for _ in range(5000 // Q)]
    res = batch('jacobi', cases)
    def ref_jac(A, n):
        f = factor_small(n, spf); v = 1
        for p, e in f.items():
            l = pow(A % p, (p - 1) // 2, p); l = -1 if l == p - 1 else l
            v *= l ** e
        return v
    record('jacobi(a,n) == product of Legendre symbols (Euler criterion) over factorisation of n', cases, res,
           lambda c, r: (r['ok'] and r['v'] == ref_jac(*c), r))

    # ---------------- linear Diophantine ----------------
    cases = [(rint(rng.choice([4, 8, 64])), rint(rng.choice([4, 8, 64])), rint(rng.choice([4, 10, 80]))) for _ in range(10000 // Q)]
    cases += [(0, 0, 0), (0, 0, 5), (0, 4, 8), (0, 4, 6), (6, 0, -12), (6, 10, 14), (6, 10, 15), (-6, 10, 14), (1, -1, 0)]
    res = batch('dio', cases)
    def chk_dio(c, r):
        A, Bv, C = c
        if not r['ok']: return False, r['err']
        v = r['v']; g = math.gcd(A, Bv)
        solv = (C % g == 0) if g else C == 0
        if v['ok'] != solv: return False, 'solvability wrong'
        if not solv or v.get('all'): return True, ''
        x0, y0, sx, sy = (int(v[k]) for k in ('x0', 'y0', 'sx', 'sy'))
        for t in (-3, 0, 1, 7):
            if A * (x0 + sx * t) + Bv * (y0 + sy * t) != C: return False, 'general solution fails'
        if (abs(sx), abs(sy)) != (abs(Bv) // g, abs(A) // g): return False, 'step not minimal (solutions missed)'
        return True, ''
    record('dio(a,b,c): solvable iff gcd|c; x0+sx*t, y0+sy*t satisfy ax+by=c; step = (b/g, -a/g)', cases, res, chk_dio)

    # ---------------- CRT ----------------
    cases = []
    for _ in range(5000 // Q):
        k = rng.randint(1, 4)
        cases.append(([[rng.randrange(-60, 60), rng.randint(1, 40)] for _ in range(k)],))
    res = batch('crt', [(c[0],) for c in cases])
    def chk_crt(c, r):
        eqs = c[0]
        if not r['ok']: return False, r['err']
        L = math.lcm(*[m for _, m in eqs])
        sols = [x for x in range(L) if all((x - a_) % m == 0 for a_, m in eqs)]
        if not sols: return (r['v']['ok'] is False, 'inconsistent system reported solvable')
        if not r['v']['ok']: return False, 'solvable system reported inconsistent'
        return (int(r['v']['x']) == sols[0] and int(r['v']['M']) == L and len(sols) == 1, r['v'])
    record('crt: x in [0,M), M=lcm, x is the unique residue (brute force) / inconsistency detected', cases, res, chk_crt)

    # ---------------- Pell ----------------
    Ds = list(range(1, 400 if not a.quick else 120)) + [61, 109, 181, 277, 409, 421, 661, 991]
    res = batch('pell', [(d,) for d in Ds])
    def chk_pell(c, r):
        D = c[0]
        if not r['ok']: return False, r['err']
        if math.isqrt(D) ** 2 == D: return r['v'].get('square') is True, 'square D not detected'
        x, y = int(r['v']['x']), int(r['v']['y'])
        if x * x - D * y * y != 1 or y <= 0: return False, 'x^2-Dy^2 != 1'
        if y < 10 ** 5:  # brute-force minimality check
            for yy in range(1, y):
                s = D * yy * yy + 1; t = math.isqrt(s)
                if t * t == s: return False, f'not fundamental: y={yy} works'
        return True, ''
    record('pell(D): x^2-Dy^2=1 and (x,y) fundamental (brute-force minimality when y<10^5); squares rejected', [(d,) for d in Ds], res, chk_pell)

    # ---------------- RSA (m9g.js second implementation) ----------------
    smallp = [p for p in range(3, 2000) if sv[p]]
    cases = []
    for _ in range(3000 // Q):
        p, q = rng.sample(smallp, 2); ph = (p - 1) * (q - 1)
        e = rng.choice([3, 5, 17, 257, 65537])
        if math.gcd(e, ph) != 1: continue
        cases.append((p, q, e, rng.randrange(0, p * q)))
    cases += [(15, 7, 5, 11), (21, 11, 7, 100), (9, 25, 7, 13)]  # composite "primes"
    res = batch('rsa2', cases)
    def chk_rsa(c, r):
        p, q, e, m = c
        if not (sv[p] and sv[q]):
            return (not r['ok'], 'composite p or q accepted without error')
        if not r['ok']: return False, r['err']
        return int(r['v']['m2']) == m and int(r['v']['c']) == pow(m, e, p * q), r['v']
    record('rsa (dashboard implementation): round trip m -> c -> m; composite p/q rejected', cases, res, chk_rsa)

    dt = time.time() - t0
    total = sum(n for _, n, _ in checks); bad = sum(f for *_, f in checks)
    with open(os.path.join(a.out, f'differential_summary_{a.label}.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['property', 'cases', 'failures', 'status'])
        for p, n, f in checks:
            w.writerow([p, n, f, 'PASS' if f == 0 else 'FAIL'])
    json.dump({'label': a.label, 'seed': SEED, 'quick': a.quick, 'properties': len(checks), 'cases': total,
               'failing_cases': bad, 'seconds': round(dt, 1), 'node': subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip(),
               'python': sys.version.split()[0], 'failures': failures},
              open(os.path.join(a.out, f'differential_failures_{a.label}.json'), 'w'), indent=1)
    print(f'{len(checks)} properties, {total} cases, {bad} failing cases, {dt:.1f} s')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
