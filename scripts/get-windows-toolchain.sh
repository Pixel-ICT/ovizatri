#!/bin/sh
# Fetch the Windows parts that a Windows cross-build on Linux needs and that
# `mach` can't download by itself:
#   - Visual Studio C runtime + Windows SDK, via Mozilla's get_vs.py
#     (Mozilla's own copy is not public)          -> ~/.mozbuild/vs
#   - Windows App SDK DLLs (no public toolchain for this ESR)
#                                                 -> ~/.mozbuild/winappsdk-x86_64-pc-windows-msvc
# Both come straight from Microsoft; the App SDK zip is checked against the
# SHA-256 pinned in Firefox's own taskcluster/kinds/fetch/toolchains.yml.
# scripts/build.sh --arch win64 uses them.
#
# usage: scripts/get-windows-toolchain.sh   (after scripts/prepare.sh)
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu

root=$(cd "$(dirname "$0")/.." && pwd)
. "$root/upstream.conf"
src="$root/work/ovizatri-${OVIZATRI_VERSION}"
state=${MOZBUILD_STATE_PATH:-$HOME/.mozbuild}
[ -d "$src" ] || { echo "run scripts/prepare.sh first" >&2; exit 1; }
for tool in curl unzip msiextract sha256sum; do
  command -v "$tool" >/dev/null 2>&1 || { echo "error: '$tool' is required (apt install msitools unzip)" >&2; exit 1; }
done
mkdir -p "$state"

if [ ! -d "$state/vs/VC" ]; then
  echo "==> Visual Studio files and Windows SDK (get_vs.py)"
  (cd "$src" && ./mach --no-interactive python --virtualenv build \
     taskcluster/scripts/misc/get_vs.py build/vs/vs2026.yaml "$state/vs")
fi

appsdk="$state/winappsdk-x86_64-pc-windows-msvc"
if [ ! -f "$appsdk/Microsoft.WindowsAppRuntime.dll" ]; then
  echo "==> Windows App SDK DLLs"
  # URL and checksum exactly as Firefox pins them.
  url='' sha='' ver=''
  eval "$(python3 -I - "$src" <<'PY'
import re, sys
src = sys.argv[1]
fetch = open(f"{src}/taskcluster/kinds/fetch/toolchains.yml").read()
block = fetch.split("\nwindowsappsdk-redist:", 1)[1].split("\n\n", 1)[0]
url = re.search(r"url:\s*(\S+)", block).group(1)
sha = re.search(r"sha256:\s*([0-9a-f]{64})", block).group(1)
misc = open(f"{src}/taskcluster/kinds/toolchain/misc.yml").read()
job = misc.split("\nwin64-WindowsAppSDK:", 1)[1].split("\n\n", 1)[0]
ver = re.search(r"arguments:\s*\['x64',\s*'([0-9.]+)'\]", job).group(1)
print(f"url='{url}' sha='{sha}' ver='{ver}'")
PY
)"
  tmp=$(mktemp -d)
  curl -qfsSL --http1.1 --retry 4 --retry-all-errors --proto =https --tlsv1.2 -o "$tmp/redist.zip" "$url"
  printf '%s  %s\n' "$sha" "$tmp/redist.zip" | sha256sum -c -
  (cd "$tmp" && unzip -q redist.zip "MSIX/win10-x64/Microsoft.WindowsAppRuntime.${ver}.msix" \
     && unzip -q -o "MSIX/win10-x64/Microsoft.WindowsAppRuntime.${ver}.msix" -d msix)
  mkdir -p "$appsdk"
  # The few DLLs Firefox needs (same list as build-WindowsAppSDK.sh).
  for dll in CoreMessagingXP.dll marshal.dll Microsoft.InputStateManager.dll \
             Microsoft.Internal.FrameworkUdk.dll Microsoft.UI.Composition.OSSupport.dll \
             Microsoft.UI.Input.dll Microsoft.UI.Windowing.Core.dll Microsoft.UI.Windowing.dll \
             Microsoft.WindowsAppRuntime.dll Microsoft.WindowsAppRuntime.Insights.Resource.dll; do
    cp "$tmp/msix/$dll" "$appsdk/"
  done
  rm -rf "$tmp"
fi
echo "Windows toolchain ready in $state"
