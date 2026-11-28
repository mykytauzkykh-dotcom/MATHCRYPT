#!/usr/bin/env python3
"""Phase 3, task 5: re-analysis for the methodology audit. Reads frozen Phase 1/2 data; changes nothing in them.

* timeout-only detections in Phase 1 (the Phase 2 count is in blinded_summary.json);
* Holm-adjusted exact McNemar p-values for the pre-specified boundary-vs-other comparisons (Phase 2 blinded);
* cluster bootstrap (resampling source LINES, since mutants on one line are correlated) for blinded scores, and the
  bootstrap frequency with which each strategy ranks first / last;
* concentration of the blinded sample by file and function line.
Output: results/phase3/methodology_stats.json
"""
import csv, json, os, random
from collections import Counter, defaultdict
from math import comb

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
P1 = ["unit", "boundary", "invariant", "property", "metamorphic", "differential", "exhaustive"]


def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); m = len(ps); adj = [0] * m; run = 0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (m - k) * ps[i])); adj[i] = run
    return adj


def main():
    out = {}
    # ---- Phase 1 timeouts
    R = [r for r in csv.DictReader(open(os.path.join(ROOT, "results/verification/verification_raw_data.csv"))) if r["variant"] != "REF"]
    by = defaultdict(list)
    for r in R: by[r["variant"]].append(r)
    det = [v for v, rs in by.items() if any(r["detected"] == "True" for r in rs)]
    to_only = sorted(v for v in det if all(r["failing_checks"] == "timeout" for r in by[v] if r["detected"] == "True"))
    out["phase1"] = dict(variants=len(by), detected_by_any=len(det), detected_only_by_timeout=to_only,
                         cells_timeout=sum(r["failing_checks"] == "timeout" for r in R))
    # ---- Phase 2 blinded
    B = os.path.join(ROOT, "results/phase2/blinded")
    rows = [r for r in csv.DictReader(open(os.path.join(B, "blinded_raw_results.csv"))) if r["variant"] != "REF"]
    cat = {c["id"]: c for c in csv.DictReader(open(os.path.join(B, "blinded_catalog_revealed.csv")))}
    eq = json.load(open(os.path.join(B, "equivalence_phase2.json")))["classification"]
    D = defaultdict(dict)
    for r in rows: D[r["variant"]][r["strategy"]] = r["detected"] == "True"
    ids = sorted(D)
    pairs = [("boundary", s) for s in P1 if s != "boundary"]
    raw = []
    for a, b in pairs:
        x = sum(D[v][a] and not D[v][b] for v in ids); y = sum(D[v][b] and not D[v][a] for v in ids)
        raw.append(dict(a=a, b=b, a_only=x, b_only=y, p=mcnemar(x, y)))
    for r, h in zip(raw, holm([r["p"] for r in raw])): r["p_holm"] = h
    out["blinded_mcnemar_boundary_vs_others_holm"] = raw
    # cluster bootstrap by source line, scenario B (proved equivalents removed)
    pop = [v for v in ids if eq.get(v, {}).get("category") != "equivalent_proved"]
    clusters = defaultdict(list)
    for v in pop: clusters[(cat[v]["file"], cat[v]["line"])].append(v)
    keys = sorted(clusters); rng = random.Random("20261128:phase3:bootstrap"); NB = 5000
    samples = {s: [] for s in P1 + ["ANY"]}; first = Counter(); last = Counter()
    for _ in range(NB):
        vs = [v for k in (rng.choice(keys) for _ in keys) for v in clusters[k]]
        sc = {s: sum(D[v][s] for v in vs) / len(vs) for s in P1}
        sc["ANY"] = sum(any(D[v][s] for s in P1 + ["lucas_p2"]) for v in vs) / len(vs)
        for s in samples: samples[s].append(sc[s])
        mx = max(sc[s] for s in P1); mn = min(sc[s] for s in P1)
        for s in P1:
            if sc[s] == mx: first[s] += 1
            if sc[s] == mn: last[s] += 1
    pct = lambda L, q: sorted(L)[int(q * (len(L) - 1))]
    out["blinded_cluster_bootstrap_scenarioB"] = dict(
        clusters=len(keys), mutants=len(pop), resamples=NB,
        ci95={s: [round(pct(v, 0.025), 3), round(pct(v, 0.975), 3)] for s, v in samples.items()},
        p_rank_first={s: round(first[s] / NB, 3) for s in P1}, p_rank_last={s: round(last[s] / NB, 3) for s in P1})
    out["blinded_sample_concentration"] = dict(
        by_file=Counter(cat[v]["file"] for v in ids), distinct_lines=len({(cat[v]["file"], cat[v]["line"]) for v in ids}),
        max_mutants_on_one_line=max(Counter((cat[v]["file"], cat[v]["line"]) for v in ids).values()))
    os.makedirs(os.path.join(ROOT, "results/phase3"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "results/phase3/methodology_stats.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
