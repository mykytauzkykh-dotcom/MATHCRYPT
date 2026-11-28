#!/usr/bin/env python3
"""Prepare (NOT publish) the v7.0.0 release artefacts.

* results/SHA256SUMS   — checksums of results/, figures/, site/index.html, offline/mathcrypt.html
* release/v7.0.0/MATHCRYPT_7.0.0_source.zip — `git archive` of HEAD (must be committed first)
* release/v7.0.0/SHA256SUMS — checksums of the release files
Nothing is uploaded; no tag is created; v6.0.0 artefacts are not touched.
"""
import hashlib, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = os.path.join(ROOT, "release", "v7.0.0")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    files = []
    for d in ("results", "figures"):
        for dp, _, fs in os.walk(os.path.join(ROOT, d)):
            files += [os.path.join(dp, f) for f in fs if f != "SHA256SUMS"]
    files += [os.path.join(ROOT, "site", "index.html"), os.path.join(ROOT, "offline", "mathcrypt.html")]
    with open(os.path.join(ROOT, "results", "SHA256SUMS"), "w") as fh:
        for p in sorted(files):
            fh.write(f"{sha(p)}  {os.path.relpath(p, ROOT)}\n")
    if subprocess.run(["git", "-C", ROOT, "status", "--porcelain"], capture_output=True, text=True).stdout.strip() and "--allow-dirty" not in sys.argv:
        print("working tree not clean: commit first (or --allow-dirty for a dry run)"); sys.exit(1)
    head = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    z = os.path.join(REL, "MATHCRYPT_7.0.0_source.zip")
    subprocess.run(["git", "-C", ROOT, "archive", "--format=zip", "--prefix=MATHCRYPT-7.0.0/", "-o", z, "HEAD"], check=True)
    rel_files = [z, os.path.join(ROOT, "site", "index.html")]
    with open(os.path.join(REL, "SHA256SUMS"), "w") as fh:
        fh.write(f"# source commit {head}\n")
        for p in rel_files:
            fh.write(f"{sha(p)}  {os.path.basename(p) if p == z else os.path.relpath(p, ROOT)}\n")
    print("prepared", z, "from", head)


if __name__ == "__main__":
    main()
