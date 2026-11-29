#!/usr/bin/env bash
# usage: tools/publish.sh slug "Title" "Author" ebook#   -> build, add README row, commit, push (only if the build passed)
set -euo pipefail
slug=$1; title=$2; author=$3; eb=$4
cd "$(dirname "$0")/.."
log=$(./build.sh books/$slug 2>&1) ; echo "$log" | grep -E 'pass|KDP|PASS|FAIL|Typo'
echo "$log" | grep -q '^PASS' || { echo "BUILD/CHECK FAILED for $slug"; exit 1; }
last=$(echo "$log" | grep 'pass [0-9]*:' | tail -1)
pages=$(echo "$last" | sed -E 's/.*: ([0-9]+) pages.*/\1/'); band=$(echo "$last" | sed -E 's/.*band min ([0-9.]+) in.*/\1/'); inner=$(echo "$last" | sed -E 's/.*used ([0-9.]+in).*/\1/')
python3 - "$title" "$author" "$eb" "$pages" "$band" "$inner" <<'PY'
import sys
t,a,e,p,b,i=sys.argv[1:]
r=open('README.md').read().rstrip('\n').split('\n')
row=f"| {t} | {a} | {e} | built | 5.5 x 8.5 in, gutter band min {b} in, inside margin {i}, {p} pp |"
k=max(n for n,l in enumerate(r) if l.startswith('| ') and 'Gutenberg' not in l and '---' not in l)
r.insert(k+1,row)
open('README.md','w').write('\n'.join(r)+'\n')
PY
git add -A
git -c user.name=Instinct -c user.email=noreply@instinct.local commit -q -m "Add $title (Gutenberg #$eb): sources, build outputs, KDP print PDF"
T=/home/sandbox/.vault/github-login-8b95bc/password; B=$(printf 'x-access-token:%s' "$(cat $T)" | base64 -w0)
git -c http.extraheader="Authorization: Basic $B" push -q origin main
echo "PUSHED $slug $(git rev-parse --short HEAD)"
