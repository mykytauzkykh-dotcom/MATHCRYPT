#!/usr/bin/env python3
"""AI-assisted code verification study (Recommendation 7 / RQ1).

Question: how effective are different verification strategies at detecting mathematical and implementation errors
in MATHCRYPT's (AI-assisted) number-theoretic code?

Design
------
* Variants under test (never written into source/; each is a patched *temporary copy* of source/modules):
  - REAL: the four independent defects actually found in v6.0.0, re-introduced one at a time into v7 code;
  - HAND: hand-written mutants in eight error classes (C1..C8, see MUTATION_CATALOG.md);
  - AUTO: operator mutants sampled (fixed seed) from the bodies of the number-theory functions.
* Strategies (all run on identical, seeded inputs for every variant):
  unit        – the project's own built-in test suite as shipped in v6.0.0 (synchronous tests that pass headless on
                the reference; v7 regression tests excluded because they were written after the defects were known);
  boundary    – curated edge inputs with expected values from Python oracles;
  invariant   – postconditions (Bezout identity, substitution, range checks …) on fixed textbook inputs;
  property    – postconditions on random inputs; no reference implementation;
  metamorphic – relations between outputs on transformed inputs; no reference implementation;
  differential– random inputs compared with independent Python oracles;
  exhaustive  – bounded exhaustive checking of all small inputs against brute force (NOT a formal proof).
* A variant is "detected" by a strategy if any check fails, the code throws where the reference does not, or the run
  exceeds the time limit. The unmutated v7 code is the control: any detection there is a false positive.

Usage: python3 verification/mutation_study.py [--auto N] [--jobs J] [--only-real]
"""
import argparse, csv, json, math, os, random, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "source", "modules")
OUT = os.path.join(ROOT, "results", "verification")
SEED = 20261128
TIMEOUT = 90
PSI12, PSI13 = 318665857834031151167461, 3317044064679887385961981

# ----------------------------------------------------------------------------------------------------------------
# Variants
# ----------------------------------------------------------------------------------------------------------------
REAL = [  # (id, class, description, [(file, old, new), ...])
    ("R1", "C6", "v6.0 primality: 12 bases (2..37) but deterministic bound of 13 bases claimed; no Lucas step",
     [("core.js", "29n,31n,37n,41n];", "29n,31n,37n];"), ("core.js", "const L=strongLucas(n);", "const L=true;")]),
    ("R2", "C7", "v6.0 modpow: negative exponent silently returns 1 (no validation)",
     [("core.js", "if(m<=0n)throw RangeError('modpow: modulus must be positive');if(e<0n)throw RangeError('modpow: negative exponent (use modinv)');", "")]),
    ("R3", "C7", "v6.0 isqrt: Newton seed Number(n) overflows to Infinity for n > 2^1024",
     [("core.js", "let x=n<(1n<<1000n)?BigInt(Math.floor(Math.sqrt(Number(n)))):1n<<BigInt(Math.ceil(n.toString(2).length/2));", "let x=BigInt(Math.floor(Math.sqrt(Number(n))));")]),
    ("R4", "C8", "v6.0 dashboard RSA: composite p or q accepted (spec: p, q distinct primes)",
     [("m9g.js", "if(!M5.isPrime(p)||!M5.isPrime(qq)||p===qq)throw Error(T('p і q мають бути різними простими.','p and q must be distinct primes.'));", "")]),
]
HAND = [  # (id, class, description, file, old, new)
    ("H01", "C4", "mod() without normalisation: negative remainders", "core.js", "const mod=(a,m)=>((a%m)+m)%m;", "const mod=(a,m)=>a%m;"),
    ("H02", "C4", "gcd() without abs(): negative results", "core.js", "const gcd=(a,b)=>{a=abs(a);b=abs(b);while(b)", "const gcd=(a,b)=>{while(b)"),
    ("H03", "C1", "gcd loop stops at remainder 1 (wrong termination condition)", "core.js", "while(b){[a,b]=[b,a%b]}return a}", "while(b>1n){[a,b]=[b,a%b]}return a}"),
    ("H04", "C5", "xgcd: wrong sign in the s-recurrence", "core.js", "[os,s]=[s,os-d*s]", "[os,s]=[s,os+d*s]"),
    ("H05", "C5", "xgcd: coefficients not negated when g < 0", "core.js", "return or<0n?{g:-or,x:-os,y:-ot,steps:st}", "return or<0n?{g:-or,x:os,y:ot,steps:st}"),
    ("H06", "C5", "xgcd: Bezout coefficients swapped", "core.js", ":{g:or,x:os,y:ot,steps:st}}", ":{g:or,x:ot,y:os,steps:st}}"),
    ("H07", "C3", "modinv returns the unreduced coefficient", "core.js", "return r.g===1n?mod(r.x,m):null}", "return r.g===1n?r.x:null}"),
    ("H08", "C7", "modinv: special case m = 1 removed", "core.js", "function modinv(a,m){if(m===1n)return 0n;", "function modinv(a,m){"),
    ("H09", "C1", "modinv accepts non-coprime a (g != 0 instead of g == 1)", "core.js", "return r.g===1n?mod(r.x,m):null}", "return r.g!==0n?mod(r.x,m):null}"),
    ("H10", "C3", "modpow: missing reduction of the accumulator", "core.js", "if(e&1n)r=r*b%m;b=b*b%m;e>>=1n}", "if(e&1n)r=r*b;b=b*b%m;e>>=1n}"),
    ("H11", "C4", "modpow: base not normalised (negative bases)", "core.js", "let r=1n;b=mod(b,m);while(e>0n)", "let r=1n;while(e>0n)"),
    ("H12", "C2", "modpow: loop bound off by one (e > 1)", "core.js", "while(e>0n){if(e&1n)r=r*b%m", "while(e>1n){if(e&1n)r=r*b%m"),
    ("H13", "C7", "modpow: special case m = 1 removed", "core.js", "if(m===1n)return 0n;let r=1n;b=mod(b,m);", "let r=1n;b=mod(b,m);"),
    ("H14", "C2", "isqrt: final correction uses < instead of <=", "core.js", "while((x+1n)*(x+1n)<=n)x++;return x}", "while((x+1n)*(x+1n)<n)x++;return x}"),
    ("H15", "C7", "isqrt: small-n shortcut changed (n < 1)", "core.js", "if(n<2n)return n;/* v7", "if(n<1n)return n;/* v7"),
    ("H16", "C6", "primality: only 12 bases (ψ12 accepted), Lucas kept", "core.js", "29n,31n,37n,41n];", "29n,31n,37n];"),
    ("H17", "C6", "primality: ψ13 constant mistyped ×10 (certainty over-claimed)", "core.js", "PSI13=3317044064679887385961981n", "PSI13=33170440646798873859619810n"),
    ("H18", "C6", "Miller–Rabin round ignores x = n − 1", "core.js", "if(x===1n||x===n-1n)return true;for", "if(x===1n)return true;for"),
    ("H19", "C2", "Miller–Rabin squaring loop one iteration short", "core.js", "for(let i=1;i<s;i++){x=x*x%n;if(x===n-1n)return true}return false}", "for(let i=1;i<s-1;i++){x=x*x%n;if(x===n-1n)return true}return false}"),
    ("H20", "C6", "strong Lucas: V_d = 0 not accepted", "core.js", "if(U===0n||V===0n)return true;", "if(U===0n)return true;"),
    ("H21", "C6", "strong Lucas: wrong Selfridge stopping rule (Jacobi = +1)", "core.js", "if(j===-1)break;", "if(j===1)break;"),
    ("H22", "C8", "dio: step not divided by g (solutions missed)", "core.js", "sx:b/g,sy:-a/g", "sx:b,sy:-a"),
    ("H23", "C4", "dio: solvability test with > 0 (negative c)", "core.js", "if(c%g!==0n)return{ok:false", "if(c%g>0n)return{ok:false"),
    ("H24", "C7", "dio: a = b = 0 special case removed", "core.js", " if(a===0n&&b===0n)return c===0n?{ok:true,all:true,g:0n}:{ok:false,g:0n};\n", " "),
    ("H25", "C5", "dio: y0 not scaled by c/g", "core.js", "x0:r.x*k,y0:r.y*k", "x0:r.x*k,y0:r.y"),
    ("H26", "C8", "dio: wrong sign of the y-step", "core.js", "sy:-a/g", "sy:a/g"),
    ("H27", "C1", "crt: consistency tested modulo m instead of gcd", "adv.js", "if(diff%g!==0n){L.push", "if(diff%m!==0n){L.push"),
    ("H28", "C3", "crt: product of moduli instead of lcm", "adv.js", "nM=M/g*m;", "nM=M*m;"),
    ("H29", "C7", "crt: m2 = 1 special case removed", "adv.js", "u=m2===1n?0n:mod((diff/g)*inv,m2)", "u=mod((diff/g)*inv,m2)"),
    ("H30", "C3", "crt: merged residue not reduced", "adv.js", "x=mod(nx,nM);M=nM}", "x=nx;M=nM}"),
    ("H31", "C4", "crt: residues not normalised (r % m)", "adv.js", "const{r,m}=eqs[i],ri=mod(r,m);", "const{r,m}=eqs[i],ri=r%m;"),
    ("H32", "C1", "pell: stops on the negative Pell equation as well", "adv.js", "while(h0*h0-D*k0*k0!==1n){", "while(h0*h0-D*k0*k0!==1n&&h0*h0-D*k0*k0!==-1n){"),
    ("H33", "C2", "pell: continued-fraction partial quotient off by one", "adv.js", "d=(D-m*m)/d;a=(a0+m)/d;period.push(a);", "d=(D-m*m)/d;a=(a0+m+1n)/d;period.push(a);"),
    ("H34", "C7", "pell: perfect-square check removed", "adv.js", "if(a0*a0===D)return{square:true,a0};", ""),
    ("H35", "C1", "jacobi: wrong residue classes for the (2/n) rule", "m6.js", "if(m===3n||m===5n)r=-r}", "if(m===3n||m===7n)r=-r}"),
    ("H36", "C1", "jacobi: reciprocity sign condition uses OR", "m6.js", "if(a%4n===3n&&n%4n===3n)r=-r;", "if(a%4n===3n||n%4n===3n)r=-r;"),
    ("H37", "C7", "jacobi: gcd(a, n) > 1 case not mapped to 0", "m6.js", "return n===1n?r:0}", "return r}"),
    ("H38", "C8", "phi ignores prime multiplicities", "m6.js", "const phiF=L=>L.reduce((r,[p,e])=>r*pw(p,e-1)*(p-1n),1n);", "const phiF=L=>L.reduce((r,[p,e])=>r*(p-1n),1n);"),
    ("H39", "C2", "factorBig trial-division bound d*d < n", "m6.js", "for(let d=17n;d<100000n&&d*d<=n;d+=2n)", "for(let d=17n;d<100000n&&d*d<n;d+=2n)"),
    ("H40", "C6", "factorBig: probable flag only far above ψ13", "m6.js", "if(m>=LIM)probable=true", "if(m>LIM*1000n)probable=true"),
    ("H41", "C8", "Carmichael λ(2^e) = 2^(e−1) for e ≥ 3 (spec: 2^(e−2))", "m6.js", "l=e===1?1n:e===2?2n:pw(2n,e-2)", "l=e===1?1n:e===2?2n:pw(2n,e-1)"),
]
AUTO_REGIONS = {"core.js": ["const mod=", "const gcd=", "function xgcd", "function modinv", "function modpow", "function isqrt", "function mrRound",
                            "function strongLucas", " let D=5n", " const Q=(1n-Dv)", " let U=1n", "  if(bits[i]", " if(U===0n", "function primality",
                            " for(const p of SP){if(n===p)", " let d=n-1n,s=0;while", " for(const a of SP)if(", " if(n<PSI13)", "function dio", " const r=xgcd(a,b),g=r.g", " const k=c/g"],
                "adv.js": ["function crtSolve", " for(let i=0;i<eqs.length;i++){const{r,m}", "  if(first)", "  const g=gcd(M,m),diff", "  if(diff%g", "  const m2=m/g",
                           "function pellSolve", " let m=0n,d=1n", " while(h0*h0", "  m=d*a-m"],
                "m6.js": ["function jacobi", "const phiF", "const lamF", " for(let d=17n"]}
OPS = [(r"(?<![<>=!])<(?![<=])", "<="), (r"<=", "<"), (r"(?<![<>=\-])>(?![>=])", ">="), (r">=", ">"), (r"===", "!=="), (r"!==", "==="),
       (r"(?<![+\w])\+(?![+=])", "-"), (r"(?<=[\w)\]])-(?![-=>])", "+"), (r"\b0n\b", "1n"), (r"\b1n\b", "0n"), (r"\b2n\b", "1n"), (r"&&", "||"), (r"\|\|", "&&")]


def auto_mutants(n, rng):
    cands = []
    for f, starts in AUTO_REGIONS.items():
        lines = open(os.path.join(SRC, f), encoding="utf-8").read().split("\n")
        for li, line in enumerate(lines):
            if not any(line.startswith(s) for s in starts):
                continue
            for pat, rep in OPS:
                for m in re.finditer(pat, line):
                    cands.append((f, li, m.start(), m.end(), rep, line[max(0, m.start() - 25):m.end() + 25]))
    rng.shuffle(cands)
    out = []
    for k, (f, li, a, b, rep, ctx) in enumerate(cands[:n]):
        out.append((f"A{k + 1:03d}", "AUTO", f"{f}:{li + 1} '{ctx}' -> '{rep}'", ("line", f, li, a, b, rep)))
    return out, len(cands)


def materialise(edits):
    d = tempfile.mkdtemp(prefix="mc_mut_")
    for f in os.listdir(SRC):
        shutil.copy(os.path.join(SRC, f), d)
    for e in edits:
        if e[0] == "line":
            _, f, li, a, b, rep = e
            p = os.path.join(d, f); L = open(p, encoding="utf-8").read().split("\n")
            L[li] = L[li][:a] + rep + L[li][b:]; open(p, "w", encoding="utf-8").write("\n".join(L))
        else:
            f, old, new = e; p = os.path.join(d, f); s = open(p, encoding="utf-8").read()
            if s.count(old) != 1:
                raise ValueError(f"mutation anchor not unique ({s.count(old)}x) in {f}: {old[:60]}")
            open(p, "w", encoding="utf-8").write(s.replace(old, new))
    r = subprocess.run(["node", os.path.join(ROOT, "tests", "check_syntax.js")], capture_output=True, text=True,
                       env={**os.environ}, cwd=ROOT) if False else None
    for f in os.listdir(d):  # syntax check of the mutated copy
        if f.endswith(".js"):
            c = subprocess.run(["node", "--check", os.path.join(d, f)], capture_output=True)
            if c.returncode:
                shutil.rmtree(d); return None
    return d


# ----------------------------------------------------------------------------------------------------------------
# Oracles (independent Python)
# ----------------------------------------------------------------------------------------------------------------
def o_isprime(n):
    if n < 2: return False
    if n < 10 ** 7:
        if n % 2 == 0: return n == 2
        return all(n % d for d in range(3, math.isqrt(n) + 1, 2))
    if n < 2 ** 64:  # control run v1 had no branch here and raised on psi_4 = 3215031751 (oracle defect, see study)
        from differential import ref_is_prime_64
        return ref_is_prime_64(n)
    known = {PSI12: False, PSI13: False, 2 ** 61 - 1: True, 2 ** 89 - 1: True, 2 ** 107 - 1: True, 2 ** 127 - 1: True,
             2 ** 67 - 1: False, (2 ** 61 - 1) * (2 ** 31 - 1): False}
    return known[n]
def o_factor(n):
    f = {}; d = 2
    while d * d <= n:
        while n % d == 0: f[d] = f.get(d, 0) + 1; n //= d
        d += 1
    if n > 1: f[n] = f.get(n, 0) + 1
    return f
def o_phi(n): return sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1)
def o_carm(n):
    if n == 1: return 1
    us = [a for a in range(1, n + 1) if math.gcd(a, n) == 1]
    k = 1
    while any(pow(a, k, n) != 1 for a in us): k += 1
    return k
def o_jac(a, n):
    v = 1
    for p, e in o_factor(n).items():
        l = pow(a % p, (p - 1) // 2, p); l = -1 if l == p - 1 else l; v *= l ** e
    return v
def o_crt(eqs):
    L = math.lcm(*[m for _, m in eqs]); s = [x for x in range(L) if all((x - r) % m == 0 for r, m in eqs)]
    return (s[0], L) if s else None
def o_pell(D):
    y = 1
    while True:
        s = D * y * y + 1; t = math.isqrt(s)
        if t * t == s: return t, y
        y += 1
def o_inv(a, m):
    if m == 1: return 0
    return pow(a, -1, m) if math.gcd(a, m) == 1 else None
def o_dio(a, b, c):
    g = math.gcd(a, b)
    return (c == 0) if g == 0 else (c % g == 0)


# ----------------------------------------------------------------------------------------------------------------
# Strategies: each returns (tasks, checker) where checker(results) -> list of failing check descriptions
# ----------------------------------------------------------------------------------------------------------------
I = int
def ok(r): return r["ok"]
def V(r): return r["v"]
SMALLP = [p for p in range(3, 400) if o_isprime(p)]


class Plan:
    """Collects tasks and deferred checks."""
    def __init__(self): self.tasks, self.checks = [], []
    def call(self, fn, *args):
        self.tasks.append([fn, [str(a) if isinstance(a, int) else a for a in args]]); return len(self.tasks) - 1
    def check(self, desc, idxs, f): self.checks.append((desc, idxs, f))
    def evaluate(self, res):
        bad = []
        for desc, idxs, f in self.checks:
            try:
                good = f(*[res[i] for i in idxs])
            except Exception as e:
                good = False
            if not good: bad.append(desc)
        return bad


def strat_boundary():
    P = Plan()
    for a, b in [(0, 0), (0, 5), (5, 0), (-4, 6), (-7, -14), (1, 1), (2 ** 64, 2 ** 64 + 1)]:
        i = P.call("gcd", a, b); P.check(f"gcd{a, b}", [i], lambda r, a=a, b=b: ok(r) and I(V(r)) == math.gcd(a, b))
        i = P.call("xgcd", a, b)
        P.check(f"xgcd{a, b}", [i], lambda r, a=a, b=b: ok(r) and I(V(r)[0]) == math.gcd(a, b) and a * I(V(r)[1]) + b * I(V(r)[2]) == math.gcd(a, b))
    for a, m in [(3, 7), (0, 1), (5, 1), (-3, 7), (2, 4), (7, 7), (1, 2), (10, 17)]:
        i = P.call("modinv", a, m); e = o_inv(a, m)
        P.check(f"modinv{a, m}", [i], lambda r, e=e: ok(r) and (V(r) is None if e is None else I(V(r)) == e))
    for b, e, m in [(2, 10, 1000), (0, 0, 7), (5, 0, 1), (-2, 3, 7), (3, 1, 7), (7, 560, 561), (2, 2 ** 70, 2 ** 89 - 1)]:
        i = P.call("modpow", b, e, m); P.check(f"modpow{b, e, m}", [i], lambda r, b=b, e=e, m=m: ok(r) and I(V(r)) == pow(b, e, m))
    for b, e, m in [(3, -1, 7), (3, 2, 0), (3, 2, -7)]:
        i = P.call("modpow", b, e, m); P.check(f"modpow invalid {b, e, m}", [i], lambda r: not ok(r))
    for n in [0, 1, 2, 3, 4, 15, 16, 17, 2 ** 52, 2 ** 53 + 1, 2 ** 1200, 2 ** 1200 - 1]:
        i = P.call("isqrt", n); P.check(f"isqrt({n})", [i], lambda r, n=n: ok(r) and I(V(r)) == math.isqrt(n))
    for n in [-1, 0, 1, 2, 3, 4, 9, 561, 1105, 2047, 3215031751, PSI12, PSI13, 2 ** 61 - 1, 2 ** 127 - 1, 2 ** 67 - 1]:
        i = P.call("isPrime", n); P.check(f"isPrime({n})", [i], lambda r, n=n: ok(r) and V(r) == o_isprime(n))
    for n, cert in [(2 ** 61 - 1, "deterministic"), (2 ** 127 - 1, "probable"), (PSI13, "deterministic")]:
        i = P.call("primality", n); P.check(f"certainty({n})", [i], lambda r, c=cert: ok(r) and V(r) and V(r)["certainty"] == c)
    for a, b, c in [(0, 0, 0), (0, 0, 5), (0, 4, 8), (0, 4, 6), (6, 10, 14), (6, 10, 15), (-6, 10, 14), (1, -1, 0), (6, 10, -14)]:
        i = P.call("dio", a, b, c); P.check(f"dio{a, b, c}", [i], lambda r, a=a, b=b, c=c: ok(r) and V(r)["ok"] == o_dio(a, b, c) and
                                            (not V(r)["ok"] or V(r).get("all") or a * I(V(r)["x0"]) + b * I(V(r)["y0"]) == c))
    for eqs in [[[2, 3], [3, 5], [2, 7]], [[1, 4], [3, 6]], [[1, 4], [2, 6]], [[5, 1]], [[-1, 7]], [[0, 6], [0, 4]]]:
        i = P.call("crt", eqs); e = o_crt(eqs)
        P.check(f"crt{eqs}", [i], lambda r, e=e: ok(r) and ((not V(r)["ok"]) if e is None else (V(r)["ok"] and (I(V(r)["x"]), I(V(r)["M"])) == e)))
    for D in [1, 2, 4, 13, 61, 109]:
        i = P.call("pell", D); e = None if math.isqrt(D) ** 2 == D else o_pell(D) if D != 109 else (158070671986249, 15140424455100)
        P.check(f"pell({D})", [i], lambda r, e=e: ok(r) and (V(r).get("square") is True if e is None else (I(V(r)["x"]), I(V(r)["y"])) == e))
    for a, n in [(0, 1), (1, 1), (2, 7), (3, 7), (5, 15), (-1, 9), (1001, 9907), (2, 15)]:
        i = P.call("jacobi", a, n); P.check(f"jacobi{a, n}", [i], lambda r, a=a, n=n: ok(r) and V(r) == o_jac(a, n))
    for n in [1, 2, 36, 97, 1024]:
        i = P.call("phi", n); P.check(f"phi({n})", [i], lambda r, n=n: ok(r) and I(V(r)) == o_phi(n))
    for n in [1, 2, 4, 8, 16, 561]:
        i = P.call("carm", n); P.check(f"carm({n})", [i], lambda r, n=n: ok(r) and I(V(r)) == o_carm(n))
    for n, f in [(1, {}), (PSI12, {399165290221: 1, 798330580441: 1}), (2 ** 64 + 1, {274177: 1, 67280421310721: 1}), (97 * 97, {97: 2})]:
        i = P.call("factorBig", n); P.check(f"factorBig({n})", [i], lambda r, f=f: ok(r) and {I(p): e for p, e in V(r)["list"]} == f and V(r)["complete"])
    i = P.call("rsa2", 61, 53, 17, 65); P.check("rsa(61,53,17,65)", [i], lambda r: ok(r) and I(V(r)["c"]) == 2790 and I(V(r)["m2"]) == 65 and I(V(r)["d"]) == 2753)
    for p, q in [(15, 7), (9, 25), (7, 7)]:
        i = P.call("rsa2", p, q, 5, 11); P.check(f"rsa rejects {p, q}", [i], lambda r: not ok(r))
    return P


def strat_invariant():
    """Postconditions only, on the textbook inputs used by the shipped unit tests and docs."""
    P = Plan()
    for a, b in [(240, 46), (35, 22), (252, 105)]:
        i = P.call("xgcd", a, b); P.check(f"bezout{a, b}", [i], lambda r, a=a, b=b: ok(r) and a * I(V(r)[1]) + b * I(V(r)[2]) == I(V(r)[0]) and a % I(V(r)[0]) == 0 and b % I(V(r)[0]) == 0)
    i = P.call("modinv", 17, 3120); P.check("inv", [i], lambda r: ok(r) and 17 * I(V(r)) % 3120 == 1)
    i = P.call("modpow", 65, 17, 3233); j = P.call("modpow", 2790, 2753, 3233); P.check("rsa roundtrip via modpow", [i, j], lambda r, s: ok(r) and ok(s) and I(V(s)) == 65 and 0 <= I(V(r)) < 3233)
    i = P.call("dio", 35, 22, 1); P.check("dio subst", [i], lambda r: ok(r) and V(r)["ok"] and all(35 * (I(V(r)["x0"]) + t * I(V(r)["sx"])) + 22 * (I(V(r)["y0"]) + t * I(V(r)["sy"])) == 1 for t in (-1, 0, 1)))
    i = P.call("crt", [[2, 3], [3, 5], [2, 7]]); P.check("crt congruences", [i], lambda r: ok(r) and V(r)["ok"] and all((I(V(r)["x"]) - a) % m == 0 for a, m in [(2, 3), (3, 5), (2, 7)]) and 0 <= I(V(r)["x"]) < I(V(r)["M"]))
    for D in (61, 13, 2):
        i = P.call("pell", D); P.check(f"pell eq {D}", [i], lambda r, D=D: ok(r) and I(V(r)["x"]) ** 2 - D * I(V(r)["y"]) ** 2 == 1)
    i = P.call("isqrt", 10 ** 30 + 7); P.check("isqrt bracket", [i], lambda r: ok(r) and I(V(r)) ** 2 <= 10 ** 30 + 7 < (I(V(r)) + 1) ** 2)
    i = P.call("isPrime", 561); P.check("561 composite", [i], lambda r: ok(r) and V(r) is False)
    i = P.call("isPrime", 2 ** 61 - 1); P.check("M61 Fermat-consistent", [i], lambda r: ok(r) and V(r) is True)
    i = P.call("factorBig", 3233); P.check("factor product", [i], lambda r: ok(r) and math.prod(I(p) ** e for p, e in V(r)["list"]) == 3233)
    i = P.call("phi", 3233); P.check("phi range", [i], lambda r: ok(r) and 0 < I(V(r)) < 3233)
    i = P.call("rsa2", 61, 53, 17, 65); P.check("rsa round trip", [i], lambda r: ok(r) and I(V(r)["m2"]) == 65)
    return P


def rnd_inputs(rng, K):
    R = lambda bits: (lambda v: -v if rng.random() < .3 else v)(rng.getrandbits(bits))
    return dict(
        ab=[(R(rng.choice([6, 32, 128])), R(rng.choice([6, 32, 128]))) for _ in range(K)],
        am=[(R(rng.choice([6, 40, 128])), rng.getrandbits(rng.choice([3, 12, 64])) + 1) for _ in range(K)],
        bem=[(R(rng.choice([6, 64, 200])), rng.getrandbits(rng.choice([1, 6, 64])), rng.getrandbits(rng.choice([2, 12, 64, 200])) + 1) for _ in range(K)],
        n=[rng.getrandbits(rng.choice([4, 20, 52, 64, 200, 1100])) for _ in range(K)],
        prime_n=[rng.choice([rng.randrange(2, 10 ** 6), rng.getrandbits(64) | 1]) for _ in range(K)],
        abc=[(R(rng.choice([4, 8, 40])), R(rng.choice([4, 8, 40])), R(rng.choice([4, 10, 50]))) for _ in range(K)],
        crt=[[[rng.randrange(-50, 50), rng.randint(1, 30)] for _ in range(rng.randint(1, 4))] for _ in range(K)],
        D=[rng.randrange(2, 300) for _ in range(K // 3)],
        jac=[(rng.randrange(-300, 300), 2 * rng.randrange(0, 400) + 1) for _ in range(K)],
        small=[rng.randrange(1, 3000) for _ in range(K)],
        carm=[rng.randrange(1, 200) for _ in range(K // 3)],
        rsa=[(p, q, e, rng.randrange(0, p * q)) for p, q, e in ((rng.choice(SMALLP), rng.choice(SMALLP), rng.choice([5, 7, 17, 65537])) for _ in range(K)) if p != q and math.gcd(e, (p - 1) * (q - 1)) == 1])


def strat_property(K=150):
    rng = random.Random(SEED + 1); X = rnd_inputs(rng, K); P = Plan()
    for a, b in X["ab"]:
        i = P.call("gcd", a, b); P.check("gcd divides", [i], lambda r, a=a, b=b: ok(r) and I(V(r)) >= 0 and (I(V(r)) == 0) == (a == b == 0) and (I(V(r)) == 0 or (a % I(V(r)) == 0 and b % I(V(r)) == 0)))
        i = P.call("xgcd", a, b); P.check("bezout", [i], lambda r, a=a, b=b: ok(r) and a * I(V(r)[1]) + b * I(V(r)[2]) == I(V(r)[0]) and I(V(r)[0]) >= 0 and (I(V(r)[0]) == 0 or (a % I(V(r)[0]) == 0 and b % I(V(r)[0]) == 0)))
    for a, m in X["am"]:
        i = P.call("modinv", a, m); P.check("inverse", [i], lambda r, a=a, m=m: ok(r) and ((V(r) is None and math.gcd(a, m) != 1) or (V(r) is not None and 0 <= I(V(r)) < m and (a * I(V(r)) - 1) % m == 0)))
    for b, e, m in X["bem"]:
        i = P.call("modpow", b, e, m); P.check("modpow range/identities", [i], lambda r, b=b, e=e, m=m: ok(r) and 0 <= I(V(r)) < m and (e != 0 or I(V(r)) == 1 % m) and (b % m != 0 or e == 0 or I(V(r)) == 0) and (e != 1 or I(V(r)) == b % m))
    for n in X["n"]:
        i = P.call("isqrt", n); P.check("isqrt bracket", [i], lambda r, n=n: ok(r) and I(V(r)) ** 2 <= n < (I(V(r)) + 1) ** 2)
    for n in X["prime_n"]:
        i = P.call("isPrime", n)
        P.check("prime => Fermat & no small factor", [i], lambda r, n=n: ok(r) and (not V(r) or (n >= 2 and all(pow(a, n - 1, n) == 1 for a in (2, 3, 5) if n % a) and all(n % d or n == d for d in range(2, 200)))))
    for p in SMALLP[:60]:
        for q in (p, 3, 101):
            i = P.call("isPrime", p * q); P.check("product is composite", [i], lambda r: ok(r) and V(r) is False)
    for a, b, c in X["abc"]:
        i = P.call("dio", a, b, c)
        P.check("dio substitution", [i], lambda r, a=a, b=b, c=c: ok(r) and ((not V(r)["ok"] and (math.gcd(a, b) == 0 or c % math.gcd(a, b) != 0) and not (a == b == c == 0)) or (V(r)["ok"] and (V(r).get("all") or all(a * (I(V(r)["x0"]) + t * I(V(r)["sx"])) + b * (I(V(r)["y0"]) + t * I(V(r)["sy"])) == c for t in (-2, 0, 3))))))
    for eqs in X["crt"]:
        i = P.call("crt", eqs)
        P.check("crt congruences", [i], lambda r, eqs=eqs: ok(r) and (not V(r)["ok"] or (0 <= I(V(r)["x"]) < I(V(r)["M"]) and all((I(V(r)["x"]) - a) % m == 0 and I(V(r)["M"]) % m == 0 for a, m in eqs))))
    for D in X["D"]:
        i = P.call("pell", D); P.check("pell equation", [i], lambda r, D=D: ok(r) and (V(r).get("square") is True if math.isqrt(D) ** 2 == D else (I(V(r)["y"]) > 0 and I(V(r)["x"]) ** 2 - D * I(V(r)["y"]) ** 2 == 1)))
    for a, n in X["jac"]:
        i = P.call("jacobi", a, n); P.check("jacobi range/zero", [i], lambda r, a=a, n=n: ok(r) and V(r) in (-1, 0, 1) and ((V(r) == 0) == (math.gcd(a, n) != 1)))
    for n in X["small"]:
        i = P.call("phi", n); P.check("phi bounds/parity", [i], lambda r, n=n: ok(r) and 1 <= I(V(r)) <= n and (n <= 2 or I(V(r)) % 2 == 0) and (n == 1 or I(V(r)) <= n - 1))
        i = P.call("factorBig", n); P.check("factor product", [i], lambda r, n=n: ok(r) and math.prod(I(p) ** e for p, e in V(r)["list"]) == n and all(I(p) > 1 for p, _ in V(r)["list"]))
    for n in X["carm"]:
        i = P.call("carm", n); P.check("carmichael exponent", [i], lambda r, n=n: ok(r) and all(pow(a, I(V(r)), n) == 1 % n for a in range(1, min(n, 60)) if math.gcd(a, n) == 1))
    for p, q, e, m in X["rsa"]:
        i = P.call("rsa2", p, q, e, m); P.check("rsa round trip", [i], lambda r, m=m: ok(r) and I(V(r)["m2"]) == m)
    return P


def strat_metamorphic(K=150):
    rng = random.Random(SEED + 2); X = rnd_inputs(rng, K); P = Plan()
    for a, b in X["ab"][: K // 2]:
        k = rng.randint(2, 9)
        i, j, l, m_ = P.call("gcd", a, b), P.call("gcd", b, a), P.call("gcd", -a, b + 3 * a), P.call("gcd", k * a, k * b)
        P.check("gcd symmetry/sign/shift/scale", [i, j, l, m_], lambda r1, r2, r3, r4, k=k: all(map(ok, (r1, r2, r3, r4))) and V(r1) == V(r2) == V(r3) and I(V(r4)) == k * I(V(r1)))
        i, j = P.call("xgcd", a, b), P.call("xgcd", b, a); P.check("xgcd g symmetric", [i, j], lambda r1, r2: ok(r1) and ok(r2) and V(r1)[0] == V(r2)[0])
    for a, m in X["am"][: K // 2]:
        i, j = P.call("modinv", a, m), P.call("modinv", a + 5 * m, m); P.check("modinv periodic", [i, j], lambda r1, r2: ok(r1) and ok(r2) and V(r1) == V(r2))
    for b, e, m in X["bem"][: K // 2]:
        e2 = rng.getrandbits(20)
        i, j, l = P.call("modpow", b, e, m), P.call("modpow", b, e2, m), P.call("modpow", b, e + e2, m)
        P.check("modpow exponent additivity", [i, j, l], lambda r1, r2, r3, m=m: all(map(ok, (r1, r2, r3))) and I(V(r3)) == I(V(r1)) * I(V(r2)) % m)
        i, j = P.call("modpow", b, e, m), P.call("modpow", b + 7 * m, e, m); P.check("modpow base periodic", [i, j], lambda r1, r2: ok(r1) and ok(r2) and V(r1) == V(r2))
    for n in X["n"][: K // 2]:
        i, j, l = P.call("isqrt", n), P.call("isqrt", 4 * n), P.call("isqrt", n * n)
        P.check("isqrt scaling", [i, j, l], lambda r1, r2, r3, n=n: all(map(ok, (r1, r2, r3))) and I(V(r2)) in (2 * I(V(r1)), 2 * I(V(r1)) + 1) and I(V(r3)) == n)
    for n in X["prime_n"][: K // 2]:
        i, j = P.call("isPrime", n), P.call("factorBig", n)
        P.check("isPrime == single factor", [i, j], lambda r1, r2: ok(r1) and ok(r2) and V(r1) == (len(V(r2)["list"]) == 1 and V(r2)["list"][0][1] == 1))
    for a, b, c in X["abc"][: K // 2]:
        k = rng.randint(2, 6)
        i, j, l = P.call("dio", a, b, c), P.call("dio", k * a, k * b, k * c), P.call("dio", b, a, c)
        P.check("dio scale/swap invariance", [i, j, l], lambda r1, r2, r3: all(map(ok, (r1, r2, r3))) and V(r1)["ok"] == V(r2)["ok"] == V(r3)["ok"])
    for eqs in X["crt"][: K // 2]:
        i, j = P.call("crt", eqs), P.call("crt", eqs[::-1])
        P.check("crt permutation", [i, j], lambda r1, r2: ok(r1) and ok(r2) and V(r1) == V(r2))
    for a, n in X["jac"][: K // 2]:
        b = rng.randrange(-200, 200)
        i, j, l, m_ = P.call("jacobi", a, n), P.call("jacobi", b, n), P.call("jacobi", a * b, n), P.call("jacobi", a + n, n)
        P.check("jacobi multiplicative/periodic", [i, j, l, m_], lambda r1, r2, r3, r4: all(map(ok, (r1, r2, r3, r4))) and V(r3) == V(r1) * V(r2) and V(r4) == V(r1))
    for _ in range(K // 3):
        m, n = rng.randrange(1, 300), rng.randrange(1, 300)
        if math.gcd(m, n) != 1: continue
        i, j, l = P.call("phi", m), P.call("phi", n), P.call("phi", m * n)
        P.check("phi multiplicative", [i, j, l], lambda r1, r2, r3: all(map(ok, (r1, r2, r3))) and I(V(r3)) == I(V(r1)) * I(V(r2)))
        i, j, l = P.call("carm", m), P.call("carm", n), P.call("carm", m * n)
        P.check("carmichael lcm", [i, j, l], lambda r1, r2, r3: all(map(ok, (r1, r2, r3))) and I(V(r3)) == math.lcm(I(V(r1)), I(V(r2))))
        i, j, l = P.call("factorBig", m), P.call("factorBig", n), P.call("factorBig", m * n)
        P.check("factor union", [i, j, l], lambda r1, r2, r3: all(map(ok, (r1, r2, r3))) and sorted((I(p), e) for p, e in V(r3)["list"]) == sorted([(I(p), e) for p, e in V(r1)["list"]] + [(I(p), e) for p, e in V(r2)["list"]]))
    for D in X["D"][: K // 6]:
        k = rng.randint(2, 4)
        i, j = P.call("pell", D), P.call("pell", D * k * k)
        # (x, y) solves x^2 - D k^2 y^2 = 1 for D k^2  =>  (x, k y) solves it for D: the fundamental solution for D must divide-scale accordingly
        P.check("pell D·k² solution maps to D", [i, j], lambda r1, r2, D=D, k=k: ok(r1) and ok(r2) and (V(r1).get("square") or (lambda x, y: x * x - D * (k * y) ** 2 == 1)(I(V(r2)["x"]), I(V(r2)["y"])) and I(V(r1)["x"]) <= I(V(r2)["x"])))
    return P


def strat_differential(K=150):
    rng = random.Random(SEED + 3); X = rnd_inputs(rng, K); P = Plan()
    for a, b in X["ab"]:
        i = P.call("gcd", a, b); P.check("gcd==oracle", [i], lambda r, a=a, b=b: ok(r) and I(V(r)) == math.gcd(a, b))
        i = P.call("xgcd", a, b); P.check("xgcd==oracle", [i], lambda r, a=a, b=b: ok(r) and I(V(r)[0]) == math.gcd(a, b) and a * I(V(r)[1]) + b * I(V(r)[2]) == math.gcd(a, b))
    for a, m in X["am"]:
        i = P.call("modinv", a, m); e = o_inv(a, m); P.check("modinv==oracle", [i], lambda r, e=e: ok(r) and (V(r) is None if e is None else (V(r) is not None and I(V(r)) == e)))
    for b, e, m in X["bem"]:
        i = P.call("modpow", b, e, m); P.check("modpow==pow", [i], lambda r, b=b, e=e, m=m: ok(r) and I(V(r)) == pow(b, e, m))
    for n in X["n"]:
        i = P.call("isqrt", n); P.check("isqrt==math.isqrt", [i], lambda r, n=n: ok(r) and I(V(r)) == math.isqrt(n))
    sys.path.insert(0, os.path.dirname(__file__)); from differential import ref_is_prime_64
    for n in X["prime_n"]:
        i = P.call("isPrime", n); P.check("isPrime==oracle", [i], lambda r, n=n: ok(r) and V(r) == ref_is_prime_64(n))
    for a, b, c in X["abc"]:
        i = P.call("dio", a, b, c)
        P.check("dio==oracle", [i], lambda r, a=a, b=b, c=c: ok(r) and V(r)["ok"] == o_dio(a, b, c) and (not V(r)["ok"] or V(r).get("all") or (abs(I(V(r)["sx"])), abs(I(V(r)["sy"]))) == (abs(b) // math.gcd(a, b), abs(a) // math.gcd(a, b))))
    for eqs in X["crt"]:
        i = P.call("crt", eqs); e = o_crt(eqs)
        P.check("crt==bruteforce", [i], lambda r, e=e: ok(r) and ((not V(r)["ok"]) if e is None else (V(r)["ok"] and (I(V(r)["x"]), I(V(r)["M"])) == e)))
    for D in X["D"]:
        i = P.call("pell", D); e = None if math.isqrt(D) ** 2 == D else o_pell(D)
        P.check("pell==bruteforce", [i], lambda r, e=e: ok(r) and (V(r).get("square") is True if e is None else (I(V(r)["x"]), I(V(r)["y"])) == e))
    for a, n in X["jac"]:
        i = P.call("jacobi", a, n); P.check("jacobi==euler", [i], lambda r, a=a, n=n: ok(r) and V(r) == o_jac(a, n))
    for n in X["small"]:
        i = P.call("phi", n); P.check("phi==count", [i], lambda r, n=n: ok(r) and I(V(r)) == o_phi(n))
        i = P.call("factorBig", n); P.check("factor==oracle", [i], lambda r, n=n: ok(r) and {I(p): e for p, e in V(r)["list"]} == o_factor(n))
    for n in X["carm"]:
        i = P.call("carm", n); P.check("carm==bruteforce", [i], lambda r, n=n: ok(r) and I(V(r)) == o_carm(n))
    for p, q, e, m in X["rsa"]:
        i = P.call("rsa2", p, q, e, m); P.check("rsa==pow", [i], lambda r, p=p, q=q, e=e, m=m: ok(r) and I(V(r)["c"]) == pow(m, e, p * q) and I(V(r)["m2"]) == m)
    return P


def strat_exhaustive():
    P = Plan()
    for a in range(-20, 21):
        for b in range(-20, 21):
            i = P.call("xgcd", a, b); P.check("xgcd", [i], lambda r, a=a, b=b: ok(r) and I(V(r)[0]) == math.gcd(a, b) and a * I(V(r)[1]) + b * I(V(r)[2]) == math.gcd(a, b))
            i = P.call("gcd", a, b); P.check("gcd", [i], lambda r, a=a, b=b: ok(r) and I(V(r)) == math.gcd(a, b))
    for m in range(1, 31):
        for a in range(-5, 31):
            i = P.call("modinv", a, m); e = o_inv(a, m); P.check("modinv", [i], lambda r, e=e: ok(r) and (V(r) is None if e is None else (V(r) is not None and I(V(r)) == e)))
    for m in range(1, 16):
        for b in range(-3, 12):
            for e in range(0, 12):
                i = P.call("modpow", b, e, m); P.check("modpow", [i], lambda r, b=b, e=e, m=m: ok(r) and I(V(r)) == pow(b, e, m))
    for n in range(0, 3000):
        i = P.call("isqrt", n); P.check("isqrt", [i], lambda r, n=n: ok(r) and I(V(r)) == math.isqrt(n))
    for n in range(-3, 20000):
        i = P.call("isPrime", n); P.check("isPrime", [i], lambda r, n=n: ok(r) and V(r) == o_isprime(n))
    for a in range(-6, 7):
        for b in range(-6, 7):
            for c in range(-8, 9):
                i = P.call("dio", a, b, c)
                P.check("dio", [i], lambda r, a=a, b=b, c=c: ok(r) and V(r)["ok"] == o_dio(a, b, c) and (not V(r)["ok"] or V(r).get("all") or all(a * (I(V(r)["x0"]) + t * I(V(r)["sx"])) + b * (I(V(r)["y0"]) + t * I(V(r)["sy"])) == c for t in (-1, 0, 1)) and (abs(I(V(r)["sx"])), abs(I(V(r)["sy"]))) == (abs(b) // math.gcd(a, b), abs(a) // math.gcd(a, b))))
    for m1 in range(1, 10):
        for m2 in range(1, 10):
            for r1 in range(m1):
                for r2 in range(m2):
                    eqs = [[r1, m1], [r2, m2]]; i = P.call("crt", eqs); e = o_crt(eqs)
                    P.check("crt", [i], lambda r, e=e: ok(r) and ((not V(r)["ok"]) if e is None else (V(r)["ok"] and (I(V(r)["x"]), I(V(r)["M"])) == e)))
    for D in range(1, 100):
        i = P.call("pell", D); e = None if math.isqrt(D) ** 2 == D else o_pell(D)
        P.check("pell", [i], lambda r, e=e: ok(r) and (V(r).get("square") is True if e is None else (I(V(r)["x"]), I(V(r)["y"])) == e))
    for n in range(1, 60, 2):
        for a in range(0, 60):
            i = P.call("jacobi", a, n); P.check("jacobi", [i], lambda r, a=a, n=n: ok(r) and V(r) == o_jac(a, n))
    for n in range(1, 400):
        i = P.call("phi", n); P.check("phi", [i], lambda r, n=n: ok(r) and I(V(r)) == o_phi(n))
        i = P.call("factorBig", n); P.check("factor", [i], lambda r, n=n: ok(r) and {I(p): e for p, e in V(r)["list"]} == o_factor(n))
    for n in range(1, 130):
        i = P.call("carm", n); P.check("carm", [i], lambda r, n=n: ok(r) and I(V(r)) == o_carm(n))
    ps = [p for p in range(2, 40) if o_isprime(p)]
    for p in ps:
        for q in ps:
            if p == q: continue
            for e in (3, 5, 7):
                if math.gcd(e, (p - 1) * (q - 1)) != 1: continue
                i = P.call("rsa2", p, q, e, 2); P.check("rsa", [i], lambda r, p=p, q=q, e=e: ok(r) and I(V(r)["m2"]) == 2 and I(V(r)["c"]) == pow(2, e, p * q))
    for p in range(2, 40):
        for q in range(2, 40):
            if o_isprime(p) and o_isprime(q) and p != q: continue
            i = P.call("rsa2", p, q, 5, 1); P.check("rsa rejects", [i], lambda r: not ok(r))
    return P


STRATEGIES = {"boundary": strat_boundary, "invariant": strat_invariant, "property": strat_property, "metamorphic": strat_metamorphic,
              "differential": strat_differential, "exhaustive": strat_exhaustive}


def run_js(plan, srcdir):
    with tempfile.TemporaryDirectory() as d:
        ti, to = os.path.join(d, "t.json"), os.path.join(d, "o.json")
        json.dump(plan.tasks, open(ti, "w"))
        t0 = time.time()
        try:
            p = subprocess.run(["node", os.path.join(ROOT, "verification", "js_eval.js"), ti, to, srcdir], capture_output=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            return None, "timeout", time.time() - t0
        if p.returncode or not os.path.exists(to):
            return None, "crash", time.time() - t0
        return json.load(open(to)), "", time.time() - t0


def run_unit(srcdir, names_file):
    t0 = time.time()
    try:
        p = subprocess.run(["node", os.path.join(ROOT, "verification", "builtin_unit.js"), srcdir, names_file], capture_output=True, text=True, timeout=TIMEOUT * 2)
    except subprocess.TimeoutExpired:
        return None, "timeout", time.time() - t0
    try:
        return json.loads(p.stdout), "", time.time() - t0
    except Exception:
        return None, "crash", time.time() - t0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--auto", type=int, default=60); ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--only-real", action="store_true"); a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    plans = {k: f() for k, f in STRATEGIES.items()}
    print({k: (len(p.tasks), len(p.checks)) for k, p in plans.items()}, flush=True)
    # unit strategy: shipped v6.0 tests that pass headless on the reference (v7 regression tests excluded)
    ref = materialise([])
    allres, _, _ = run_unit(ref, os.devnull) if False else (json.loads(subprocess.run(["node", os.path.join(ROOT, "verification", "builtin_unit.js"), ref], capture_output=True, text=True).stdout), "", 0)
    unit_names = [n for n, v in allres.items() if v is True and not n.startswith("v7 ")]
    names_file = os.path.join(OUT, "unit_strategy_tests.json"); json.dump(unit_names, open(names_file, "w"), ensure_ascii=False, indent=0)
    print("unit tests used:", len(unit_names), flush=True)

    auto, n_cand = auto_mutants(a.auto, random.Random(SEED))
    variants = [("REF", "control", "CONTROL", "unmutated MATHCRYPT 7.0 code", [])]
    variants += [(i, "real", c, d, e) for i, c, d, e in REAL]
    if not a.only_real:
        variants += [(i, "hand", c, d, [(f, o, n)]) for i, c, d, f, o, n in HAND]
        variants += [(i, "auto", c, d, [e]) for i, c, d, e in auto]
    rows = []

    def evaluate(v):
        vid, kind, cls, desc, edits = v
        try:
            src = materialise(edits)
        except ValueError as e:
            return [dict(variant=vid, kind=kind, error_class=cls, description=desc, strategy="-", status="invalid", detected="", failing_checks="", total_checks="", seconds="", note=str(e))]
        if src is None:
            return [dict(variant=vid, kind=kind, error_class=cls, description=desc, strategy="-", status="syntax_error", detected="", failing_checks="", total_checks="", seconds="", note="mutant does not parse; excluded")]
        out = []
        try:
            res, why, dt = run_unit(src, names_file)
            if res is None:
                out.append(dict(strategy="unit", detected=True, failing_checks=why, total_checks=len(unit_names), seconds=round(dt, 2), note=why))
            else:
                bad = [n for n in unit_names if res.get(n) is not True]
                out.append(dict(strategy="unit", detected=bool(bad), failing_checks=len(bad), total_checks=len(unit_names), seconds=round(dt, 2), note="; ".join(bad[:3])))
            for k, P in plans.items():
                res, why, dt = run_js(P, src)
                if res is None:
                    out.append(dict(strategy=k, detected=True, failing_checks=why, total_checks=len(P.checks), seconds=round(dt, 2), note=why)); continue
                bad = P.evaluate(res)
                out.append(dict(strategy=k, detected=bool(bad), failing_checks=len(bad), total_checks=len(P.checks), seconds=round(dt, 2), note="; ".join(dict.fromkeys(bad[:5]))))
        finally:
            shutil.rmtree(src, ignore_errors=True)
        for o in out:
            o.update(variant=vid, kind=kind, error_class=cls, description=desc, status="ok")
        det = "".join("X" if o["detected"] else "." for o in out)
        print(f"{vid:5s} {cls:7s} {det}  {desc[:70]}", flush=True)
        return out

    t0 = time.time()
    with ThreadPoolExecutor(a.jobs) as ex:
        for r in ex.map(evaluate, variants):
            rows.extend(r)
    shutil.rmtree(ref, ignore_errors=True)
    fields = ["variant", "kind", "error_class", "description", "strategy", "status", "detected", "failing_checks", "total_checks", "seconds", "note"]
    with open(os.path.join(OUT, "verification_raw_data.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader()
        for r in rows: w.writerow({k: r.get(k, "") for k in fields})
    json.dump({"seed": SEED, "timeout_s": TIMEOUT, "auto_candidates": n_cand, "auto_sampled": len(auto), "hand": len(HAND), "real": len(REAL),
               "unit_tests": len(unit_names), "strategy_sizes": {k: {"calls": len(p.tasks), "checks": len(p.checks)} for k, p in plans.items()},
               "seconds": round(time.time() - t0, 1), "node": subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip(),
               "python": sys.version.split()[0]}, open(os.path.join(OUT, "mutation_study_meta.json"), "w"), indent=1)
    print("done in", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
