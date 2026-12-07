#!/usr/bin/env python3
"""Consistency check of the release metadata of MATHCRYPT 7.0.0 (final release, version DOI not yet assigned).

No network access; nothing is published. Rewritten on 7 Dec 2026 for the final 7.0.0 release (the Phase 2-4 rules
required the 6.0.0 citation and a -dev/-rc label, which no longer applies). The version DOI of 7.0.0 is assigned
by Zenodo only when the release is deposited, so until then:
  * every version-DOI and release-date field must say PENDING (or the draft placeholder TO-BE-ASSIGNED);
  * the citable DOI is the concept DOI 10.5281/zenodo.24540764 (all versions), and 6.0.0's version DOI
    10.5281/zenodo.24540765 is kept as the previous version;
  * no other Zenodo DOI may appear anywhere (an invented DOI would fail R4).

Rules
  R1 version label: core.js, package.json, CITATION.cff (+ preferred-citation), build.py metadata, m9j.js, the
     Zenodo/codemeta drafts and the built HTML all say 7.0.0; the page header shows "version 7.0.0";
  R2 DOI state: concept DOI cited everywhere a DOI is cited; version DOI and release date PENDING; 6.0.0 DOI kept
     as previous version; no date-released in CITATION.cff before deposit;
  R3 the metadata sources agree (title, author, ORCID, affiliation, licences);
  R4 no Zenodo DOI other than ...24540765 / ...24540764 in any tracked file;
  R5 release archive (`git archive HEAD`): no private/ or submission/ folder, the external expert is not named;
  R6 builds: site/index.html == offline/mathcrypt.html and both match results/SHA256SUMS;
  R7 published history untouched: CITATION.cff on `main` is still the published 6.0.0 file (version DOI ...24540765).
Informational (never fail): the in-app citation (m9j.js ZEN) has no ORCID, as in the published 6.0.0; R5's name
check is reported as skipped where private/name_patterns.txt is absent (public clones); in an extracted archive
(no git history) R5 checks the files on disk and R7 is reported as skipped.

Usage: python3 scripts/check_release_metadata.py [--out FILE]   (exit 1 if any rule fails)
Writes release/v7.0.0/metadata_check.json by default.
"""
import hashlib, io, json, os, re, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOI6, CONCEPT = "10.5281/zenodo.24540765", "10.5281/zenodo.24540764"
VERSION = "7.0.0"
TITLE = ("MATHCRYPT 7.0: An Interactive Computational Research Platform for Diophantine Equations, Number Theory, "
         "and Modern Cryptography")
ORCID = "0009-0001-7704-8083"
AFFIL = 'Kharkiv Private Lyceum "Kharkiv Collegium", Kharkiv, Ukraine'
PENDING = ("PENDING", "TO-BE-ASSIGNED")
# Patterns of the external expert's name live in private/name_patterns.txt (export-ignored) so that this public
# script does not contain the name it looks for. Without that file R5's name check reports "skipped".
_NP = os.path.join(ROOT, "private", "name_patterns.txt")
NAME_PATTERNS = [l.strip().encode() for l in open(_NP, encoding="utf-8") if l.strip()] if os.path.exists(_NP) else []


def rd(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()
def git(*a): return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, check=True).stdout
def in_git_repo():
    r = subprocess.run(["git", "-C", ROOT, "rev-parse", "--verify", "-q", "HEAD"], capture_output=True)
    return r.returncode == 0 and os.path.isdir(os.path.join(ROOT, ".git"))
def tracked_files():
    if in_git_repo(): return git("ls-files").decode().split("\n")
    return [os.path.relpath(os.path.join(d, f), ROOT) for d, dn, fs in os.walk(ROOT) for f in fs if ".git" not in os.path.relpath(d, ROOT).split(os.sep)]
def jsr(p): return json.loads(rd(p))
def js_field(src, name):
    m = re.search(r"\b" + name + r"\s*:\s*'([^']*)'", src)
    return m.group(1) if m else None
def pending(v): return isinstance(v, str) and any(p in v for p in PENDING)


def main(argv):
    import yaml
    out_path = os.path.join(ROOT, "release", "v7.0.0", "metadata_check.json")
    if "--out" in argv: out_path = os.path.abspath(argv[argv.index("--out") + 1])
    results, ok = [], True

    def rule(name, cond, detail="", info=False):
        nonlocal ok
        status = "INFO" if info else ("PASS" if cond else "FAIL")
        if not info: ok &= bool(cond)
        results.append({"rule": name, "status": status, "detail": detail})
        print(status, name, detail)

    cff = yaml.safe_load(rd("CITATION.cff")); pc = cff.get("preferred-citation", {})
    core, pkg = rd("source/modules/core.js"), jsr("package.json")
    build, m9j = rd("source/build.py"), rd("source/modules/m9j.js")
    zmeta = jsr("release/v7.0.0/ZENODO_METADATA_FINAL.json"); zm = zmeta["metadata"]
    zdraft, cmeta = jsr("release/v7.0.0/zenodo.json.draft"), jsr("release/v7.0.0/codemeta.json.draft")
    html_site = open(os.path.join(ROOT, "site/index.html"), "rb").read()
    html_off = open(os.path.join(ROOT, "offline/mathcrypt.html"), "rb").read()
    bz = re.search(r"_Z=\{(.*?)\}", build, re.S).group(1)
    bget = lambda k: (re.search(r"'" + k + r"':'([^']*)'", bz) or [None, None])[1]
    zen = re.search(r"const ZEN=Object\.freeze\(\{(.*?)\n\}\)", m9j, re.S).group(1)

    # R1 version label
    versions = {"core.js": re.search(r"ver:'([^']+)'", core).group(1), "package.json": pkg["version"],
                "CITATION.cff": str(cff["version"]), "CITATION.cff preferred": str(pc.get("version")),
                "build.py _Z": bget("version"), "m9j.js ZEN": js_field(zen, "version"),
                "zenodo.json.draft": zdraft["version"], "codemeta version": cmeta["version"],
                "codemeta softwareVersion": cmeta["softwareVersion"], "ZENODO_METADATA_FINAL": zm["version"]}
    bad = {k: v for k, v in versions.items() if v != VERSION}
    rule("R1 every metadata source says 7.0.0", not bad, json.dumps(bad, ensure_ascii=False) if bad else "10 sources")
    rule("R1 built HTML carries ver:'7.0.0'", b"ver:'7.0.0'" in html_site)
    rule("R1 page header shows 'version 7.0.0'", b"version 7.0.0" in html_site)
    # version *labels* only: recorded data file names such as differential_summary_v7.0.0-dev.csv are history
    labels = re.findall(rb"(?:ver:'|version |research build )7\.0\.0-(?:dev|rc[.0-9]*)", html_site, re.I)
    rule("R1 no -dev / -rc version label left in sources or build", not labels and not re.search(r"ver:'7\.0\.0-", core),
         str(labels[:3]) if labels else "data file names from Phases 1-4 are kept unchanged")

    # R2 DOI state
    rule("R2 CITATION.cff cites the concept DOI", cff["doi"] == CONCEPT and pc.get("doi") == CONCEPT
         and pc.get("url") == "https://doi.org/" + CONCEPT)
    ids = {i.get("value"): i.get("description", "") for i in cff.get("identifiers", []) if i.get("type") == "doi"}
    rule("R2 CITATION.cff lists concept DOI (version DOI PENDING) and 6.0.0 as previous version",
         CONCEPT in ids and "PENDING" in ids[CONCEPT] and DOI6 in ids and "6.0.0" in ids[DOI6])
    rule("R2 no date-released before deposit", "date-released" not in cff, "release date: PENDING")
    rule("R2 build.py and m9j.js cite the concept DOI", bget("doi") == CONCEPT and js_field(zen, "doi") == CONCEPT)
    rule("R2 m9j.js version DOI PENDING", js_field(zen, "versionDoi") == "PENDING")
    pend = {"ZENODO_METADATA_FINAL doi": zmeta.get("doi"), "ZENODO_METADATA_FINAL _version_doi": zmeta.get("_version_doi"),
            "ZENODO_METADATA_FINAL publication_date": zm.get("publication_date"),
            "zenodo.json.draft doi": zdraft.get("doi"), "zenodo.json.draft publication_date": zdraft.get("publication_date"),
            "codemeta identifier": cmeta.get("identifier"), "codemeta dateModified": cmeta.get("dateModified")}
    notp = {k: v for k, v in pend.items() if not pending(v)}
    rule("R2 version DOI and dates PENDING in Zenodo/codemeta drafts", not notp, json.dumps(notp, ensure_ascii=False) if notp else "7 fields")
    rel = [r.get("identifier") for r in zm.get("related_identifiers", [])] + [r.get("identifier") for r in zdraft.get("related_identifiers", [])]
    rule("R2 Zenodo drafts: new version of 6.0.0", rel.count(DOI6) >= 2)

    # R3 agreement
    a = cff["authors"][0]
    zc, zdc, cma = zm["creators"][0], zdraft["creators"][0], cmeta["author"][0]
    titles = {"CITATION.cff": cff["title"], "preferred": pc.get("title"), "build.py": bget("title"),
              "m9j.js": js_field(zen, "title"), "ZENODO_METADATA_FINAL": zm["title"], "zenodo.json.draft": zdraft["title"]}
    rule("R3 titles agree", all(t == TITLE for t in titles.values()), json.dumps({k: v for k, v in titles.items() if v != TITLE}, ensure_ascii=False))
    names = [(a["family-names"], a["given-names"]), (bget("family"), bget("given")),
             (zc["person_or_org"]["family_name"], zc["person_or_org"]["given_name"]),
             tuple(zdc["name"].split(", ")), (cma["familyName"], cma["givenName"])]
    rule("R3 author agrees", len(set(names)) == 1, str(names[0]))
    orcids = [a["orcid"].rsplit("/", 1)[-1], zc["person_or_org"]["identifiers"][0]["identifier"], zdc["orcid"],
              cma["@id"].rsplit("/", 1)[-1]]
    rule("R3 ORCID agrees", set(orcids) == {ORCID})
    affs = [a["affiliation"], zc["affiliations"][0]["name"], zdc["affiliation"], cma["affiliation"]["name"]]
    rule("R3 affiliation agrees", set(affs) == {AFFIL})
    rule("R3 licences MIT + CC BY 4.0", cff["license"] == ["MIT", "CC-BY-4.0"] and pkg.get("license") == "MIT"
         and zdraft["license"] == "MIT" and cmeta["license"] == ["https://spdx.org/licenses/MIT", "https://spdx.org/licenses/CC-BY-4.0"])
    rule("in-app citation ORCID", True, "m9j.js ZEN has no ORCID (orcid:''), as in the published 6.0.0; "
         "CITATION.cff and the Zenodo drafts carry it", info=True)

    # R4 no invented DOI
    bad = []
    for f in tracked_files():
        if not f or f.endswith((".zip", ".png", ".pdf", ".bundle", ".docx")): continue
        try: s = open(os.path.join(ROOT, f), encoding="utf-8", errors="ignore").read()
        except (IsADirectoryError, FileNotFoundError): continue
        for doi in re.findall(r"10\.5281/zenodo\.\d+", s):
            if doi not in (DOI6, CONCEPT): bad.append((f, doi))
    rule("R4 no other Zenodo DOI in tracked files", not bad, str(bad[:5]))

    # R5 release archive (needs a git repository; an extracted archive is itself the release content)
    if in_git_repo():
        z = zipfile.ZipFile(io.BytesIO(git("archive", "--format=zip", "HEAD")))
        names = z.namelist(); read = z.read
    else:
        names = tracked_files(); read = lambda n: open(os.path.join(ROOT, n), "rb").read()
    rule("R5 private/ and submission/ excluded from archive",
         not any(n.startswith(("private/", "submission/")) for n in names), "" if in_git_repo() else "checked on the extracted files")
    hits = [n for n in names if not n.endswith("/") and NAME_PATTERNS and any(p in read(n) for p in NAME_PATTERNS)]
    if NAME_PATTERNS:
        rule("R5 expert not named in release archive", not hits, str(hits[:5]))
    else:   # public clones do not have the private pattern file; say so instead of passing silently
        rule("R5 expert not named in release archive", True, "skipped: private/name_patterns.txt missing", info=True)

    # R6 builds
    h = hashlib.sha256(html_site).hexdigest()
    sums = rd("results/SHA256SUMS")
    rule("R6 site/index.html == offline/mathcrypt.html", html_site == html_off, h)
    rule("R6 build listed in results/SHA256SUMS", f"{h}  site/index.html" in sums and f"{h}  offline/mathcrypt.html" in sums)

    # R7 published history (needs the git history with `main`)
    ref = None
    for cand in ("main", "origin/main"):
        if in_git_repo() and subprocess.run(["git", "-C", ROOT, "rev-parse", "-q", "--verify", cand], capture_output=True).returncode == 0:
            ref = cand; break
    if ref:
        main_cff = yaml.safe_load(git("show", f"{ref}:CITATION.cff").decode())
        rule("R7 main still has the published 6.0.0 CITATION.cff", str(main_cff["version"]) == "6.0.0" and main_cff["doi"] == DOI6, ref)
    else:
        rule("R7 main still has the published 6.0.0 CITATION.cff", True, "skipped: no git history with main (e.g. an extracted archive)", info=True)

    summary = {"checked": "MATHCRYPT 7.0.0 release metadata (version DOI PENDING)",
               "app_sha256": h,
               "passed": sum(r["status"] == "PASS" for r in results), "failed": sum(r["status"] == "FAIL" for r in results),
               "info": sum(r["status"] == "INFO" for r in results), "rules": results}
    with open(out_path, "w", encoding="utf-8") as f: json.dump(summary, f, indent=1, ensure_ascii=False); f.write("\n")
    print(f"RESULT: {'PASS' if ok else 'FAIL'} ({summary['passed']} passed, {summary['failed']} failed, {summary['info']} info)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
