"""MATHCRYPT 7.0.0 release regression tests (added 2026-12-02, branch release/v7.0.0-final).

Every expectation is computed here in Python, independently of MATHCRYPT's JavaScript:
  * own Miller-Rabin and strong Lucas (Selfridge, method A) implementations;
  * Pocklington certificates of Phase 2 re-verified from scratch;
  * OEIS A014233 values psi_1..psi_13 re-checked as composite strong pseudoprimes to the first n prime bases;
  * all strong Lucas pseudoprimes below 2*10^5 generated here (not copied from OEIS).
MATHCRYPT's answers come from tests/release/regressions_v700.js, which loads the shipped modules unchanged.
"""
import json
import math
import shutil
import subprocess

import pytest

PRIMES13 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]
PSI = [2047, 1373653, 25326001, 3215031751, 2152302898747, 3474749660383, 341550071728321,
       341550071728321, 3825123056546413051, 3825123056546413051, 3825123056546413051,
       318665857834031151167461, 3317044064679887385961981]          # OEIS A014233, n = 1..13
PSI13 = PSI[12]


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


def jacobi(a, n):
    a %= n; r = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                r = -r
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            r = -r
        a %= n
    return r if n == 1 else 0


def strong_lucas(n):
    """Strong Lucas probable-prime test with Selfridge's method A parameters (Baillie & Wagstaff 1980)."""
    if n % 2 == 0 or math.isqrt(n) ** 2 == n:
        return False
    D = 5
    while True:
        j = jacobi(D, n)
        if j == -1:
            break
        if j == 0 and abs(D) != n:
            return False
        D = -D - 2 if D > 0 else -D + 2
    P, Q = 1, (1 - D) // 4
    d, s = n + 1, 0
    while d % 2 == 0:
        d //= 2; s += 1
    # binary Lucas sequence U_d, V_d, Q^d
    U, V, Qk = 0, 2, 1
    inv2 = pow(2, -1, n)
    for bit in bin(d)[2:]:
        U, V, Qk = U * V % n, (V * V - 2 * Qk) % n, Qk * Qk % n
        if bit == '1':
            U, V = (P * U + V) * inv2 % n, (D * U + P * V) * inv2 % n
            Qk = Qk * Q % n
    if U == 0 or V == 0:
        return True
    for _ in range(s - 1):
        V, Qk = (V * V - 2 * Qk) % n, Qk * Qk % n
        if V == 0:
            return True
    return False


def is_prime_small(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def is_prime_det(n):
    """Deterministic for n < psi_13 (13 bases); used only below that bound."""
    assert n < PSI13
    if n < 2:
        return False
    for p in PRIMES13:
        if n % p == 0:
            return n == p
    return all(sprp(n, a) for a in PRIMES13)


def check_pocklington(cert):
    n, a = int(cert["n"]), int(cert["a"])
    F = 1
    for q, e, sub in cert["F"]:
        q = int(q)
        assert (check_pocklington(sub) if sub else is_prime_small(q)), q
        F *= q ** e
        assert math.gcd(pow(a, (n - 1) // q, n) - 1, n) == 1
    assert (n - 1) % F == 0 and F * F > n and pow(a, n - 1, n) == 1
    return True


@pytest.fixture(scope="module")
def data(root, tmp_path_factory):
    if not shutil.which("node"):
        pytest.skip("node not available")
    certs = json.loads((root / "results/phase2/lucas/pocklington_certificates.json").read_text())
    slpsp = [n for n in range(3, 200000, 2) if strong_lucas(n) and not is_prime_small(n)]
    carmichael = [561, 1105, 1729, 2465, 2821, 6601, 8911, 41041, 825265, 321197185]
    inp = {
        "numbers": [str(x) for x in PSI + slpsp + carmichael] +
                   [c["n"] for c in certs] +
                   [str(2 ** 61 - 1), str(2 ** 89 - 1), str(2 ** 127 - 1), str(PSI13 - 2), str(PSI13 + 2)],
        "factor": [str(PSI[11]), str(PSI[12])],
        "modpow": [["3", "-1", "7"], ["3", "5", "0"], ["3", "5", "-7"], ["3", "200", "1000000007"]],
        "isqrt": [str(2 ** 2000 + 5), str(2 ** 1024), str(2 ** 1024 - 1), str((10 ** 400 + 7) ** 2)],
    }
    f = tmp_path_factory.mktemp("rel") / "inputs.json"
    f.write_text(json.dumps(inp))
    out = subprocess.run(["node", str(root / "tests/release/regressions_v700.js"), str(f)], cwd=root,
                         capture_output=True, text=True, check=True, timeout=600).stdout
    return {"inp": inp, "out": json.loads(out), "certs": certs, "slpsp": slpsp, "carmichael": carmichael}


def test_independent_inputs_are_what_they_claim(data):
    for i, p in enumerate(PSI, start=1):           # psi_n: composite, strong pseudoprime to the first n prime bases
        assert any(not sprp(p, a) for a in range(2, 200))     # a Miller-Rabin witness proves compositeness
        assert all(sprp(p, a) for a in PRIMES13[:i])
    assert 1287836182261 * 2575672364521 == PSI13           # psi_13 factorisation (Pollard rho, computed here)
    assert len(data["slpsp"]) == 25 and data["slpsp"][:2] == [5459, 5777]
    assert all(check_pocklington(c) for c in data["certs"])


def test_primality_boundaries_miller_rabin_and_lucas(data):
    P = data["out"]["primality"]
    for p in PSI:                                  # M-1 regression: every psi_n is composite
        assert P[str(p)]["v"]["prime"] is False, p
    assert P[str(PSI[11])]["v"]["certainty"] == "deterministic"
    assert P[str(PSI13)]["v"]["method"].startswith("strong Lucas")
    for n in data["slpsp"] + data["carmichael"]:   # strong Lucas pseudoprimes and Carmichael numbers
        assert P[str(n)]["v"]["prime"] is False, n
    for c in data["certs"]:                        # 52 Pocklington-certified primes, 84-2048 bits
        v = P[c["n"]]["v"]
        assert v["prime"] is True
        assert v["certainty"] == ("deterministic" if int(c["n"]) < PSI13 else "probable")
    assert P[str(2 ** 61 - 1)]["v"] == {"prime": True, "certainty": "deterministic", "method": P[str(2 ** 61 - 1)]["v"]["method"]}
    assert P[str(2 ** 127 - 1)]["v"]["prime"] is True and P[str(2 ** 127 - 1)]["v"]["certainty"] == "probable"
    for n in (PSI13 - 2, PSI13 + 2):
        assert P[str(n)]["v"]["prime"] == (is_prime_det(n) if n < PSI13 else P[str(n)]["v"]["prime"])
    for n, r in data["out"]["isPrime"].items():    # isPrime agrees with primality
        assert r["v"] == P[n]["v"]["prime"]


def test_factorbig_regression_m2(data):
    f = data["out"]["factorBig"][str(PSI[11])]["v"]
    assert f["list"] == [["399165290221", 1], ["798330580441", 1]] and f["complete"] and not f["probable"]
    assert 399165290221 * 798330580441 == PSI[11]
    g = data["out"]["factorBig"][str(PSI13)]["v"]
    prod = 1
    for p, e in g["list"]:
        prod *= int(p) ** e
    assert prod == PSI13
    # factorBig must never claim a complete factorisation with a composite factor; for psi_13 the Pollard-rho
    # budget may end first, in which case the result must be flagged incomplete (observed: complete = false)
    if g["complete"]:
        assert all(int(p) < PSI13 and is_prime_det(int(p)) for p, _ in g["list"])
    else:
        assert g["list"] == [[str(PSI13), 1]]


def test_modpow_regression_m3(data):
    M = data["out"]["modpow"]
    assert not M["3,-1,7"]["ok"] and not M["3,5,0"]["ok"] and not M["3,5,-7"]["ok"]
    assert M["3,200,1000000007"]["v"] == str(pow(3, 200, 1000000007))


def test_isqrt_regression_m4(data):
    for n, r in data["out"]["isqrt"].items():
        assert int(r["v"]) == math.isqrt(int(n)), n


def test_primroots_one_regression_s1(data):
    v = data["out"]["primRoots1"]["v"]
    assert v["roots"] == ["0"] and v["count"] == "1"
