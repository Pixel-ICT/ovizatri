#!/bin/sh
# Step 2 of a split PGO build: run the instrumented build on Mozilla's
# training pages (build/pgo: Speedometer 3 and a set of saved pages) and
# collect the profile the optimised build is tuned with.
#
# usage: scripts/pgo-profile.sh <instrumented tarball> <output dir>
#   Needs the tree from scripts/prepare.sh and a display (run it under
#   xvfb-run on a server or in CI).
# Output: <output dir>/merged.profdata and <output dir>/en-US.log
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu

[ $# -eq 2 ] || { echo "usage: $0 <instrumented tarball> <output dir>" >&2; exit 2; }
root=$(cd "$(dirname "$0")/.." && pwd)
. "$root/upstream.conf"
src="$root/work/ovizatri-${OVIZATRI_VERSION}"
tarball=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
mkdir -p "$2"
out=$(cd "$2" && pwd)

[ -d "$src" ] || { echo "run scripts/prepare.sh first" >&2; exit 1; }
cd "$src"

# Same mozconfig as the builds, so mach finds the same toolchain.
cp "$root/build/mozconfig" mozconfig
./mach --no-interactive bootstrap --application-choice=browser

llvm_profdata="$HOME/.mozbuild/clang/bin/llvm-profdata"
[ -x "$llvm_profdata" ] || { echo "llvm-profdata not found at $llvm_profdata" >&2; exit 1; }

app=$(mktemp -d)
tar -xJf "$tarball" -C "$app"
binary=$(echo "$app"/*/ovizatri)
[ -x "$binary" ] || { echo "no ovizatri binary in $tarball" >&2; exit 1; }

# profileserver.py writes *.profraw into the current directory and
# merges them into merged.profdata there.
rm -f ./*.profraw merged.profdata
# MOZ_FETCHES_DIR: where profileserver.py looks for minidump-stackwalk
# (mach bootstrap puts it in ~/.mozbuild) to explain a crash.
MOZ_FETCHES_DIR="$HOME/.mozbuild" UPLOAD_PATH="$out" JARLOG_FILE="$out/en-US.log" LLVM_PROFDATA="$llvm_profdata" \
  ./mach python build/pgo/profileserver.py --binary "$binary"

mv merged.profdata "$out/"
rm -f ./*.profraw
rm -rf "$app"
ls -l "$out"
for f in merged.profdata en-US.log; do
  [ -s "$out/$f" ] || { echo "profile run did not produce $f" >&2; exit 1; }
done
echo "Profile ready in $out"
