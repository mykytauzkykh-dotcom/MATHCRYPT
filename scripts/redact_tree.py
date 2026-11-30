#!/usr/bin/env python3
"""Phase 3, task 7 — redaction step used by make_public_history.sh inside `git filter-branch --tree-filter`.
Usage: python3 redact_tree.py <patterns-file>   (run in the root of a checked-out tree)
Deletes private/ and docs/research/LETTER_TO_PROF_*.md; replaces every name pattern (with an adjacent title, first
name and inflection) in text files by a neutral placeholder, and replaces the assistant's workspace paths. The patterns file is NOT part of the public tree."""
import glob
import os
import re
import shutil
import sys

pats = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
lat = [p for p in pats if p.isascii()]
cyr = [p for p in pats if not p.isascii()]


def alt(L):
    return "|".join(sorted(map(re.escape, L), key=len, reverse=True))


RL = re.compile(r"(?:Professor |Prof\. |professor )?(?:%s)(?:(?:\s+|-)(?:%s))*" % (alt(lat), alt(lat)), re.I) if lat else None
RC = re.compile(r"(?:[Пп]рофесор\w* )?(?:%s)\w*(?:\s+(?:%s)\w*)*" % (alt(cyr), alt(cyr))) if cyr else None

# built by concatenation so that this file does not itself contain (and redact) the literal path
WS = "/" + "home" + "/" + "claude" + "/"

shutil.rmtree("private", ignore_errors=True)
for f in glob.glob(os.path.join("docs", "research", "LETTER_TO_PROF_*.md")):
    os.remove(f)
for dp, dn, fn in os.walk("."):
    dn[:] = [d for d in dn if d != ".git"]
    for f in fn:
        p = os.path.join(dp, f)
        try:
            s = open(p, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        t = RL.sub("[external expert]", s) if RL else s
        t = RC.sub("[зовнішній експерт]", t) if RC else t
        # Phase 4: never publish the assistant's workspace paths
        t = t.replace(WS + "p2/repo", "<repository root>").replace(WS, "<workspace>/")
        if t != s:
            open(p, "w", encoding="utf-8").write(t)
