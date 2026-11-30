#!/usr/bin/env python3
"""Phase 4, B4: scan EVERY blob reachable from the given refs of a repository (or bundle clone) for e-mail addresses,
credential-like assignments, known token formats, private keys and local home-directory paths.
Reviewed false positives are listed in ALLOW (path, match). Any other hit -> exit 1.
Usage: python3 scripts/scan_public_secrets.py <repo-dir> [refs...]   (default: --all)"""
import collections, re, subprocess, sys

PAT = {"email": rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
       "credential_assignment": rb"(?i)(api[_-]?key|secret|token|passwd|password)\s*[:=]\s*['\"][^'\"]{8,}",
       "aws_key": rb"AKIA[0-9A-Z]{16}", "github_token": rb"gh[pousr]_[A-Za-z0-9]{20,}",
       "private_key": rb"-----BEGIN [A-Z ]*PRIVATE KEY-----",
       # written as concatenated pieces so that this file does not match its own pattern
       "home_path": rb"/ho" rb"me/[a-z_][a-z0-9_-]*|/ro" rb"ot/|C:\\\\Us" rb"ers\\\\[^\\\\\s]+|/Us" rb"ers/[A-Za-z][^/\s]*"}
ALLOW = {  # reviewed 29 Nov 2026: not secrets
    ("email", b"m@m.conj"),                                   # tests/refs/ref_q.py: Python attribute access, not an address
    ("credential_assignment", b"secret: ')+(DHS.ok?T("),     # crypto.js / built HTML: Diffie-Hellman UI text "same secret: yes/no"
}
# Reviewed hits allowed ONLY in one specific path (kind, path, token prefix)
ALLOW_IN_PATH = {
    ("home_path", "scripts/scan_public_secrets.py", b"/r" b"oot/"),   # regex text in an earlier version of this scanner (commit 61c59aa), not a path
}


def main():
    repo = sys.argv[1]; refs = sys.argv[2:] or ["--all"]
    objs = subprocess.run(["git", "-C", repo, "rev-list", "--objects", *refs], capture_output=True, check=True).stdout.decode().split("\n")
    hits = collections.defaultdict(set)
    for line in objs:
        sha, _, path = line.partition(" ")
        if not sha or subprocess.run(["git", "-C", repo, "cat-file", "-t", sha], capture_output=True, text=True).stdout.strip() != "blob":
            continue
        data = subprocess.run(["git", "-C", repo, "cat-file", "-p", sha], capture_output=True).stdout
        for k, r in PAT.items():
            for m in re.finditer(r, data):
                tok = m.group(0)[:80]
                hits[k].add((path, tok))
    bad = 0
    for k, s in sorted(hits.items()):
        for path, tok in sorted(s):
            ok = any(k == ak and tok.startswith(at) for ak, at in ALLOW) or \
                any(k == ak and path == ap and tok.startswith(at) for ak, ap, at in ALLOW_IN_PATH)
            bad += not ok
            print(("allowed " if ok else "FINDING ") + k, path, tok.decode(errors="replace"))
    # identities in commit metadata
    ids = sorted(set(subprocess.run(["git", "-C", repo, "log", *refs, "--format=%an <%ae>%n%cn <%ce>"], capture_output=True, text=True).stdout.split("\n")) - {""})
    print("commit identities:", ids)
    print("RESULT:", "PASS" if bad == 0 else f"FAIL ({bad} unreviewed findings)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
