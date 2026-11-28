#!/bin/sh
# Phase 3: Word version of the manuscript from PAPER_DRAFT.md (needs pandoc >= 3). Figures are taken from figures/.
set -e
cd "$(dirname "$0")/.."
pandoc paper/PAPER_DRAFT.md -o paper/PAPER_DRAFT.docx --number-sections --resource-path=.:paper
echo "built paper/PAPER_DRAFT.docx"
