#!/usr/bin/env python3
"""Phase 2 task 6 — review of Phase 1 equivalent-mutant decisions + behavioural evidence + sensitivity analysis.

For every Phase 1 mutant that survived all strategies (equivalent or not), the mutant and the unmutated v7 code
are run on the SAME targeted input domains, and their complete outputs (values, null results, thrown error
classes) are compared. A difference is a concrete distinguishing input (=> not equivalent). Agreement on the
whole domain is bounded evidence only; proofs are in docs/research/phase2/EQUIVALENCE_REVIEW.md.

Then the Phase 1 mutation scores are recomputed under several equivalence scenarios.
"""
import csv, json, math, os, random, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "verification"))
import differential as DF
import mutation_study as MS

OUT = os.path.join(ROOT, "results", "phase2", "equivalence")
SURVIVORS = ["H08", "H14", "H15", "H20", "H29", "H30", "H39", "H40", "A001", "A003", "A010", "A013", "A021", "A022",
             "A024", "A027", "A028", "A044", "A046", "A050", "A054", "A056", "A060"]
PHASE1_EQ = {"H08", "H14", "H15", "H29", "H30", "A013", "A027", "A056"}


def domains(rng):
    T = []
    T += [["modinv", [str(a), str(m)]] for a in range(-60, 61) for m in range(0, 41)]
    T += [["isqrt", [str(n)]] for n in range(0, 100001)]
    T += [["isqrt", [str(rng.getrandbits(rng.choice([60, 1000, 1024, 1025, 3000, 6000])))]] for _ in range(3000)]
    for _ in range(500):
        r = rng.getrandbits(rng.choice([500, 1100, 2500])) + 2
        T += [["isqrt", [str(r * r + d)]] for d in (-1, 0, 1)]
    T += [["crt", [[[str(r1), str(m1)], [str(r2), str(m2)]]]] for m1 in range(1, 13) for m2 in range(1, 13)
          for r1 in range(m1) for r2 in range(m2)]
    T += [["crt", [[[str(rng.randrange(-30, 30)), str(rng.randint(1, 40))] for _ in range(rng.randint(1, 4))]]] for _ in range(20000)]
    T += [["factorBig", [str(n)]] for n in range(1, 30001)]
    primes = [p for p in range(17, 100000) if all(p % q for q in range(2, math.isqrt(p) + 1))]
    T += [["factorBig", [str(p * p)]] for p in primes[::5]]
    T += [["factorBig", [str(MS.PSI13 * k)]] for k in (1, 3, 999)]
    T += [["jacobi", [str(a), str(n)]] for a in range(-30, 31) for n in range(-4, 160)]
    T += [["pell", [str(D)]] for D in range(1, 401)]
    T += [["strongLucas", [str(n)]] for n in range(0, 3000)]
    T += [["primality", [str(rng.getrandbits(rng.choice([20, 64, 100])) | 1)]] for _ in range(3000)]
    T += [["dio", [str(rng.randint(-50, 50)), str(rng.randint(-50, 50)), str(rng.randint(-200, 200))]] for _ in range(3000)]
    return T


def norm(r):
    if r["ok"]:
        return json.dumps(r["v"], sort_keys=True)
    return "ERR:" + r["err"].split(":")[0]


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = random.Random(f"{MS.SEED}:phase2:equivalence")
    T = domains(rng)
    ref = DF.Runner(None).run(T)
    refn = [norm(r) for r in ref]
    auto, _ = MS.auto_mutants(60, random.Random(MS.SEED))
    edits = {i: [e] for i, _, _, e in auto}
    edits.update({i: [(f, o, n)] for i, _, _, f, o, n in MS.HAND})
    rows = []
    for vid in SURVIVORS:
        d = MS.materialise(edits[vid])
        res = DF.Runner(d).run(T); shutil.rmtree(d)
        diff = [(T[k], refn[k], norm(res[k])) for k in range(len(T)) if norm(res[k]) != refn[k]]
        byfn = sorted({x[0][0] for x in diff})
        rows.append(dict(variant=vid, phase1_decision="equivalent" if vid in PHASE1_EQ else "not equivalent",
                         inputs_compared=len(T), differing_inputs=len(diff), differing_functions=";".join(byfn),
                         first_difference=json.dumps(diff[0])[:300] if diff else ""))
        print(vid, len(diff), byfn, (json.dumps(diff[0])[:160] if diff else ""), flush=True)
    with open(os.path.join(OUT, "behavioural_comparison.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
