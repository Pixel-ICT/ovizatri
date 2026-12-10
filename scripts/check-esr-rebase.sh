#!/bin/sh
# Dry-run every LibreWolf patch against a clean Firefox ESR tree and report
# which ones apply, which need a fuzz/offset, and which fail.
# For each failing patch, Ovizatri carries its own rebased copy in
# patches/esr-rebased/<same path>, which build/prepare.sh uses instead.
#
# usage: scripts/check-esr-rebase.sh <firefox-esr-src-dir> <librewolf-source-dir>
set -eu

ff=$(cd "$1" && pwd)
lw=$(cd "$2" && pwd)
here=$(cd "$(dirname "$0")/.." && pwd)

ok=0; fuzz=0; fail=0; rebased=0; skipped=0
failed_list=""

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

while read -r p || [ -n "$p" ]; do
  [ -z "$p" ] && continue
  case "$p" in \#*) continue ;; esac
  name=${p#patches/}
  if grep -qxF "$name" "$here/patches/librewolf-skip.txt" 2>/dev/null; then
    printf 'SKIP     %s (dropped by Ovizatri)\n' "$name"; skipped=$((skipped+1)); continue
  fi
  src="$lw/$p"
  if [ -f "$here/patches/esr-rebased/$name" ]; then
    src="$here/patches/esr-rebased/$name"; tag="(rebased) "
  else
    tag=""
  fi
  if out=$(cd "$ff" && git apply --check -p1 "$src" 2>&1); then rc=0; elif out=$(cd "$ff" && git apply --check -C1 -p1 "$src" 2>&1); then rc=0; out="fuzz"; else rc=1; fi
  if [ $rc -ne 0 ]; then
    printf 'FAIL     %s%s\n' "$tag" "$name"; fail=$((fail+1))
    failed_list="$failed_list $name"
    printf '%s\n' "$out" | grep -E "error:" | sed 's/^/           /'
  elif printf '%s' "$out" | grep -q 'fuzz'; then
    printf 'FUZZ     %s%s\n' "$tag" "$name"; fuzz=$((fuzz+1))
  else
    printf 'OK       %s%s\n' "$tag" "$name"; ok=$((ok+1))
  fi
  [ -n "$tag" ] && rebased=$((rebased+1))
done < "$lw/assets/patches.txt"

printf '\nApplied cleanly: %d, with fuzz: %d, failed: %d, skipped: %d (of which Ovizatri-rebased: %d)\n' \
  "$ok" "$fuzz" "$fail" "$skipped" "$rebased"
[ "$fail" -eq 0 ]
