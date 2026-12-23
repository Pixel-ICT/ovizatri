#!/bin/sh
# Merge the raw profiles of a PGO training run that happened on another
# machine (Windows) into the file scripts/build.sh --pgo-use needs, with the
# same LLVM version that builds the browser.
#
# usage: scripts/pgo-merge.sh <dir with *.profraw and en-US.log>
#   (after scripts/prepare.sh)   Output: <dir>/merged.profdata
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu

[ $# -eq 1 ] || { echo "usage: $0 <profile dir>" >&2; exit 2; }
root=$(cd "$(dirname "$0")/.." && pwd)
. "$root/upstream.conf"
src="$root/work/ovizatri-${OVIZATRI_VERSION}"
dir=$(cd "$1" && pwd)
[ -d "$src" ] || { echo "run scripts/prepare.sh first" >&2; exit 1; }

cd "$src"
cp "$root/build/mozconfig" mozconfig
./mach --no-interactive bootstrap --application-choice=browser
"$HOME/.mozbuild/clang/bin/llvm-profdata" merge -o "$dir/merged.profdata" "$dir"/*.profraw
rm -f "${dir:?}"/*.profraw   # several GB
ls -l "$dir"
for f in merged.profdata en-US.log; do
  [ -s "$dir/$f" ] || { echo "no usable $f from the profile run" >&2; exit 1; }
done
