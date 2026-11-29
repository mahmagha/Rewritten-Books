#!/usr/bin/env bash
# Build reading PDF, KDP print PDF, EPUB and HTML for one book from its Markdown source.
# usage: ./build.sh books/<name>   (outputs: dist/<name>.pdf, <name>-print.pdf, .epub, .html)
set -euo pipefail
BOOK="${1:?usage: ./build.sh books/<name>}"
BOOK="${BOOK%/}"
NAME="$(basename "$BOOK")"
ROOT="$(cd "$(dirname "$0")" && pwd)"
export PATH="$ROOT/tools:$PATH"   # tools/xelatex wrapper (books with engine-xelatex)
OUT="$ROOT/dist"; mkdir -p "$OUT"
cd "$ROOT/$BOOK" 2>/dev/null || cd "$BOOK"
SRC=(src/*.md)                       # numeric prefixes give reading order
META=book.yaml
CSS=style.css
COMMON=(--metadata-file="$META" --from=markdown+smart-auto_identifiers --toc --toc-depth=1)

echo "== HTML"
pandoc "${SRC[@]}" "${COMMON[@]}" --standalone --self-contained --css="$CSS" \
  --top-level-division=chapter -o "$OUT/$NAME.html"

echo "== EPUB"
EXTRA=(); [ -f cover.jpg ] && EXTRA+=(--epub-cover-image=cover.jpg)
pandoc "${SRC[@]}" "${COMMON[@]}" --css="$CSS" --epub-chapter-level=1 "${EXTRA[@]}" \
  -o "$OUT/$NAME.epub"

TEXTW=4.0   # text block width in inches, fixed for every book (60-70 characters per line, measured)
latex_pdf() { # $1 output pdf, $2 inner margin, $3.. extra pandoc args. Keeps the LaTeX log next to the PDF as .log
  local o="$1" inner="$2"; shift 2; local d; d="$(mktemp -d)"
  local tpl="$ROOT/tools/book.latex" eng=pdflatex xf=()
  if [ -f engine-xelatex ]; then tpl="$ROOT/tools/book-xe.latex"; eng=xelatex; xf=(--lua-filter="$ROOT/tools/hebgreek.lua" -t latex-smart); fi
  pandoc "${SRC[@]}" "${COMMON[@]}" --lua-filter="$ROOT/tools/verse.lua" "${xf[@]}" -s \
    --template="$tpl" --top-level-division=chapter \
    -V innermargin="$inner" -V textwidth="${TEXTW}in" "$@" -o "$d/book.tex"
  ( cd "$d" && for r in 1 2; do $eng -interaction=nonstopmode -halt-on-error book.tex >/dev/null || { tail -30 book.log >&2; exit 1; }; done )
  cp "$d/book.pdf" "$o"; cp "$d/book.log" "${o%.pdf}.log"
}
# KDP minimum inside (gutter) margin by page count (kdp.amazon.com, Paperback Submission Guidelines)
band_for() { local p=$1
  if   [ "$p" -le 150 ]; then echo 0.375; elif [ "$p" -le 300 ]; then echo 0.5
  elif [ "$p" -le 500 ]; then echo 0.625; elif [ "$p" -le 700 ]; then echo 0.75
  else echo 0.875; fi; }
# our inside margin = KDP minimum + 0.375in of reading room, so no band is ever met only at its limit
inner_for() { python3 -c "print('%.3fin' % ($1 + 0.375))"; }

echo "== PDF (reading)"
latex_pdf "$OUT/$NAME.pdf" 0.875in -V reading=1

echo "== PDF (KDP print)"
band=0.375; tmp="$(mktemp -d)"
for i in 1 2 3 4 5; do
  inner="$(inner_for $band)"
  latex_pdf "$tmp/p.pdf" "$inner" -V printnote="Printed with an inside margin of $inner and $(python3 -c "print('%.3f' % (5.5 - $TEXTW - ${inner%in}))")in outside margin."
  pages=$(pdfinfo "$tmp/p.pdf" | awk '/^Pages:/{print $2}')
  need=$(band_for "$pages")
  echo "   pass $i: $pages pages, gutter band min $need in, inside margin used $inner"
  if python3 -c "import sys; sys.exit(0 if float('$need')<=float('$band') else 1)"; then break; fi
  band=$need
done
cp "$tmp/p.pdf" "$OUT/$NAME-print.pdf"; cp "$tmp/p.log" "$OUT/$NAME-print.log"
python3 "$ROOT/tools/check_kdp.py" "$OUT/$NAME-print.pdf" "$need"
python3 "$ROOT/tools/check_typo.py" "$OUT/$NAME-print.pdf" "$tmp/p.log"
ls -l "$OUT/$NAME".{pdf,epub,html} "$OUT/$NAME-print.pdf"
