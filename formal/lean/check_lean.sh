#!/usr/bin/env bash
# Phase 3 — machine-check the Lean models (Linux / macOS / WSL). Run from formal/lean:  bash check_lean.sh
# Installs elan (Lean version manager) if missing, adopts the Lean toolchain that Mathlib master currently requires,
# downloads the Mathlib build cache, builds, and writes evidence to build_evidence/ — send that folder back zipped.
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v lake >/dev/null 2>&1; then
  curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none
  export PATH="$HOME/.elan/bin:$PATH"
fi
# 1. refuse proof bypasses before building
if grep -RnwE 'sorry|admit' --include='*.lean' MathcryptFormal MathcryptFormal.lean; then echo "sorry/admit found"; exit 1; fi
if grep -RnE '^\s*axiom\s' --include='*.lean' MathcryptFormal; then echo "user axiom found"; exit 1; fi
# 2. same toolchain as Mathlib master (the commit actually used is then pinned in lake-manifest.json)
curl -sSfL https://raw.githubusercontent.com/leanprover-community/mathlib4/master/lean-toolchain -o lean-toolchain
lake update
lake exe cache get
mkdir -p build_evidence
lake build 2>&1 | tee build_evidence/build_log.txt
status=${PIPESTATUS[0]}
{ echo "date_utc: $(date -u +%FT%TZ)"; uname -a; cat lean-toolchain; lean --version; lake --version
  echo "mathlib rev: $(python3 -c "import json;print([p['rev'] for p in json.load(open('lake-manifest.json'))['packages'] if p['name']=='mathlib'][0])" 2>/dev/null)"
  echo "lake build exit status: $status"; } > build_evidence/environment.txt
cp lake-manifest.json lean-toolchain build_evidence/
sha256sum MathcryptFormal/*.lean MathcryptFormal.lean > build_evidence/source_sha256.txt
echo "exit status $status — send back: formal/lean/build_evidence/ (zip it)"
exit $status
