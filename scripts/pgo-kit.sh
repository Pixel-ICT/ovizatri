#!/bin/sh
# Pack the part of the source tree that the PGO profile run needs, so it can
# run on a Windows machine without the full source (Windows is cross-compiled
# on Linux, but the training run needs real Windows). Same directories as
# Mozilla's build/sparse-profiles/profile-generate.
#
# usage: scripts/pgo-kit.sh   (after scripts/prepare.sh)
# Output: dist/pgo-kit.tar.gz
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu

root=$(cd "$(dirname "$0")/.." && pwd)
. "$root/upstream.conf"
src="$root/work/ovizatri-${OVIZATRI_VERSION}"
[ -d "$src" ] || { echo "run scripts/prepare.sh first" >&2; exit 1; }
mkdir -p "$root/dist"
# INSTALL tells mach that this is a partial tree.
[ -e "$src/INSTALL" ] || touch "$src/INSTALL"
tar -C "$src" -czf "$root/dist/pgo-kit.tar.gz" --transform 's,^,kit/,' \
  mach INSTALL build python config testing/mozbase testing/profiles \
  testing/talos/talos testing/web-platform/tests/tools/third_party/certifi \
  third_party/python third_party/webkit tools/quitter
ls -l "$root/dist/pgo-kit.tar.gz"
