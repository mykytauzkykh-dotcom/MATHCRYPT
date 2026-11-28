#!/usr/bin/env python3
"""Analysis of the blinded mutation experiment (pre-registered outcomes, BLINDED_MUTATION_PROTOCOL.md).

Inputs : results/phase2/blinded/blinded_raw_results.csv, blinded_catalog_revealed.csv, equivalence_phase2.json
Outputs: results/phase2/blinded/blinded_scores.csv  (strategy x scenario, Wilson 95% CI)
         results/phase2/blinded/blinded_summary.json (false positives, suite comparison, McNemar tests, ranking)
Standard library only.
"""
import csv, json, math, os, sys
from math import comb

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "results", "phase2", "blinded")
P1 = ["unit", "boundary", "invariant", "property", "metamorphic", "differential", "exhaustive"]
ALL = P1 + ["lucas_p2"]


def wilson(k, n, z=1.959964):
    if n == 0: return (float("nan"),) * 3
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


def mcnemar_exact(b, c):
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, "blinded_raw_results.csv"))))
    cat = {r["id"]: r for r in csv.DictReader(open(os.path.join(OUT, "blinded_catalog_revealed.csv")))}
    eq = json.load(open(os.path.join(OUT, "equivalence_phase2.json")))["classification"]
    det, det_nt = {}, {}
    for r in rows:
        if r["status"] != "ok": continue
        det.setdefault(r["variant"], {})[r["strategy"]] = (r["detected"] == "True")
        det_nt.setdefault(r["variant"], {})[r["strategy"]] = (r["detected"] == "True" and r["failing_checks"] != "timeout")
    ref = det.pop("REF")
    fp = {s: ref.get(s) for s in ALL}
    valid = sorted(v for v in det if cat[v]["status"] == "ok")
    syntax = sorted(v for v in cat if cat[v]["status"] != "ok")
    for v in valid:
        det[v]["ANY_P1"] = any(det[v][s] for s in P1)
        det[v]["ANY_P2"] = any(det[v][s] for s in ALL)
    surv = [v for v in valid if not det[v]["ANY_P2"]]
    missing = [v for v in surv if v not in eq]
    if missing: sys.exit(f"unclassified survivors: {missing}")
    cls = lambda v: eq.get(v, {}).get("category", "detected")
    # scenarios: which categories are removed from the denominator
    scen = {
        "A_none_equivalent": set(),
        "B_proved_only": {"equivalent_proved"},
        "C_plus_bounded_and_restricted": {"equivalent_proved", "equivalent_bounded", "not_equivalent_restricted"},
        "D_C_plus_undecided": {"equivalent_proved", "equivalent_bounded", "not_equivalent_restricted", "undecided"},
    }
    out = []
    for sn, drop in scen.items():
        pop = [v for v in valid if cls(v) not in drop]
        for s in ALL + ["ANY_P1", "ANY_P2"]:
            k = sum(det[v][s] for v in pop); p, lo, hi = wilson(k, len(pop))
            out.append(dict(scenario=sn, strategy=s, detected=k, denominator=len(pop), score=round(p, 4), ci_low=round(lo, 4), ci_high=round(hi, 4)))
    with open(os.path.join(OUT, "blinded_scores.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    rank = {}
    for sn in scen:
        sc = {r["strategy"]: r["score"] for r in out if r["scenario"] == sn and r["strategy"] in P1}
        rank[sn] = sorted(sc, key=lambda s: (-sc[s], s))
    def mc(a, b):
        bb = sum(det[v][a] and not det[v][b] for v in valid); cc = sum(det[v][b] and not det[v][a] for v in valid)
        return dict(a=a, b=b, a_only=bb, b_only=cc, p_exact=round(mcnemar_exact(bb, cc), 4))
    tests = [mc("boundary", s) for s in P1 if s != "boundary"] + [mc("unit", "property"), mc("ANY_P2", "ANY_P1")]
    by_class = {}
    for v in valid:
        c = cat[v]["op_class"]; d = by_class.setdefault(c, {"n": 0, "detected_any": 0, "survived": 0})
        d["n"] += 1; d["detected_any"] += det[v]["ANY_P2"]; d["survived"] += not det[v]["ANY_P2"]
    only = {s: sorted(v for v in valid if det[v][s] and sum(det[v][t] for t in ALL) == 1) for s in ALL}
    # sensitivity: timeouts NOT counted as detection (scenario B denominator)
    popB = [v for v in valid if cls(v) not in scen["B_proved_only"]]
    no_to = {s: round(sum(det_nt[v][s] for v in popB) / len(popB), 4) for s in ALL}
    no_to["ANY_P1"] = round(sum(any(det_nt[v][s] for s in P1) for v in popB) / len(popB), 4)
    no_to["ANY_P2"] = round(sum(any(det_nt[v][s] for s in ALL) for v in popB) / len(popB), 4)
    timeout_only = sorted(v for v in valid if det[v]["ANY_P2"] and not any(det_nt[v][s] for s in ALL))
    summary = dict(
        timeouts=dict(mutants_detected_only_by_timeout=timeout_only, scores_B_if_timeouts_not_counted=no_to,
                      ranking_B_if_timeouts_not_counted=sorted(P1, key=lambda s: (-no_to[s], s))),
        sampled=len(cat), valid=len(valid), syntax_or_load_error=syntax, false_positives_on_control=fp,
        survivors=surv, survivor_classes={v: cls(v) for v in surv},
        counts_by_category={c: sum(1 for v in surv if cls(v) == c) for c in ["equivalent_proved", "equivalent_bounded", "not_equivalent_restricted", "not_equivalent", "undecided"]},
        ranking_phase1_strategies=rank, ranking_stable=len({tuple(r) for r in rank.values()}) == 1,
        mcnemar=tests, by_operator_class=by_class, uniquely_detected_by=only,
    )
    json.dump(summary, open(os.path.join(OUT, "blinded_summary.json"), "w"), indent=1)
    print(json.dumps({k: summary[k] for k in ["valid", "syntax_or_load_error", "false_positives_on_control", "counts_by_category", "ranking_stable"]}, indent=1))
    for r in out:
        if r["scenario"] in ("A_none_equivalent", "B_proved_only", "D_C_plus_undecided"):
            print(r["scenario"][:1], f'{r["strategy"]:13s} {r["detected"]:3d}/{r["denominator"]:3d} {r["score"]:.3f} [{r["ci_low"]:.3f},{r["ci_high"]:.3f}]')


if __name__ == "__main__":
    main()
