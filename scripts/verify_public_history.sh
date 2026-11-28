#!/usr/bin/env bash
# Phase 3, task 7 — verify that a repository (or a bundle) cannot reveal the expert's name or private files.
#   bash scripts/verify_public_history.sh <repo-dir-or-.bundle> <patterns-file>
# Checks, over EVERY object in the object database (reachable or not), every commit message, every tag, and every
# path ever committed: no pattern (case-insensitive) and no private/ or LETTER_TO_PROF path. Exit 1 on any finding.
set -euo pipefail
T=$1; PAT=$(cd "$(dirname "$2")" && pwd)/$(basename "$2"); TMP=""
if [ -f "$T" ]; then TMP=$(mktemp -d); git clone -q --mirror "$T" "$TMP/r.git"; T="$TMP/r.git"; fi
cd "$T"; fail=0
RX=$(paste -sd'|' "$PAT")
echo "refs:"; git for-each-ref --format='  %(refname) %(objectname:short)'
n=$(git cat-file --batch-all-objects --batch-check | wc -l)
hits=$(git cat-file --batch-all-objects --batch 2>/dev/null | grep -a -c -i -E "$RX" || true)
echo "objects scanned: $n; objects/lines matching patterns: $hits"; [ "$hits" = 0 ] || fail=1
msg=$(git log --all --format='%B%n%an%n%ae%n%cn%n%ce' | grep -c -i -E "$RX" || true)
echo "commit messages/identities matching: $msg"; [ "$msg" = 0 ] || fail=1
paths=$(git log --all --name-only --format= | sort -u | grep -c -i -E '^private/|LETTER_TO_PROF' || true)
echo "private/ or letter paths in any commit: $paths"; [ "$paths" = 0 ] || fail=1
fsck_out=$(git fsck --full --unreachable --no-reflogs 2>&1) && fsck_ok=1 || fsck_ok=0
echo "git fsck: $([ $fsck_ok = 1 ] && echo clean || echo ERRORS); unreachable objects: $(echo "$fsck_out" | grep -c '^unreachable' || true)"
[ $fsck_ok = 1 ] || { echo "$fsck_out" | head -5; fail=1; }
[ -n "$TMP" ] && rm -rf "$TMP"
[ $fail = 0 ] && echo "RESULT: PASS" || echo "RESULT: FAIL"
exit $fail
