# Public-domain library build

One Markdown source per book, one script, three outputs (PDF, EPUB, HTML).

## Layout

    build.sh                    build script: ./build.sh books/<name>
    tools/clean_gutenberg.py    Gutenberg .txt -> one Markdown file per Letter/Chapter
    tools/book.latex            pandoc LaTeX template (book class, 5.5x8.5in page)
    tools/verse.lua             sets verse (line blocks) in a LaTeX verse environment
    books/<name>/book.yaml      metadata (title, author, date, rights, identifier, page setup)
    books/<name>/style.css      CSS for EPUB and HTML
    books/<name>/cover.jpg      optional, used as EPUB cover if present
    books/<name>/src/NN-*.md    the text, one file per section, read in filename order
    dist/                       outputs: <name>.pdf, <name>.epub, <name>.html

## Build

Needs pandoc (2.9 or newer) and pdflatex with the `book` class and `lmodern`, `geometry`, `babel`.

    ./build.sh books/frankenstein

Outputs land in `dist/`. The EPUB contents and the PDF/HTML contents lists are generated from the `#` headings, one per file.

## Source conventions

- Each file starts with one `# Heading` (for example `# Chapter 3`). That heading is the table-of-contents entry. Add `{.unnumbered}` for front matter.
- Italics are `*word*`. Verse is a pandoc line block: each line starts with `| `.
- Quotes and dashes are typographic characters in the text itself (curly quotes, em dashes). Pandoc `smart` also converts any straight quotes.
- Files sort by their `NN-` prefix. `00-` is front matter.

## Add another book

1. Find the book's number on gutenberg.org and download the plain text, for example `https://gutenberg.pglaf.org/<d>/<n>/<n>-0.txt` (the gutenberg.org mirror list works if www.gutenberg.org is down). Check the file is complete: it must contain the `*** END OF` line.
2. `mkdir -p books/<name>/src && cp books/frankenstein/{book.yaml,style.css} books/<name>/`
3. `python3 tools/clean_gutenberg.py book.txt books/<name>/src`
4. If the book's headings are not `Letter N` / `Chapter N` (for example `CHAPTER I.`, `BOOK II`, `Part 1`), edit `HEADING_RE` at the top of `clean_gutenberg.py` and re-run. Check the file count against the book's contents list.
5. Edit `book.yaml` (title, author, date, identifier URL, rights).
6. Add a `00-front-matter.md` if you want a note on the text. Add any preface or dedication that is in the source as its own file.
7. `./build.sh books/<name>`, then open the three outputs.

## Check the text was not altered

The cleaner only removes the Gutenberg boilerplate, contents list and heading lines, and turns `_x_` into `*x*` and indented lines into verse. To confirm, compare the word lists of the source and the `src/` files (the Frankenstein run matched 74,940 words exactly).
