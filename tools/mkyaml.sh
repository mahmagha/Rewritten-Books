#!/usr/bin/env bash
# usage: mkyaml.sh slug "Title" "Subtitle or empty" "Author" "date" ebook# "description" [lang en-GB|en-US]
slug=$1; lang=${8:-en-GB}; bl=british; [ "$lang" = en-US ] && bl=american
{
echo "title: \"$2\""; [ -n "$3" ] && echo "subtitle: \"$3\""
echo "author: \"$4\""; echo "lang: $lang"; echo "babel-lang: $bl"; echo "date: \"$5\""
echo 'publisher: "Public Domain Library"'
echo "identifier:"; echo "  - scheme: URL"; echo "    text: \"https://www.gutenberg.org/ebooks/$6\""
echo "rights: \"Public domain. Text from Project Gutenberg eBook #$6.\""
echo "description: \"$7\""
echo "# build settings"; echo "documentclass: book"; echo "classoption: [twoside,openany,10pt]"
echo 'geometry: "paperwidth=5.5in,paperheight=8.5in,margin=0.85in"'
} > books/$slug/book.yaml
[ -f books/$slug/style.css ] || cp books/frankenstein/style.css books/$slug/
