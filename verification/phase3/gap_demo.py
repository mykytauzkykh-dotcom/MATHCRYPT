#!/usr/bin/env python3
"""Phase 3, task 1: post-hoc demonstration that the new output-field checks detect H40 and B093.

Runs verification/phase3/field_checks.py (full domain) on the reference tree and on every mutant that survived the
Phase 1 strategies or the frozen Phase 2 blinded suite. This is a POST-HOC demonstration: the field checks were
written after these mutants were known. It does not change, and must not be merged into, the Phase 1 or Phase 2
scores (results/verification/, results/phase2/blinded/ stay frozen).
Output: results/phase3/field_gap_demo.csv
"""
import csv, json, os, random, shutil, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "verification"))
import mutation_study as MS
from verification.phase3 import field_checks as FC

P1_SURV = ["H08", "H14", "H15", "H20", "H29", "H30", "H39", "H40", "A001", "A003", "A010", "A013", "A021", "A022",
           "A024", "A027", "A028", "A044", "A046", "A050", "A054", "A056", "A060"]


def main():
    hand = {h[0]: ("text", h[3], h[4], h[5]) for h in MS.HAND}
    auto = {a[0]: a[3] for a in MS.auto_mutants(60, random.Random(MS.SEED))[0]}
    sealed = {m["id"]: tuple(m["edit"]) for m in json.load(open(os.path.join(ROOT, "results/phase2/blinded/SEALED_MUTANTS.json")))["mutants"]}
    cls = json.load(open(os.path.join(ROOT, "results/phase2/blinded/equivalence_phase2.json")))["classification"]
    p1eq = {"H08", "H14", "H15", "H29", "H30", "A013", "A027", "A056"}
    variants = [("REF", "control", None)]
    for m in P1_SURV:
        e = hand.get(m) or auto.get(m)
        edit = (e[1], e[2], e[3]) if e[0] == "text" else e
        variants.append((m, "phase1 survivor (" + ("equivalent" if m in p1eq else "not equivalent / undecided") + ")", edit))
    for m in sorted(cls):
        variants.append((m, "phase2 blinded survivor (" + cls[m]["category"] + ")", sealed[m]))
    # REF, H40 and B093 (the targets of task 1) run on the FULL domain without a time limit that could matter.
    # All other survivors run on the --quick domain with a 120 s limit per evaluator call; a timeout is recorded as
    # "timeout" and is NOT counted as detection (unlike the Phase 1/2 protocol, which counted timeouts).
    FULL = {"REF", "H40", "B093"}
    rows = []
    for vid, kind, edit in variants:
        src = MS.materialise([edit]) if edit else None
        full = vid in FULL
        FC.RUN_TIMEOUT = 1800 if full else 120
        status = "ok"
        try:
            fails, counts = FC.check_all(src, quick=not full)
        except subprocess.TimeoutExpired:
            fails, status = {}, "timeout"
        finally:
            if src: shutil.rmtree(src, ignore_errors=True)
        rows.append(dict(variant=vid, kind=kind, domain="full" if full else "quick", status=status,
                         detected=bool(fails), failing_checks=";".join(f"{k}:{len(v)}" for k, v in sorted(fails.items())),
                         first_failure=next(iter(fails.values()))[0][:120] if fails else ""))
        print(vid, rows[-1]["status"], rows[-1]["failing_checks"] or "-", flush=True)
    os.makedirs(os.path.join(ROOT, "results", "phase3"), exist_ok=True)
    import hashlib
    meta = {f: hashlib.sha256(open(os.path.join(ROOT, "verification", "phase3", f), "rb").read()).hexdigest()
            for f in ("field_checks.py", "field_eval.js", "gap_demo.py")}
    json.dump({"sha256": meta, "full_domain": sorted(FULL), "quick_timeout_s": 120, "timeouts_count_as_detection": False},
              open(os.path.join(ROOT, "results", "phase3", "field_gap_demo_meta.json"), "w"), indent=1)
    with open(os.path.join(ROOT, "results", "phase3", "field_gap_demo.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
