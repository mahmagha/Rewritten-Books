#!/usr/bin/env bash
# Build PDF, EPUB and HTML for one book from its Markdown source.
# usage: ./build.sh books/<name>      (outputs go to dist/<name>.pdf|epub|html)
set -euo pipefail
BOOK="${1:?usage: ./build.sh books/<name>}"
BOOK="${BOOK%/}"
NAME="$(basename "$BOOK")"
ROOT="$(cd "$(dirname "$0")" && pwd)"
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

echo "== PDF (pdfLaTeX)"
pandoc "${SRC[@]}" "${COMMON[@]}" --lua-filter="$ROOT/tools/verse.lua" --pdf-engine=pdflatex --template="$ROOT/tools/book.latex" --top-level-division=chapter \
  -V colorlinks=false -V links-as-notes=false -o "$OUT/$NAME.pdf"

ls -l "$OUT/$NAME".{pdf,epub,html}
