#!/usr/bin/env bash
# Phase 3, task 7 — build a PUBLICATION-SAFE history in a separate clone. The source repository is not modified.
#
#   bash scripts/make_public_history.sh <source-repo> <output-dir> <patterns-file> [branch=research/v7.0-phase3]
#
# * Commits already on the public `main` (= v6.0.0 history on GitHub) are kept byte-identical.
# * Every later commit is rewritten (git filter-branch, tree filter):
#     - private/ and docs/research/LETTER_TO_PROF_*.md are deleted;
#     - every occurrence of the expert's name (patterns-file: one literal per line, kept OUTSIDE the public tree)
#       is replaced by "[external expert]" / "[зовнішній експерт]" (scripts/redact_tree.py);
#   commit order, author/committer dates and messages are preserved.
# * All other refs (remote-tracking, original/*, other branches) are deleted, reflogs expired, objects pruned.
# * public_commit_map.tsv maps old -> new commit hashes (the blinded-study files cite the old local hashes).
# Then run scripts/verify_public_history.sh on the output. Nothing is pushed.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
SRC=$(cd "$1" && pwd); OUT=$2; PAT=$(cd "$(dirname "$3")" && pwd)/$(basename "$3"); BR=${4:-research/v7.0-phase3}
[ -e "$OUT" ] && { echo "$OUT exists - choose a new directory"; exit 1; }
git clone -q --no-local --no-hardlinks "$SRC" "$OUT"
cd "$OUT"
git checkout -q -b public/v7.0.0 "origin/$BR"
git branch -q -f main origin/main
BASE=$(git rev-parse main)
export FILTER_BRANCH_SQUELCH_WARNING=1 PAT REDPY="$HERE/redact_tree.py"
git filter-branch -f --tree-filter 'python3 "$REDPY" "$PAT"' -- "$BASE..public/v7.0.0" >/dev/null
# keep only main, the public branch and the v6.0.0 tag
git symbolic-ref --delete refs/remotes/origin/HEAD 2>/dev/null || true
for r in $(git for-each-ref --format='%(refname)'); do
  case "$r" in refs/heads/main|refs/heads/public/v7.0.0|refs/tags/v6.0.0) ;; *) git update-ref -d "$r";; esac
done
git remote remove origin
git reflog expire --expire=now --all
git gc -q --prune=now --aggressive
# old -> new map (matched by author date + subject, both preserved by filter-branch)
{ printf 'old\tnew\tsubject\n'
  join -t $'\t' <(git -C "$SRC" log --format='%at %s%x09%H' "$BASE..$BR" | sort) \
                <(git log --format='%at %s%x09%H' "$BASE..public/v7.0.0" | sort) | awk -F'\t' '{print $2"\t"$3"\t"$1}'
} > ../public_commit_map.tsv
mv ../public_commit_map.tsv "$OUT.commit_map.tsv"
echo "public history ready in $OUT (branch public/v7.0.0); map: $OUT.commit_map.tsv"
