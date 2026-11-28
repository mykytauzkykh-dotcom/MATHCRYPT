#!/bin/sh
# Regenerate paper/latex/main.tex from PAPER_DRAFT.md and compile it (needs pandoc >= 3, xelatex, latexmk).
# Phase 2: floats are placed where they are referenced ([H]), tables use booktabs at \small, sections are numbered.
set -e
cd "$(dirname "$0")"
mkdir -p latex/figures
cp ../figures/complexity_theory_vs_empirical.png ../figures/sac_heatmaps.png ../figures/verification_heatmap.png latex/figures/
cp PAPER_DRAFT.md latex/paper_src.md
cat > latex/header.tex <<'HDR'
\usepackage{float}
\floatplacement{figure}{H}
\usepackage{booktabs}
\usepackage{etoolbox}
\AtBeginEnvironment{longtable}{\small}
\setlength{\LTpre}{6pt}\setlength{\LTpost}{6pt}
\usepackage[font=small,labelfont=bf]{caption}
\usepackage{microtype}
HDR
cd latex
pandoc paper_src.md -s -o main.tex --number-sections --pdf-engine=xelatex -H header.tex \
  -V mainfont="DejaVu Serif" -V monofont="DejaVu Sans Mono" -V geometry:margin=2.1cm -V fontsize=10pt \
  -V colorlinks=true -V linkcolor=blue -V urlcolor=blue --columns=110
latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
latexmk -c >/dev/null
cp main.pdf ../PAPER_DRAFT.pdf
rm -f paper_src.md header.tex
echo "built paper/latex/main.pdf and paper/PAPER_DRAFT.pdf"
