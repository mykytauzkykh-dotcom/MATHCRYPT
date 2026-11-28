#!/usr/bin/env python3
"""Phase 2 — blinded mutation-testing experiment (task 3).

Protocol (pre-registered in docs/research/phase2/BLINDED_MUTATION_PROTOCOL.md):

  1. freeze   — serialise the complete test suite (every strategy's inputs and check descriptions, the unit-test name
                list, the oracle/fixture files and THIS generator's source) into FREEZE_MANIFEST.json. The manifest is
                committed to git before step 2; the commit is the time stamp.
  2. seal     — refuses to run unless FREEZE_MANIFEST.json is committed and the suite still hashes to it. The sampling
                seed is derived from the manifest hash, so it could not be known while the tests were written.
                The candidate pool is produced by a generator whose operator catalogue differs from Phase 1; Phase 1
                mutants are excluded. The sample is written to SEALED_MUTANTS.json, only its hash and opaque IDs are
                printed. The sealed file is committed before evaluation.
  3. evaluate — runs every frozen strategy on every sealed mutant and on the unmutated control; output rows carry
                only opaque IDs (B001...).
  4. reveal   — joins descriptions to results and lists survivors for equivalence classification, which is recorded
                in equivalence_phase2.json *after* reveal, using the pre-registered rules.

Usage: python3 verification/phase2/blinded_study.py {freeze|seal|evaluate|reveal} [--n 100] [--jobs 2]
"""
import argparse, csv, hashlib, json, os, random, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "verification"))
import mutation_study as MS

OUT = os.path.join(ROOT, "results", "phase2", "blinded")
FREEZE = os.path.join(OUT, "FREEZE_MANIFEST.json")
SEALED = os.path.join(OUT, "SEALED_MUTANTS.json")
FROZEN_FILES = ["verification/mutation_study.py", "verification/differential.py", "verification/js_eval.js",
                "verification/harness.js", "verification/builtin_unit.js", "tests/refs/phase2_lucas_fixture.json",
                "verification/phase2/blinded_study.py"]


def sha(b): return hashlib.sha256(b).hexdigest()
def fsha(p): return sha(open(os.path.join(ROOT, p), "rb").read())


# ------------------------------------------------------------------ frozen suite
def lucas_plan():
    fx = json.load(open(os.path.join(ROOT, "tests", "refs", "phase2_lucas_fixture.json")))
    P = MS.Plan()
    for c in fx["cases"]:
        i = P.call("strongLucas", int(c["n"])); P.check(f"strongLucas[{c['category']}]", [i], lambda r, e=c["strongLucas"]: r["ok"] and r["v"] == e)
        i = P.call("primality", int(c["n"])); P.check(f"primality[{c['category']}]", [i],
                                                       lambda r, c=c: r["ok"] and r["v"]["prime"] == c["prime"] and r["v"]["certainty"] == c["certainty"])
    for n, e in fx["small"]:
        i = P.call("strongLucas", n); P.check("strongLucas small-n contract", [i], lambda r, e=e: r["ok"] and r["v"] == e)
    return P


def build_suite():
    plans = {k: f() for k, f in MS.STRATEGIES.items()}
    plans["lucas_p2"] = lucas_plan()
    return plans


def suite_fingerprint(plans, unit_names):
    ser = {k: {"tasks": p.tasks, "checks": [d for d, _, _ in p.checks]} for k, p in plans.items()}
    ser["unit"] = unit_names
    blob = json.dumps(ser, sort_keys=True).encode()
    return sha(blob), {k: len(v["tasks"]) if isinstance(v, dict) else len(v) for k, v in ser.items()}


def unit_names_from_ref():
    ref = MS.materialise([])
    out = json.loads(subprocess.run(["node", os.path.join(ROOT, "verification", "builtin_unit.js"), ref], capture_output=True, text=True).stdout)
    shutil.rmtree(ref, ignore_errors=True)
    return sorted(n for n, v in out.items() if v is True and not n.startswith("v7 "))


# ------------------------------------------------------------------ independent generator (Phase 2 catalogue)
DEF_PREFIXES = {"core.js": ["const mod=", "const gcd=", "function xgcd", "function modinv", "function modpow", "function isqrt",
                            "function mrRound", "function jacobiC", "function strongLucas", "function primality", "function dio"],
                "adv.js": ["function crtSolve", "function pellSolve"],
                "m6.js": ["function jacobi", "const phiF", "const lamF", "function factorBig", "function rho"]}
TOPLEVEL = re.compile(r"^(function |const |let |var |/\*|Object\.assign|window\.|\(\(\)|M5\.|}\)|//)")
# Operator classes follow the standard taxonomy (AOR, ROR, LCR, COR, SDL, SOR, RVR); several are absent from Phase 1.
OPS2 = [
    ("AOR", r"(?<=[\w)\]])\*(?![*=])", "/"), ("AOR", r"(?<=[\w)\]])/(?![/*=])", "*"), ("AOR", r"(?<=[\w)\]])%(?!=)", "/"),
    ("AOR", r"(?<=[\w)\]])\+(?![+=])", "*"),
    ("ROR", r"(?<![<>=!])<(?![<=])", ">"), ("ROR", r"(?<![<>=\-])>(?![>=])", "<"), ("ROR", r"<=", ">="), ("ROR", r">=", "<="),
    ("ROR", r"===", "<="), ("ROR", r"!==", ">"),
    ("LCR", r"\b2n\b", "3n"), ("LCR", r"\b4n\b", "2n"), ("LCR", r"\b3n\b", "1n"), ("LCR", r"\b5n\b", "7n"), ("LCR", r"\b8n\b", "4n"),
    ("SOR", r">>=1n", ">>=2n"), ("SOR", r"<<", ">>"), ("SOR", r"&1n", "&3n"),
    ("RVR", r"return true", "return false"), ("RVR", r"return false", "return true"), ("RVR", r"return 0n", "return 1n"),
    ("UOI", r"=-(?=[\w(])", "="),
]
SDL = re.compile(r"if\([^;{}]{1,80}\)return [^;]{1,60};")   # statement deletion of guard clauses


def candidate_pool():
    pool = []
    for f, prefixes in DEF_PREFIXES.items():
        lines = open(os.path.join(MS.SRC, f), encoding="utf-8").read().split("\n")
        inside = False
        for li, line in enumerate(lines):
            if any(line.startswith(p) for p in prefixes):
                inside = True
            elif TOPLEVEL.match(line):
                inside = False
            if not inside:
                continue
            for cls, pat, rep in OPS2:
                for m in re.finditer(pat, line):
                    pool.append((cls, f, li, m.start(), m.end(), rep))
            for m in SDL.finditer(line):
                pool.append(("SDL", f, li, m.start(), m.end(), ""))
    return pool


def phase1_signatures():
    auto, _ = MS.auto_mutants(60, random.Random(MS.SEED))
    sig = set()
    for _, _, _, e in auto:
        _, f, li, a, b, rep = e
        sig.add((f, li, a, b, rep))
    return sig


# ------------------------------------------------------------------ commands
def cmd_freeze(a):
    os.makedirs(OUT, exist_ok=True)
    plans = build_suite(); unit = unit_names_from_ref()
    fp, sizes = suite_fingerprint(plans, unit)
    man = {"created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "suite_fingerprint": fp, "suite_sizes": sizes,
           "files": {p: fsha(p) for p in FROZEN_FILES}, "source_modules_under_test": {f: fsha(os.path.join("source", "modules", f)) for f in DEF_PREFIXES},
           "n_planned": a.n, "note": "Commit this file before running `seal`."}
    man["manifest_hash"] = sha(json.dumps({k: v for k, v in man.items() if k != "created_utc"}, sort_keys=True).encode())
    json.dump(man, open(FREEZE, "w"), indent=1)
    print("frozen suite fingerprint", fp, "manifest", man["manifest_hash"], sizes)


def cmd_seal(a):
    man = json.load(open(FREEZE))
    rel = os.path.relpath(FREEZE, ROOT)
    committed = subprocess.run(["git", "log", "--format=%H", "-1", "--", rel], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", rel] + FROZEN_FILES, cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if not committed or dirty:
        sys.exit("FREEZE_MANIFEST.json and the frozen files must be committed and unchanged before sealing")
    plans = build_suite(); unit = unit_names_from_ref()
    fp, _ = suite_fingerprint(plans, unit)
    if fp != man["suite_fingerprint"] or any(fsha(p) != h for p, h in man["files"].items()):
        sys.exit("suite changed since freeze")
    seed = int(sha((man["manifest_hash"] + "|MATHCRYPT-phase2-blinded-evaluation").encode()), 16)
    pool = candidate_pool()
    p1 = phase1_signatures()
    fresh = [c for c in pool if (c[1], c[2], c[3], c[4], c[5]) not in p1]
    rng = random.Random(seed); rng.shuffle(fresh)
    sample = fresh[:man["n_planned"]]
    muts = [{"id": f"B{k + 1:03d}", "class": c[0], "edit": ["line", c[1], c[2], c[3], c[4], c[5]]} for k, c in enumerate(sample)]
    blob = json.dumps(muts, sort_keys=True).encode()
    json.dump({"freeze_commit": committed, "seed_hex": hex(seed), "pool_size": len(pool), "excluded_phase1": len(pool) - len(fresh),
               "pool_hash": sha(json.dumps(pool).encode()), "mutants": muts, "sealed_hash": sha(blob)}, open(SEALED, "w"), indent=0)
    print("sealed", len(muts), "mutants; pool", len(pool), "; sealed_hash", sha(blob))


def cmd_evaluate(a):
    S = json.load(open(SEALED)); plans = build_suite(); unit = unit_names_from_ref()
    names_file = os.path.join(OUT, "unit_names.json"); json.dump(unit, open(names_file, "w"))
    variants = [("REF", [])] + [(m["id"], [tuple(m["edit"])]) for m in S["mutants"]]

    def ev(v):
        vid, edits = v
        src = MS.materialise(edits)
        if src is None:
            return [dict(variant=vid, strategy="-", status="syntax_error", detected="", failing_checks="", total_checks="", seconds="")]
        out = []
        try:
            res, why, dt = MS.run_unit(src, names_file)
            if res is None:
                out.append(dict(strategy="unit", detected=True, failing_checks=why, total_checks=len(unit), seconds=round(dt, 2)))
            else:
                bad = [n for n in unit if res.get(n) is not True]
                out.append(dict(strategy="unit", detected=bool(bad), failing_checks=len(bad), total_checks=len(unit), seconds=round(dt, 2)))
            for k, P in plans.items():
                res, why, dt = MS.run_js(P, src)
                if res is None:
                    out.append(dict(strategy=k, detected=True, failing_checks=why, total_checks=len(P.checks), seconds=round(dt, 2))); continue
                bad = P.evaluate(res)
                out.append(dict(strategy=k, detected=bool(bad), failing_checks=len(bad), total_checks=len(P.checks), seconds=round(dt, 2)))
        finally:
            shutil.rmtree(src, ignore_errors=True)
        for o in out: o.update(variant=vid, status="ok")
        print(vid, "".join("X" if o["detected"] else "." for o in out), flush=True)
        return out

    rows = []
    with ThreadPoolExecutor(a.jobs) as ex:
        for r in ex.map(ev, variants): rows += r
    fields = ["variant", "strategy", "status", "detected", "failing_checks", "total_checks", "seconds"]
    with open(os.path.join(OUT, "blinded_raw_results.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); [w.writerow({k: r.get(k, "") for k in fields}) for r in rows]
    print("done")


def cmd_reveal(a):
    S = json.load(open(SEALED)); by = {m["id"]: m for m in S["mutants"]}
    rows = list(csv.DictReader(open(os.path.join(OUT, "blinded_raw_results.csv"))))
    cat = []
    for vid, m in by.items():
        _, f, li, s, e, rep = m["edit"]
        line = open(os.path.join(MS.SRC, f), encoding="utf-8").read().split("\n")[li]
        r = [x for x in rows if x["variant"] == vid]
        status = r[0]["status"] if r else "missing"
        det = sorted(x["strategy"] for x in r if x["detected"] == "True")
        cat.append(dict(id=vid, op_class=m["class"], file=f, line=li + 1, original=line[max(0, s - 30):e + 30],
                        replaced=f"'{line[s:e]}' -> '{rep}'", status=status, detected_by=";".join(det),
                        survived=(status == "ok" and not det)))
    with open(os.path.join(OUT, "blinded_catalog_revealed.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(cat[0])); w.writeheader(); w.writerows(cat)
    surv = [c for c in cat if c["survived"]]
    print(len(cat), "mutants;", sum(c["status"] == "syntax_error" for c in cat), "syntax errors;", len(surv), "survivors")
    for c in surv: print(c["id"], c["op_class"], c["file"], c["line"], c["replaced"], "|", c["original"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("--n", type=int, default=100); ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    {"freeze": cmd_freeze, "seal": cmd_seal, "evaluate": cmd_evaluate, "reveal": cmd_reveal}[a.cmd](a)
