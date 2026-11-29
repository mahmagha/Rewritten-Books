#!/bin/sh
# One-time setup for books marked engine-xelatex (Moby-Dick: Hebrew and Greek in the Etymology).
# Needs fonts: TeX Gyre Pagella (OpenType) and Noto Serif Hebrew. fontspec v2.8a matches TeX Live 2022's LaTeX kernel.
set -e
mkdir -p "$HOME/texmf/tex/latex/fontspec" "$HOME/texmf/web2c"; cd "$(mktemp -d)"
curl -sL https://codeload.github.com/latex3/fontspec/tar.gz/refs/tags/v2.8a | tar xz; cd fontspec-*
tex fontspec.ins >/dev/null; cp fontspec.sty fontspec-xetex.sty fontspec-luatex.sty fontspec.cfg fontspec.lua "$HOME/texmf/tex/latex/fontspec/"
xetex -ini -etex -jobname=xelatex -interaction=nonstopmode '*xelatex.ini' >/dev/null; cp xelatex.fmt "$HOME/texmf/web2c/"
