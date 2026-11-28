#!/bin/sh
# Regenerate paper/latex/main.tex from PAPER_DRAFT.md and compile it (needs pandoc + xelatex/latexmk).
set -e
cd "$(dirname "$0")"
mkdir -p latex/figures
cp ../figures/complexity_theory_vs_empirical.png ../figures/sac_heatmaps.png ../figures/verification_heatmap.png latex/figures/
sed 's#](../figures/#](figures/#g' PAPER_DRAFT.md > latex/paper_src.md
cd latex
pandoc paper_src.md -s -o main.tex --pdf-engine=xelatex -V mainfont="DejaVu Serif" -V monofont="DejaVu Sans Mono" \
  -V geometry:margin=2.2cm -V fontsize=10pt -V colorlinks=true \
  -M title="Mathematical Verification and Computational Analysis of AI-Assisted Cryptographic Software: A MATHCRYPT Case Study"
latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
latexmk -c >/dev/null
rm -f paper_src.md
echo "built paper/latex/main.pdf"
