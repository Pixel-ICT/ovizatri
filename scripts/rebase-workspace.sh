#!/bin/sh
# Set up a small git workspace for rebasing LibreWolf's core patches onto a
# new Firefox ESR (yearly), or onto a new LibreWolf commit.
#
# It copies only the files the kept patches touch, commits them, applies the
# "as-is" patches, then tries each "rebased" patch from LibreWolf with
# --reject so you can fix the .rej hunks by hand. When done:
#   git -C <workspace> diff --cached HEAD > patches/esr-rebased/librewolf-core-esrNNN.patch
#
# usage: scripts/rebase-workspace.sh <firefox-esr-src> <librewolf-src> <workspace>
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
ff=$(cd "$1" && pwd)
lw=$(cd "$2" && pwd)
ws=$3

keep=$(grep -v '^\s*#' "$root/patches/librewolf-keep.txt" | awk 'NF')
rm -rf "$ws"
mkdir -p "$ws"
cd "$ws"
printf '%s\n' "$keep" | while read -r name mode; do
  grep -E '^(\+\+\+ b/|--- a/)' "$lw/patches/$name" | sed -E 's#^(\+\+\+|---) [ab]/##'
done | sort -u | while read -r f; do
  if [ -f "$ff/$f" ]; then mkdir -p "$(dirname "$f")"; cp "$ff/$f" "$f"; fi
done
git init -q
git add -A
git -c user.name=rebase -c user.email=rebase@localhost commit -qm "Firefox ESR base"

printf '%s\n' "$keep" | while read -r name mode; do
  [ "$mode" = as-is ] || continue
  git apply --index -C1 -p1 "$lw/patches/$name" || echo "NOW FAILING (was as-is): $name"
done
git -c user.name=rebase -c user.email=rebase@localhost commit -qm "LibreWolf as-is patches"

printf '%s\n' "$keep" | while read -r name mode; do
  [ "$mode" = rebased ] || continue
  echo "== $name"
  git apply --reject -C1 -p1 "$lw/patches/$name" || true
done
echo
echo "Fix these rejected hunks, then 'git add -A' (and delete the .rej files):"
find . -name '*.rej' -not -path './.git/*'
