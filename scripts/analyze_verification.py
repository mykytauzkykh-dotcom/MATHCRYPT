#!/usr/bin/env python3
"""Summarise results/verification/verification_raw_data.csv.

Outputs: results/verification/verification_results.csv (per strategy), verification_by_class.csv,
verification_mcnemar.csv, docs/research/MUTATION_CATALOG.md (generated tables), figures/verification_heatmap.png.
Equivalent-mutant decisions are listed in EQUIVALENT with the argument for each (manual analysis).
"""
import csv, json, math, os, sys
from collections import defaultdict
from scipy import stats
sys.path.insert(0, os.path.dirname(__file__))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "results", "verification")
STRATS = ["unit", "boundary", "invariant", "property", "metamorphic", "differential", "exhaustive"]
CLASSES = {"C1": "wrong mathematical condition", "C2": "boundary / off-by-one", "C3": "wrong modular operation",
           "C4": "sign handling", "C5": "Bézout identity", "C6": "primality testing", "C7": "degenerate cases",
           "C8": "mismatch with the mathematical specification"}

# Manual classification of mutants that no strategy detected (filled after inspecting the survivors).
# "equivalent": computes the same function on the entire input domain (argument given).
EQUIVALENT = json.load(open(os.path.join(R, "equivalence_decisions.json"))) if os.path.exists(os.path.join(R, "equivalence_decisions.json")) else {}


def wilson(k, n, z=1.959964):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)


def main():
    rows = list(csv.DictReader(open(os.path.join(R, "verification_raw_data.csv"), encoding="utf-8")))
    meta = json.load(open(os.path.join(R, "mutation_study_meta.json")))
    var = {}
    det = defaultdict(dict); secs = defaultdict(list); excluded = []
    for r in rows:
        if r["status"] != "ok":
            excluded.append(r); continue
        var[r["variant"]] = (r["kind"], r["error_class"], r["description"])
        det[r["variant"]][r["strategy"]] = r["detected"] == "True"
        secs[r["strategy"]].append(float(r["seconds"]))
    control = det.get("REF", {})
    survivors = [v for v in det if v != "REF" and not any(det[v].values())]
    eq = {v for v in survivors if EQUIVALENT.get(v, {}).get("decision") == "equivalent"}
    mutants = [v for v in det if var[v][0] in ("hand", "auto") and v not in eq]
    real = [v for v in det if var[v][0] == "real"]

    out = [["strategy", "false_positives_on_control", "real_detected", "real_total", "mutants_detected", "mutants_non_equivalent",
            "mutation_score", "ci95_low", "ci95_high", "false_negative_rate", "hand_detected", "hand_total", "auto_detected",
            "auto_total", "median_seconds_per_variant", "checks"]]
    for s in STRATS:
        k = sum(det[v][s] for v in mutants); n = len(mutants); lo, hi = wilson(k, n)
        hk = sum(det[v][s] for v in mutants if var[v][0] == "hand"); hn = sum(1 for v in mutants if var[v][0] == "hand")
        ak = sum(det[v][s] for v in mutants if var[v][0] == "auto"); an = sum(1 for v in mutants if var[v][0] == "auto")
        rk = sum(det[v][s] for v in real)
        checks = meta["unit_tests"] if s == "unit" else meta["strategy_sizes"][s]["checks"]
        secs_s = sorted(secs[s]); med = secs_s[len(secs_s) // 2]
        out.append([s, int(control.get(s, False)), rk, len(real), k, n, f"{k / n:.3f}", f"{lo:.3f}", f"{hi:.3f}", f"{1 - k / n:.3f}",
                    hk, hn, ak, an, f"{med:.2f}", checks])
    # union of all oracle-free strategies, and all strategies
    for name, group in (("ANY oracle-free (invariant+property+metamorphic)", ["invariant", "property", "metamorphic"]),
                        ("ANY strategy", STRATS)):
        k = sum(any(det[v][s] for s in group) for v in mutants); lo, hi = wilson(k, len(mutants))
        rk = sum(any(det[v][s] for s in group) for v in real)
        out.append([name, int(any(control.get(s, False) for s in group)), rk, len(real), k, len(mutants), f"{k / len(mutants):.3f}",
                    f"{lo:.3f}", f"{hi:.3f}", f"{1 - k / len(mutants):.3f}", "", "", "", "", "", ""])
    with open(os.path.join(R, "verification_results.csv"), "w", newline="") as fh:
        csv.writer(fh).writerows(out)

    bycls = [["error_class", "variants"] + STRATS]
    keys = sorted({var[v][1] for v in mutants if var[v][0] == "hand"}) + ["AUTO", "REAL"]
    for c in keys:
        vs = [v for v in (real if c == "REAL" else mutants) if (var[v][1] == c if c not in ("AUTO", "REAL") else (var[v][0] == c.lower()))]
        bycls.append([c, len(vs)] + [f"{sum(det[v][s] for v in vs)}/{len(vs)}" for s in STRATS])
    with open(os.path.join(R, "verification_by_class.csv"), "w", newline="") as fh:
        csv.writer(fh).writerows(bycls)

    mc = [["strategy_A", "strategy_B", "A_only", "B_only", "both", "neither", "mcnemar_exact_p"]]
    for i, a in enumerate(STRATS):
        for b in STRATS[i + 1:]:
            ao = sum(det[v][a] and not det[v][b] for v in mutants); bo = sum(det[v][b] and not det[v][a] for v in mutants)
            both = sum(det[v][a] and det[v][b] for v in mutants); nei = len(mutants) - ao - bo - both
            p = stats.binomtest(min(ao, bo), ao + bo, .5).pvalue if ao + bo else 1.0
            mc.append([a, b, ao, bo, both, nei, f"{p:.3g}"])
    with open(os.path.join(R, "verification_mcnemar.csv"), "w", newline="") as fh:
        csv.writer(fh).writerows(mc)

    # catalogue (generated part)
    L = ["<!-- generated by scripts/analyze_verification.py — do not edit by hand -->", "",
         "Legend: ✔ detected, · not detected. Strategies: U unit, B boundary, I invariant, P property, M metamorphic, "
         "D differential, E bounded exhaustive.", "",
         "| ID | Kind | Class | Description | U B I P M D E |", "|---|---|---|---|---|"]
    order = ["REF"] + real + sorted(v for v in det if var[v][0] == "hand") + sorted(v for v in det if var[v][0] == "auto")
    for v in order:
        k, c, d = var[v]
        marks = " ".join("✔" if det[v][s] else "·" for s in STRATS)
        tag = " **(equivalent)**" if v in eq else (" **(survived)**" if v in survivors else "")
        L.append(f"| {v} | {k} | {c} | {d.replace('|', '¦')}{tag} | {marks} |")
    L += ["", f"Excluded (do not parse or anchor not unique): {len(excluded)} — " + ", ".join(sorted({r['variant'] for r in excluded})) if excluded else "", ""]
    L += ["## Survivors and equivalence decisions", "", "| ID | Decision | Argument |", "|---|---|---|"]
    for v in survivors:
        e = EQUIVALENT.get(v, {"decision": "UNCLASSIFIED", "argument": ""})
        L.append(f"| {v} | {e['decision']} | {e['argument']} |")
    open(os.path.join(R, "mutation_catalog_generated.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")

    # heatmap strategy x class
    import plotstyle as ps; import matplotlib.pyplot as plt; import numpy as np
    from matplotlib.colors import LinearSegmentedColormap
    ps.setup()
    M = np.array([[float(eval(x)) if x.split("/")[1] != "0" else np.nan for x in r[2:]] for r in bycls[1:]])
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    im = ax.imshow(M, cmap=LinearSegmentedColormap.from_list("seq", ["#cce3fd", "#257de0", "#0e3d7e"]), vmin=0, vmax=1, aspect="auto")
    ax.grid(False)
    ax.set_xticks(range(len(STRATS)), STRATS, rotation=30, ha="right"); ax.set_yticks(range(len(bycls) - 1), [f"{r[0]} (n={r[1]})" for r in bycls[1:]])
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, bycls[i + 1][j + 2], ha="center", va="center", fontsize=7, color="#ffffff" if M[i, j] > .55 else "#1f1f1f")
    fig.colorbar(im, ax=ax, label="share of variants detected")
    ax.set_title("Detection by verification strategy and error class", loc="left", fontsize=11)
    fig.savefig(os.path.join(ROOT, "figures", "verification_heatmap.png")); plt.close(fig)
    for r in out: print(r)
    print("survivors:", survivors)
    print("excluded:", len(excluded))


if __name__ == "__main__":
    main()
