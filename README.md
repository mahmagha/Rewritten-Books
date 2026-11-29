# Public-domain library build

One Markdown source per book, one script, four outputs: reading PDF, KDP print PDF, EPUB, HTML. All PDFs come from one shared LaTeX template, so the books read as a series.

## Layout

    build.sh                    build script: ./build.sh books/<name>
    tools/clean_gutenberg.py    Gutenberg .txt -> one Markdown file per Letter/Chapter
    tools/book.latex            shared pandoc LaTeX template (5.5x8.5in, TeX Gyre Pagella, running heads, chapter openers)
    tools/check_kdp.py          checks the print PDF against KDP paperback requirements
    tools/gutlib.py             helpers for the per-book prepare.py scripts
    books/<name>/prepare.py     optional: book-specific Gutenberg -> src/ script, with the word-count check
    tools/verse.lua             sets verse (line blocks) in a LaTeX verse environment
    books/<name>/book.yaml      metadata (title, author, date, rights, identifier, page setup)
    books/<name>/style.css      CSS for EPUB and HTML
    books/<name>/cover.jpg      optional, used as EPUB cover if present
    books/<name>/src/NN-*.md    the text, one file per section, read in filename order
    dist/                       outputs: <name>.pdf (reading), <name>-print.pdf (KDP), <name>.epub, <name>.html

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

## Books

| Book | Author | Gutenberg # | Status | Print PDF (trim, KDP gutter band, pages) |
| --- | --- | --- | --- | --- |
| Frankenstein | Mary Shelley | 84 | built | 5.5 x 8.5 in, 151-300 pp band (0.5 in min), inside margin 0.875 in, 206 pp |
| Pride and Prejudice | Jane Austen | 1342 | built  | 5.5 x 8.5 in, 301-500 pp band (0.625 in min), inside margin 1.0 in, 366 pp |
| Jane Eyre | Charlotte Brontë | 1260 | built | 5.5 x 8.5 in, gutter band min 0.625 in, inside margin 1.000in, 495 pp |
| Great Expectations | Charles Dickens | 1400 | built | 5.5 x 8.5 in, gutter band min 0.625 in, inside margin 1.000in, 494 pp |
| Dracula | Bram Stoker | 345 | built | 5.5 x 8.5 in, gutter band min 0.625 in, inside margin 1.000in, 390 pp |
| The Picture of Dorian Gray | Oscar Wilde | 174 | built | 5.5 x 8.5 in, gutter band min 0.5 in, inside margin 0.875in, 213 pp |
| The Great Gatsby | F. Scott Fitzgerald | 64317 | built | 5.5 x 8.5 in, gutter band min 0.375 in, inside margin 0.750in, 143 pp |
| A Room with a View | E. M. Forster | 2641 | built | 5.5 x 8.5 in, gutter band min 0.5 in, inside margin 0.875in, 201 pp |
| The Time Machine | H. G. Wells | 35 | built | 5.5 x 8.5 in, gutter band min 0.375 in, inside margin 0.750in, 92 pp |
| The Adventures of Sherlock Holmes | Arthur Conan Doyle | 1661 | built | 5.5 x 8.5 in, gutter band min 0.5 in, inside margin 0.875in, 271 pp |
| The Souls of Black Folk | W. E. B. Du Bois | 408 | built | 5.5 x 8.5 in, gutter band min 0.5 in, inside margin 0.875in, 184 pp |
| Moby-Dick; or, The Whale | Herman Melville | 2701 | built | 5.5 x 8.5 in, gutter band min 0.75 in, inside margin 1.125in, 640 pp |
| The Prophet | Kahlil Gibran | 58585 | built | 5.5 x 8.5 in, gutter band min 0.375 in, inside margin 0.750in, 67 pp |

## KDP print PDF

Requirements read from KDP's Paperback Submission Guidelines (kdp.amazon.com/en_US/help/topic/G201857950) on 29 Nov 2026: fonts embedded; no crop or trim marks, bookmarks, annotations or comments; minimum 24 pages; text at least 7 pt; no bleed, so outside margin at least 0.25 in; inside (gutter) margin by page count: 24-150 pp 0.375 in, 151-300 pp 0.5 in, 301-500 pp 0.625 in, 501-700 pp 0.75 in, 701-828 pp 0.875 in.

`build.sh` builds the print PDF, reads its page count, looks up the band and rebuilds until the band and the margin agree. The inside margin is the band minimum plus 0.375 in. Text block is fixed at 4.0 in wide (60 to 70 characters per line at 10 pt on 12.5 pt leading), so the outside margin is what is left (5.5 - 4.0 - inside). Top 0.8 in, bottom 0.95 in. Running heads and page numbers sit in the margins, outside the text block, never closer than 0.46 in to any edge. `tools/check_kdp.py` then checks trim size, embedded fonts, encryption, and the ink-to-edge distance on every page, and the build prints PASS or FAIL.

## Hebrew and Greek (Moby-Dick)

Moby-Dick's Etymology has Hebrew and Greek words, so that book has an `engine-xelatex` marker and builds with XeLaTeX (`tools/book-xe.latex`, same page design, trim and margins as `tools/book.latex`; `tools/hebgreek.lua` switches fonts for Hebrew and Greek runs; Noto Serif Hebrew for Hebrew, TeX Gyre Pagella for Greek). Run `tools/setup-xelatex.sh` once on a machine that has xetex but no xelatex format.
