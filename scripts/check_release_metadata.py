#!/usr/bin/env python3
"""Phase 2 task 8 — consistency check of release metadata (no network, nothing published).

Rules
  R1 the published citation stays 6.0.0: CITATION.cff, source/build.py metadata and m9j.js all cite version 6.0.0
     and DOI 10.5281/zenodo.24540765, and CITATION.cff is byte-identical to the one on `main`;
  R2 development label: app version (core.js) == package.json version (a -dev / -rc label, never a bare 7.0.0
     before deposit);
  R3 the 7.0.0 drafts agree with each other (title, version, author, ORCID, affiliation, licence) and contain
     TO-BE-ASSIGNED placeholders instead of an invented DOI;
  R4 no Zenodo DOI other than 10.5281/zenodo.24540765 / .24540764 appears in any tracked file;
  R5 the release archive (`git archive HEAD`) contains no private/ folder and does not name the external expert.
Usage: python3 scripts/check_release_metadata.py   (exit 1 if any rule fails)
"""
import io, json, os, re, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOI6, CONCEPT = "10.5281/zenodo.24540765", "10.5281/zenodo.24540764"
# The patterns are kept in private/name_patterns.txt (export-ignored), so that this public script does not itself
# contain the name it checks for. Without that file R5 reports "skipped" rather than passing silently.
_NP = os.path.join(ROOT, "private", "name_patterns.txt")
NAME_PATTERNS = [l.strip().encode() for l in open(_NP, encoding="utf-8") if l.strip()] if os.path.exists(_NP) else []


def rd(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()
def git(*a): return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, check=True).stdout


def main():
    import yaml
    out, ok = [], True
    def rule(name, cond, detail=""):
        nonlocal ok
        ok &= bool(cond); out.append({"rule": name, "pass": bool(cond), "detail": detail}); print(("PASS " if cond else "FAIL ") + name, detail)

    cff = yaml.safe_load(rd("CITATION.cff"))
    ref = "main" if subprocess.run(["git", "-C", ROOT, "rev-parse", "-q", "--verify", "main"], capture_output=True).returncode == 0 else "origin/main"
    main_cff = git("show", f"{ref}:CITATION.cff").decode()
    rule("R1 CITATION.cff = 6.0.0 + version DOI", cff["version"] == "6.0.0" and cff["doi"] == DOI6)
    rule("R1 CITATION.cff unchanged from main", rd("CITATION.cff") == main_cff)
    b = rd("source/build.py"); m = rd("source/modules/m9j.js")
    rule("R1 build.py metadata cites 6.0.0", "'version':'6.0.0'" in b and DOI6 in b)
    rule("R1 m9j.js cites 6.0.0", "6.0.0" in m and DOI6 in m)

    ver = re.search(r"ver:'([^']+)'", rd("source/modules/core.js")).group(1)
    pk = json.loads(rd("package.json"))["version"]
    rule("R2 app label == package.json", ver == pk, f"{ver} / {pk}")
    rule("R2 not a bare 7.0.0 before deposit", ver != "7.0.0", ver)

    d_cff = yaml.safe_load(rd("release/v7.0.0/CITATION.cff.draft"))
    zj = json.loads(rd("release/v7.0.0/zenodo.json.draft")); cm = json.loads(rd("release/v7.0.0/codemeta.json.draft"))
    a = d_cff["authors"][0]
    rule("R3 titles agree", d_cff["title"] == zj["title"])
    rule("R3 versions agree", d_cff["version"] == zj["version"] == cm["version"] == "7.0.0")
    rule("R3 ORCID agrees", a["orcid"].endswith(zj["creators"][0]["orcid"]) and cm["author"][0]["@id"] == a["orcid"])
    rule("R3 affiliation agrees with published 6.0.0 record",
         a["affiliation"] == zj["creators"][0]["affiliation"] == cm["author"][0]["affiliation"]["name"] == cff["authors"][0]["affiliation"])
    rule("R3 author agrees with 6.0.0", (a["family-names"], a["given-names"]) == (cff["authors"][0]["family-names"], cff["authors"][0]["given-names"]))
    rule("R3 licence MIT (+ CC BY 4.0 docs)", zj["license"] == "MIT" and "MIT" in d_cff["license"])
    rule("R3 no invented 7.0.0 DOI", "TO-BE-ASSIGNED" in str(d_cff["doi"]) and "TO-BE-ASSIGNED" in zj["doi"])

    bad = []
    for f in git("ls-files").decode().split("\n"):
        if not f or f.endswith((".zip", ".png", ".pdf", ".bundle")): continue
        try: s = open(os.path.join(ROOT, f), encoding="utf-8", errors="ignore").read()
        except (IsADirectoryError, FileNotFoundError): continue
        for doi in re.findall(r"10\.5281/zenodo\.\d+", s):
            if doi not in (DOI6, CONCEPT): bad.append((f, doi))
    rule("R4 no other Zenodo DOI in tracked files", not bad, str(bad[:5]))

    z = zipfile.ZipFile(io.BytesIO(git("archive", "--format=zip", "HEAD")))
    names = z.namelist()
    rule("R5 private/ excluded from archive", not any(n.startswith("private/") for n in names))
    hits = [n for n in names if not n.endswith("/") and any(p in z.read(n) for p in NAME_PATTERNS)]
    rule("R5 expert not named in release archive", NAME_PATTERNS and not hits, str(hits[:5]) if NAME_PATTERNS else "skipped: private/name_patterns.txt missing")
    json.dump(out, open(os.path.join(ROOT, "release", "v7.0.0", "metadata_check.json"), "w"), indent=1, ensure_ascii=False)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
