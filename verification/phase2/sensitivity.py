#!/usr/bin/env python3
"""Phase 2 task 6 — sensitivity of the Phase 1 mutation scores to equivalence decisions.

Equivalent mutants are undetected by every strategy by definition, so a decision changes only the denominator.
Scenarios (documented in docs/research/phase2/EQUIVALENCE_REVIEW.md):
  S4 none      : no mutant treated as equivalent (lower bound on every score)
  S0 phase1    : the 8 Phase 1 equivalents (published numbers)
  S1 reviewed  : Phase 2 review — the 8 equivalents re-proved; nothing added
  S2 interface : S1 + survivors whose only distinguishing inputs lie outside the evaluator interface or outside the
                 documented precondition (A001, A003, A021, A024, A044) or are unreachable through primality()
                 (A022, A060)
  S3 maximal   : S2 + survivors with no distinguishing input found (H39, A054, A046) (upper bound)
"""
import csv, json, math, os, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "results", "verification", "verification_raw_data.csv")
OUT = os.path.join(ROOT, "results", "phase2", "equivalence")
P1 = {"H08", "H14", "H15", "H29", "H30", "A013", "A027", "A056"}
SCEN = {"S4_none": set(), "S0_phase1": P1, "S1_reviewed": P1,
        "S2_interface": P1 | {"A001", "A003", "A021", "A024", "A044", "A022", "A060"},
        "S3_maximal": P1 | {"A001", "A003", "A021", "A024", "A044", "A022", "A060", "H39", "A054", "A046"}}


def wilson(k, n, z=1.959964):
    if n == 0: return (float("nan"),) * 2
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def main(raw=RAW, out=OUT, label="phase1"):
    os.makedirs(out, exist_ok=True)
    rows = list(csv.DictReader(open(raw, encoding="utf-8")))
    det = defaultdict(dict); kind = {}
    for r in rows:
        if r["status"] != "ok" or r["kind"] in ("control", "real"): continue
        det[r["variant"]][r["strategy"]] = r["detected"] == "True"; kind[r["variant"]] = r["kind"]
    strategies = sorted({s for d in det.values() for s in d})
    res = []
    for sc, EQ in SCEN.items():
        pool = [v for v in det if v not in EQ]
        for s in strategies + ["ANY"]:
            k = sum(any(det[v].values()) if s == "ANY" else det[v].get(s, False) for v in pool)
            lo, hi = wilson(k, len(pool))
            res.append(dict(dataset=label, scenario=sc, equivalents=len(EQ & set(det)), strategy=s, detected=k,
                            denominator=len(pool), score=round(k / len(pool), 3), ci95_low=round(lo, 3), ci95_high=round(hi, 3)))
    with open(os.path.join(out, f"sensitivity_{label}.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(res[0])); w.writeheader(); w.writerows(res)
    # ranking stability: does the ordering of strategies change across scenarios?
    order = {}
    for sc in SCEN:
        sub = [r for r in res if r["scenario"] == sc and r["strategy"] != "ANY"]
        order[sc] = [r["strategy"] for r in sorted(sub, key=lambda r: -r["score"])]
    json.dump(order, open(os.path.join(out, f"sensitivity_rankings_{label}.json"), "w"), indent=1)
    for r in res:
        if r["strategy"] in ("unit", "boundary", "differential", "ANY"):
            print(r["scenario"], r["strategy"], r["detected"], "/", r["denominator"], r["score"], (r["ci95_low"], r["ci95_high"]))
    print({k: v[:3] for k, v in order.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
