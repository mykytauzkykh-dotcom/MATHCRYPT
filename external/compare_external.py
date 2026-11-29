#!/usr/bin/env python3
"""Phase 2 task 4 — comparison of MATHCRYPT with SymPy, PARI/GP and SageMath on identical inputs.

Steps
  1. `export`  : writes external/inputs.json (fixed seed) and external/mathcrypt_outputs.json, computed by the
                 shipped JavaScript code through verification/js_eval.js (needs Node.js).
  2. `run --tool sympy|pari|gp|sage|selftest` : evaluates the same inputs with the external system, records versions,
                 per-function agreement and timings in external/results/<tool>_*.{csv,json}.
     * sympy : `import sympy`
     * pari  : `import cypari2` (Linux/WSL/macOS)
     * gp    : the `gp` executable (Windows installer or apt), via one generated GP script
     * sage  : run with `sage -python external/compare_external.py run --tool sage`
     * selftest : Python built-ins only; checks the plumbing of this script (NOT an external comparison).
  A tool that cannot be imported produces a JSON record {"available": false, "reason": ...}. No numbers are written
  for it. Nothing is ever fabricated.

The functions compared are those whose mathematical specification is identical in all systems:
gcd, extended gcd (Bezout identity only — coefficient normalisation differs between systems), modular inverse,
modular power, primality (as boolean), Jacobi symbol, Euler phi, Carmichael lambda, integer square root, CRT.
"""
import argparse, csv, json, math, os, platform, random, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SEED = 20261128
RES = os.path.join(HERE, "results")
# PARI isprime / Sage is_prime PROVE primality (APR-CL / ECPP), which can take minutes for 2048-bit numbers.
# Above PROVE_BITS the BPSW test (ispseudoprime / is_pseudoprime) is used instead and the record says so.
PROVE_BITS = 512


# ------------------------------------------------------------------ inputs
def make_inputs():
    rng = random.Random(f"{SEED}:external")
    R = lambda b: rng.getrandbits(b) | (1 << (b - 1))
    I = {}
    I["gcd"] = [[str(R(b)), str(R(b))] for b in (32, 64, 256, 1024, 2048) for _ in range(40)]
    I["xgcd"] = I["gcd"][:]
    I["modinv"] = []
    for b in (32, 64, 256, 1024, 2048):
        for _ in range(40):
            m = R(b) | 1; a = rng.randrange(1, m)
            I["modinv"].append([str(a), str(m)])
    I["modpow"] = [[str(R(b)), str(R(b)), str(R(b) | 1)] for b in (32, 64, 256, 1024, 2048) for _ in range(20)]
    fx = json.load(open(os.path.join(ROOT, "tests", "refs", "phase2_lucas_fixture.json")))
    prim = [c["n"] for c in fx["cases"]] + [str(R(b) | 1) for b in (64, 128, 256, 512) for _ in range(25)]
    prim += ["561", "1105", "3215031751", "318665857834031151167461", "3317044064679887385961981",
             str(2 ** 61 - 1), str(2 ** 89 - 1), str(2 ** 127 - 1), str(2 ** 67 - 1)]
    I["isPrime"] = [[n] for n in prim]
    I["jacobi"] = [[str(rng.randrange(-10 ** 6, 10 ** 6)), str(2 * rng.randrange(1, 10 ** 9) + 1)] for _ in range(300)]
    I["phi"] = [[str(rng.randrange(1, 10 ** 9))] for _ in range(200)]
    I["carm"] = [[str(rng.randrange(1, 10 ** 7))] for _ in range(200)]
    I["isqrt"] = [[str(rng.getrandbits(b))] for b in (10, 64, 1100, 3000) for _ in range(25)]
    I["crt"] = [[[[str(rng.randrange(0, m)), str(m)] for m in (rng.randrange(2, 10 ** 6) for _ in range(3))]] for _ in range(200)]
    # ---- Phase 4 additions (appended; the inputs above are unchanged) ----
    def prime(bits):
        while True:
            p = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
            if _is_prime64(p): return p
    fac = [rng.randrange(2, 2 ** 40) for _ in range(40)]
    fac += [prime(rng.randint(20, 31)) * prime(rng.randint(20, 31)) for _ in range(40)]
    fac += [prime(rng.randint(3, 12)) ** rng.randint(2, 5) for _ in range(20)]
    fac += [math.prod(rng.choice([2, 3, 5, 7, 11, 13, 101, 65537]) for _ in range(rng.randint(2, 12))) for _ in range(20)]
    I["factor"] = [[str(n)] for n in fac]
    I["primroots"] = [[str(n)] for n in sorted(set([2, 3, 4, 5, 6, 8, 9, 12, 15, 16, 18, 25, 27, 49, 50, 54, 98, 121, 242, 243, 343, 361, 486, 529]
                                                 + [rng.randrange(7, 600) for _ in range(76)]))]
    I["primroots_n1"] = [["1"]]
    I["pell"] = [[str(D)] for D in sorted(set([2, 3, 5, 13, 29, 46, 61, 109, 151, 166, 181, 277, 409, 421, 541, 661, 991]
                                             + [D for D in (rng.randrange(2, 600) for _ in range(140)) if math.isqrt(D) ** 2 != D]))]
    return I


def _is_prime64(n):
    """Deterministic Miller-Rabin for n < 3.3e24 (first 13 prime bases); used only to BUILD inputs."""
    if n < 2: return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41):
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41):
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True


NEW_FNS = {"factor": "factorBig", "primroots": "primRoots", "primroots_n1": "primRoots", "pell": "pell"}


def cmd_export(a):
    I = make_inputs()
    json.dump(I, open(os.path.join(HERE, "inputs.json"), "w"))
    res = {}
    for evaluator, keys in (("js_eval.js", [k for k in I if k not in NEW_FNS]), ("phase3/field_eval.js", [k for k in I if k in NEW_FNS])):
        tasks, idx = [], []
        for fn in keys:
            for args in I[fn]:
                tasks.append([NEW_FNS.get(fn, fn), args]); idx.append(fn)
        with tempfile.TemporaryDirectory() as d:
            ti, to = os.path.join(d, "t.json"), os.path.join(d, "o.json")
            json.dump(tasks, open(ti, "w"))
            subprocess.run(["node", os.path.join(ROOT, "verification", evaluator), ti, to], check=True)
            out = json.load(open(to))
        for fn, r in zip(idx, out):
            res.setdefault(fn, []).append(r)
    json.dump({"node": subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip(), "outputs": res},
              open(os.path.join(HERE, "mathcrypt_outputs.json"), "w"))
    print({k: len(v) for k, v in I.items()})


# ------------------------------------------------------------------ tool adapters
def adapter(tool):
    if tool == "selftest":
        def carm(n):
            if n == 1: return 1
            us = None
            fac, m, d = {}, n, 2
            while d * d <= m:
                while m % d == 0: fac[d] = fac.get(d, 0) + 1; m //= d
                d += 1
            if m > 1: fac[m] = fac.get(m, 0) + 1
            L = 1
            for p, e in fac.items():
                l = (2 ** (e - 2) if e >= 3 else (1 if e == 1 else 2)) if p == 2 else (p - 1) * p ** (e - 1)
                L = L * l // math.gcd(L, l)
            return L
        def phi(n):
            r, m, d = n, n, 2
            while d * d <= m:
                if m % d == 0:
                    while m % d == 0: m //= d
                    r -= r // d
                d += 1
            if m > 1: r -= r // m
            return r
        def jac(a, n):
            a %= n; t = 1
            while a:
                while a % 2 == 0:
                    a //= 2
                    if n % 8 in (3, 5): t = -t
                a, n = n, a
                if a % 4 == 3 and n % 4 == 3: t = -t
                a %= n
            return t if n == 1 else 0
        sys.path.insert(0, os.path.join(ROOT, "verification", "phase2")); sys.path.insert(0, os.path.join(ROOT, "verification"))
        from lucas_expansion import oracle_primality_spec
        return "python-builtins " + platform.python_version(), dict(
            gcd=math.gcd, xgcd=math.gcd, modinv=lambda a, m: pow(a, -1, m), modpow=pow,
            isPrime=lambda n: oracle_primality_spec(n)[0], jacobi=jac, phi=phi, carm=carm, isqrt=math.isqrt, crt=lambda eqs: _crt_brute(eqs),
            factor=_py_factor, primroots=lambda n: _py_primroots(n, phi), pell=_py_pell)
    if tool == "sympy":
        import sympy
        from sympy.ntheory.modular import crt as scrt
        return "SymPy " + sympy.__version__, dict(
            gcd=lambda a, b: int(sympy.igcd(a, b)), xgcd=lambda a, b: int(sympy.igcdex(a, b)[2]),  # Phase 4 fix: sympy.gcdex is the POLYNOMIAL gcdex (gcd 1 over QQ)
            modinv=lambda a, m: int(sympy.mod_inverse(a, m)), modpow=lambda b, e, m: int(pow(sympy.Integer(b), e, m)),
            isPrime=lambda n: bool(sympy.isprime(n)), jacobi=lambda a, n: int(sympy.jacobi_symbol(a, n)),
            phi=lambda n: int(sympy.totient(n)), carm=lambda n: int(sympy.reduced_totient(n)),
            isqrt=lambda n: int(sympy.integer_nthroot(n, 2)[0]),
            crt=lambda eqs: (lambda r: None if r is None else (int(r[0]), int(r[1])))(scrt([m for _, m in eqs], [x for x, _ in eqs])),
            factor=lambda n: sorted((int(p), int(e)) for p, e in sympy.factorint(n).items()),
            primroots=lambda n: _primroots_with(n, lambda m: int(sympy.totient(m)), lambda a, m: int(sympy.n_order(a, m)),
                                                lambda m: _sympy_has_primroot(sympy, m)),
            pell=lambda D: (lambda sol: (int(sol[0][0]), int(sol[0][1])))(_sympy_diop_DN()(D, 1)))
    if tool == "pari":
        import cypari2
        pari = cypari2.Pari(); pari.allocatemem(2 * 10 ** 9)
        P = lambda s: pari(s)
        for line in GP_PRELUDE_FUNCS.strip().split("\n"): pari(line)
        def crt(eqs):
            try:
                v = P("chinese([" + ",".join(f"Mod({x},{m})" for x, m in eqs) + "])")
                return int(P(f"lift({v})")), int(P(f"({v}).mod"))
            except cypari2.PariError:
                return None
        return "PARI/GP " + str(P("version()")), dict(
            gcd=lambda a, b: int(P(f"gcd({a},{b})")),
            xgcd=lambda a, b: int(P(f"gcdext({a},{b})")[2]),
            modinv=lambda a, m: int(P(f"lift(Mod({a},{m})^-1)")), modpow=lambda b, e, m: int(P(f"lift(Mod({b},{m})^{e})")),
            isPrime=lambda n: bool(int(P(f"isprime({n})" if n.bit_length() <= PROVE_BITS else f"ispseudoprime({n})"))),
            jacobi=lambda a, n: int(P(f"kronecker({a},{n})")),
            phi=lambda n: int(P(f"eulerphi({n})")), carm=lambda n: int(P(f"my(c=znstar({n}).cyc);if(#c,c[1],1)")),
            isqrt=lambda n: int(P(f"sqrtint({n})")), crt=crt,
            factor=lambda n: _parse_fac(str(P(f"mcFac({n})"))),
            primroots=lambda n: _parse_roots(str(P(f"mcRoots({n})"))), pell=lambda D: tuple(int(t) for t in str(P(f"mcPell({D})")).split()))
    if tool == "gp":
        return _gp_adapter()
    if tool == "sage":
        from sage.all import gcd, xgcd, inverse_mod, power_mod, is_prime, is_pseudoprime, kronecker, factor, Mod, primitive_root, pari, euler_phi, carmichael_lambda, isqrt, CRT_list, version
        for line in GP_PRELUDE_FUNCS.strip().split("\n"): pari(line)
        def crt(eqs):
            try:
                x = CRT_list([int(r) for r, _ in eqs], [int(m) for _, m in eqs]); M = 1
                for _, m in eqs: M = M * m // math.gcd(M, m)
                return int(x) % M, M
            except ValueError:
                return None
        return version(), dict(gcd=lambda a, b: int(gcd(a, b)), xgcd=lambda a, b: int(xgcd(a, b)[0]),
                               modinv=lambda a, m: int(inverse_mod(a, m)), modpow=lambda b, e, m: int(power_mod(b, e, m)),
                               isPrime=lambda n: bool(is_prime(n) if n.bit_length() <= PROVE_BITS else is_pseudoprime(n)), jacobi=lambda a, n: int(kronecker(a, n)),
                               phi=lambda n: int(euler_phi(n)), carm=lambda n: int(carmichael_lambda(n)),
                               isqrt=lambda n: int(isqrt(n)), crt=crt,
                               factor=lambda n: sorted((int(p), int(e)) for p, e in factor(n)),
                               primroots=lambda n: _primroots_with(n, lambda m: int(euler_phi(m)), lambda a, m: int(Mod(a, m).multiplicative_order()),
                                                                   lambda m: _sage_has_primroot(primitive_root, m)),
                               # Sage has no separate Pell solver; PARI's quadunit is used through Sage, so this row is NOT independent of PARI
                               pell=lambda D: tuple(int(t) for t in str(pari(f"mcPell({D})")).split()))
    raise ValueError(tool)


GP_PRELUDE_FUNCS = """mcCarm(n) = my(c = znstar(n).cyc); if(#c, c[1], 1);
mcInv(a, m) = iferr(lift(Mod(a, m)^-1), E, "ERR");
mcCrt(L) = iferr(my(v = chinese(L)); Str(lift(v), " ", v.mod), E, "NONE");
mcFac(n) = my(f = factor(n)); Str(f[,1]~, " ", f[,2]~);
mcRoots(n) = my(p = eulerphi(n), r = List()); for(g = if(n > 1, 1, 0), n - 1, if(gcd(g, n) == 1 && znorder(Mod(g, n)) == p, listput(r, g))); Str(iferr(znprimroot(n); 1, E, 0), " ", p, " ", Vec(r));
mcPell(D) = my(u = quadunit(4 * D)); if(norm(u) == -1, u = u^2); Str(abs(real(u)), " ", abs(imag(u)));
"""
GP_PRELUDE = "default(parisizemax, 2000000000);\n" + GP_PRELUDE_FUNCS


def _gp_adapter():
    """PARI/GP through the `gp` executable (works with the Windows installer and with `apt install pari-gp`).
    All inputs are evaluated in one generated GP script; results are looked up by input."""
    import shutil
    exe = os.environ.get("GP_EXE") or shutil.which("gp") or shutil.which("gp.exe")
    if not exe:
        raise FileNotFoundError("gp executable not found (set GP_EXE or put gp on PATH)")
    I = json.load(open(os.path.join(HERE, "inputs.json")))
    lines, keys = [], []
    for fn, L in I.items():
        for args in L:
            if fn == "crt":
                eqs = [(int(r), int(m)) for r, m in args[0]]
                mods = ",".join(f"Mod({r},{m})" for r, m in eqs)
                e = f"mcCrt([{mods}])"
                keys.append((fn, tuple(eqs)))
            else:
                A = [int(x) for x in args]; a = A
                T = {"gcd": lambda: f"gcd({a[0]},{a[1]})", "xgcd": lambda: f"gcdext({a[0]},{a[1]})[3]",
                     "modinv": lambda: f"mcInv({a[0]},{a[-1]})", "modpow": lambda: f"lift(Mod({a[0]},{a[2]})^{a[1]})",
                     "isPrime": lambda: f"isprime({a[0]})" if a[0].bit_length() <= PROVE_BITS else f"ispseudoprime({a[0]})",
                     "jacobi": lambda: f"kronecker({a[0]},{a[1]})", "phi": lambda: f"eulerphi({a[0]})",
                     "carm": lambda: f"mcCarm({a[0]})", "isqrt": lambda: f"sqrtint({a[0]})",
                     "factor": lambda: f"mcFac({a[0]})", "primroots": lambda: f"mcRoots({a[0]})",
                     "primroots_n1": lambda: f"mcRoots({a[0]})", "pell": lambda: f"mcPell({a[0]})"}
                e = T[fn]()
                keys.append((fn, tuple(A)))
            lines.append(f"print({e});")
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as fh:
        fh.write(GP_PRELUDE + "\n".join(lines) + "\nquit;\n"); script = fh.name
    ver = subprocess.run([exe, "-q", "-f"], input="print(version());quit;", capture_output=True, text=True).stdout.strip()
    out = subprocess.run([exe, "-q", "-f", script], capture_output=True, text=True, timeout=7200).stdout.split("\n")
    out = [o.strip() for o in out if o.strip() and not o.startswith("  ***")]
    if len(out) != len(keys):
        raise RuntimeError(f"gp produced {len(out)} lines for {len(keys)} inputs")
    table = dict(zip(keys, out))
    def look(fn):
        def f(*A):
            v = table[(fn, tuple(A[0]) if fn == "crt" else tuple(A))]
            if fn == "crt":
                return None if v == "NONE" else tuple(int(t) for t in v.split())
            if fn == "modinv" and v == "ERR":
                raise ZeroDivisionError("not invertible")
            if fn == "factor": return _parse_fac(v)
            if fn in ("primroots", "primroots_n1"): return _parse_roots(v)
            if fn == "pell": return tuple(int(t) for t in v.split())
            return int(v)
        return f
    return "PARI/GP " + ver + " (gp executable)", {k: look(k) for k in I}


def _parse_fac(v):
    """'[2, 3] [1, 2]' -> [(2, 1), (3, 2)]"""
    import re
    vecs = re.findall(r"\[([^\]]*)\]", v)
    ps = [int(t) for t in vecs[0].split(",") if t.strip()]; es = [int(t) for t in vecs[1].split(",") if t.strip()]
    return sorted(zip(ps, es))


def _parse_roots(v):
    """'1 4 [2, 3]' -> (True, 4, [2, 3])"""
    head, _, vec = v.partition("[")
    ex, ph = head.split()[:2]
    return bool(int(ex)), int(ph), sorted(int(t) for t in vec.rstrip("]").split(",") if t.strip())


def _primroots_with(n, totient, order, has_root):
    """(exists, phi, sorted list of all primitive roots) computed ONLY with the external tool's own functions.
    Roots are enumerated over [1, n) (over [0, 1) for n = 1); a root is a unit whose multiplicative order is phi(n)."""
    p = totient(n)
    rng = range(0, 1) if n == 1 else range(1, n)
    roots = sorted(g for g in rng if math.gcd(g, n) == 1 and order(g, n) == p)
    return has_root(n), p, roots


def _sympy_diop_DN():
    try:
        from sympy.solvers.diophantine.diophantine import diop_DN
    except ImportError:
        from sympy.solvers.diophantine import diop_DN
    return diop_DN


def _sympy_has_primroot(sympy, n):
    from sympy.ntheory.residue_ntheory import primitive_root
    try:
        return primitive_root(n) is not None
    except ValueError:
        return False


def _sage_has_primroot(primitive_root, n):
    try:
        primitive_root(n); return True
    except ValueError:
        return False


def _py_factor(n):
    """Self-test oracle: Pollard rho + deterministic Miller-Rabin (independent of MATHCRYPT's code)."""
    f = {}
    def rho(m):
        if m % 2 == 0: return 2
        for c in range(1, 50):
            x = y = 2; d = 1
            while d == 1:
                x = (x * x + c) % m; y = (y * y + c) % m; y = (y * y + c) % m; d = math.gcd(abs(x - y), m)
            if d != m: return d
        raise RuntimeError("rho failed")
    st = [n]
    while st:
        m = st.pop()
        if m == 1: continue
        if _is_prime64(m): f[m] = f.get(m, 0) + 1; continue
        d = rho(m); st += [d, m // d]
    return sorted(f.items())


def _py_primroots(n, phi):
    def order(a, m):
        k, x = 1, a % m
        while x != 1 % m: x = x * a % m; k += 1
        return k
    def exists(m):                       # textbook criterion: m in {1, 2, 4} or p^k or 2p^k with p an odd prime
        if m in (1, 2, 4): return True
        if m % 4 == 0: return False
        q = m // 2 if m % 2 == 0 else m
        ps = {p for p, _ in _py_factor(q)}
        return len(ps) == 1 and 2 not in ps
    return _primroots_with(n, phi, order, exists)


def _py_pell(D):
    a0 = math.isqrt(D); m, d, a = 0, 1, a0; h1, h0, k1, k0 = 1, a0, 0, 1
    while h0 * h0 - D * k0 * k0 != 1:
        m = d * a - m; d = (D - m * m) // d; a = (a0 + m) // d
        h1, h0 = h0, a * h0 + h1; k1, k0 = k0, a * k0 + k1
    return h0, k0


def _crt_brute(eqs):
    x, M = 0, 1
    for r, m in eqs:                       # incremental search, independent of MATHCRYPT's Bezout merge
        g = math.gcd(M, m)
        if (r - x) % g: return None
        L = M // g * m
        while x % m != r % m: x += M
        x %= L; M = L
    return x, M


def compare(fn, args, mc, ext):
    """Return (agree, note, external_value). Only mathematically specified quantities are compared."""
    A = [int(x) if isinstance(x, str) else x for x in args]
    if not mc["ok"]:
        return False, "MATHCRYPT error: " + mc["err"], None
    v = mc["v"]
    if fn == "xgcd":
        g, x, y = (int(t) for t in v); e = ext(*A)
        return (g == abs(int(e)) and A[0] * x + A[1] * y == g), "", int(e)      # gcd value + Bezout identity
    if fn == "crt":
        eqs = [(int(r), int(m)) for r, m in args[0]]; e = ext(eqs)
        if e is None: return (not v["ok"]), "", None
        return (v["ok"] and (int(v["x"]), int(v["M"])) == e), "", list(e)
    if fn == "modinv":                     # non-invertible: MATHCRYPT returns null, other systems raise
        try:
            e = ext(*A)
        except Exception as ex:
            e = None; note = f"external raised {type(ex).__name__}"
        else:
            note = ""
        return ((v is None) if e is None else (v is not None and int(v) == int(e))), note, (None if e is None else int(e))
    if fn == "factor":
        e = ext(A[0]); got = sorted((int(p), int(k)) for p, k in v["list"])
        if not v["complete"]:
            return False, "MATHCRYPT reported an INCOMPLETE factorisation", [list(t) for t in e]
        return got == e, "", [list(t) for t in e]
    if fn in ("primroots", "primroots_n1"):
        ex, ph, roots = ext(A[0])
        if not v.get("exists"):
            return (not ex), "", [ex, ph, roots]
        mine = sorted(int(r) for r in v["roots"])
        ok = ex and int(v["phi"]) == ph and mine == roots and int(v["count"]) == len(roots)
        return ok, "" if ok else f"MATHCRYPT exists={v['exists']} phi={v['phi']} count={v['count']} roots={mine[:8]}", [ex, ph, roots]
    if fn == "pell":
        e = ext(A[0])
        return (int(v["x"]), int(v["y"])) == tuple(e), "", list(e)
    e = ext(*A)
    if fn == "isPrime": return (v == bool(e)), "", bool(e)
    return (int(v) == int(e)), "", int(e)


def cmd_run(a):
    os.makedirs(RES, exist_ok=True)
    import hashlib
    rec = {"tool": a.tool, "python": platform.python_version(), "platform": platform.platform(), "prove_bits": PROVE_BITS,
           "inputs_sha256": hashlib.sha256(open(os.path.join(HERE, "inputs.json"), "rb").read()).hexdigest(),
           "mathcrypt_outputs_sha256": hashlib.sha256(open(os.path.join(HERE, "mathcrypt_outputs.json"), "rb").read()).hexdigest(),
           "date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        version, F = adapter(a.tool)
    except Exception as e:                                     # tool unavailable -> record, no numbers
        rec.update(available=False, reason=f"{type(e).__name__}: {e}")
        json.dump(rec, open(os.path.join(RES, f"{a.tool}_status.json"), "w"), indent=1)
        print(rec); return 2
    I = json.load(open(os.path.join(HERE, "inputs.json")))
    MC = json.load(open(os.path.join(HERE, "mathcrypt_outputs.json")))["outputs"]
    rows, raw, raw_all = [], [], []
    for fn, L in I.items():
        ext = F.get(fn) or (F.get("primroots") if fn == "primroots_n1" else None)
        if ext is None:
            rows.append(dict(function=fn, cases=len(L), agree="", disagree="", skipped=len(L), ext_seconds="", note="not supported by adapter")); continue
        ag = dis = 0; t0 = time.perf_counter()
        for args, mc in zip(L, MC[fn]):
            try:
                ok, note, ev = compare(fn, args, mc, ext)
            except Exception as e:
                ok, note, ev = False, f"external/adapter error {type(e).__name__}: {e}", None
            raw_all.append({"function": fn, "args": args, "mathcrypt": mc, "external": ev, "agree": ok, "note": note})
            ag += ok; dis += not ok
            if not ok: raw.append(dict(function=fn, args=json.dumps(args)[:200], mathcrypt=json.dumps(mc)[:200], note=note))
        rows.append(dict(function=fn, cases=len(L), agree=ag, disagree=dis, skipped=0,
                         ext_seconds=round(time.perf_counter() - t0, 3), note=""))
    rec.update(available=True, version=version, totals={"cases": sum(r["cases"] for r in rows), "disagree": sum(r["disagree"] or 0 for r in rows)})
    with open(os.path.join(RES, f"{a.tool}_agreement.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    json.dump({"status": rec, "disagreements": raw[:500]}, open(os.path.join(RES, f"{a.tool}_status.json"), "w"), indent=1)
    with open(os.path.join(RES, f"{a.tool}_raw.jsonl"), "w") as fh:          # every case: inputs, both outputs, verdict
        for r in raw_all: fh.write(json.dumps(r, default=str) + "\n")
    print(rec)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("--tool", default="selftest")
    a = ap.parse_args()
    sys.exit({"export": cmd_export, "run": cmd_run}[a.cmd](a) or 0)
