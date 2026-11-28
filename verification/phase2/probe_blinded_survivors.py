#!/usr/bin/env python3
"""Phase 2: behavioural probes of the blinded-study survivors (run only after `blinded_study.py reveal`).

For every surviving mutant, the mutated tree is compared with the reference tree on targeted domains chosen from the
mutated function (probe_equivalence.js compares complete outputs, including step texts and error messages).
A difference proves non-equivalence; agreement is bounded evidence only. The written classification is in
results/phase2/blinded/equivalence_phase2.json; this script supplies the behavioural column.
Output: results/phase2/blinded/survivor_probes.csv
"""
import csv, json, os, subprocess, sys, shutil
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import mutation_study as MS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "results", "phase2", "blinded")
JS = os.path.join(os.path.dirname(__file__), "probe_equivalence.js")


def probes_for(f, line):
    if f == "adv.js":
        return ["pell"] if line <= 13 else ["crt"]
    if f == "m6.js":
        return ["factor"] if line <= 12 else ["jacobi"]
    if f == "core.js":
        if line == 44: return ["modinv"]
        if line in (46, 47): return ["isqrt"]
        return ["strongLucas", "primality"]
    return []


def main():
    S = {m["id"]: m for m in json.load(open(os.path.join(OUT, "SEALED_MUTANTS.json")))["mutants"]}
    cat = [c for c in csv.DictReader(open(os.path.join(OUT, "blinded_catalog_revealed.csv"))) if c["survived"] == "True"]
    only = set(sys.argv[1:])
    rows = []
    for c in cat:
        if only and c["id"] not in only: continue
        src = MS.materialise([tuple(S[c["id"]]["edit"])])
        try:
            for p in probes_for(c["file"], int(c["line"])):
                r = subprocess.run(["node", JS, MS.SRC, src, p, "3"], capture_output=True, text=True, timeout=3600)
                res = json.loads(r.stdout.strip().split("\n")[-1]) if r.returncode == 0 else {"n": 0, "diffs": [{"input": "probe error", "ref": r.stderr[-300:], "mut": "", "fields": []}]}
                d = res["diffs"]
                rows.append(dict(id=c["id"], probe=p, inputs_compared=res["n"], differs=bool(d),
                                 first_input=d[0]["input"] if d else "", fields=";".join(d[0]["fields"]) if d else "",
                                 ref=d[0]["ref"] if d else "", mut=d[0]["mut"] if d else "",
                                 ref_ms=res.get("refMs", ""), mut_ms=res.get("mutMs", "")))
                print(c["id"], p, res["n"], "DIFF " + d[0]["input"] + " " + ";".join(d[0]["fields"]) if d else "agree", flush=True)
        finally:
            shutil.rmtree(src, ignore_errors=True)
    path = os.path.join(OUT, "survivor_probes.csv")
    old = [r for r in csv.DictReader(open(path))] if only and os.path.exists(path) else []
    old = [r for r in old if r["id"] not in only]
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(old + rows)


if __name__ == "__main__":
    main()
