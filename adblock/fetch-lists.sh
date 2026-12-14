#!/bin/bash
# Download the filter lists in adblock/lists.txt and join them into one file
# for Ovizatri's built-in ad blocker (Firefox's content classifier, which
# runs Brave's adblock-rust engine). Usage: fetch-lists.sh <out-file>
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="$1"
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT
grep -v '^\s*#' "$here/lists.txt" | while read -r name url; do
  [ -z "$name" ] && continue
  echo "  list $name"
  curl -fsSL --retry 4 --retry-delay 5 "$url" | tr -d '\r' > "$tmp.one"
  n=$(grep -vc '^\s*\(!\|\[\|$\)' "$tmp.one" || true)
  if [ "$n" -lt 50 ]; then
    echo "error: list $name has only $n rules" >&2; exit 1
  fi
  echo "! ---- $name ($url)" >> "$tmp"
  cat "$tmp.one" >> "$tmp"
  echo >> "$tmp"
done
rm -f "$tmp.one"
rules=$(grep -vc '^\s*\(!\|\[\|$\)' "$tmp" || true)
if [ "$rules" -lt 100000 ]; then
  echo "error: only $rules rules in total, expected over 100000" >&2; exit 1
fi
mkdir -p "$(dirname "$out")"
mv "$tmp" "$out"; trap - EXIT
echo "  $rules rules, $(du -h "$out" | cut -f1) -> $out"
