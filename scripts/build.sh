#!/bin/sh
# Build and package Ovizatri from the tree made by scripts/prepare.sh.
#
# usage: scripts/build.sh [--arch x86_64|aarch64|win64] [--release]
#                         [--pgo-generate | --pgo-use DIR]
#   --release       LTO + PGO in one go (instrumented build, profile run,
#                   final build). Needs ~32 GB RAM and many hours.
#   --pgo-generate  step 1 of a split PGO build: an instrumented build.
#                   Output: dist/ovizatri-instrumented.<arch>.tar.xz (win64: .zip)
#                   Then run scripts/pgo-profile.sh on it (step 2); for win64
#                   see scripts/pgo-kit.sh, the profile run needs real Windows.
#   --pgo-use DIR   step 3: optimised build (PGO + LTO) using
#                   DIR/merged.profdata and DIR/en-US.log from step 2.
#   Splitting lets each step fit in GitHub's 6 h job limit.
#
# Output: dist/ovizatri-<version>.<arch>.tar.xz (+ .sha256)
#
# --arch win64 cross-compiles for 64-bit Windows from Linux, the way Mozilla
# builds Firefox for Windows. It needs the Visual Studio/Windows SDK files in
# $WINSYSROOT (default ~/.mozbuild/vs) and the Windows App SDK DLLs; run
# scripts/get-windows-toolchain.sh first. Output: dist/ovizatri-<version>.win64.zip
# (portable) and dist/ovizatri-<version>.win64.installer.exe.
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu

root=$(cd "$(dirname "$0")/.." && pwd)
. "$root/upstream.conf"
src="$root/work/ovizatri-${OVIZATRI_VERSION}"
arch=$(uname -m)
release=0
pgo=
pgo_dir=

while [ $# -gt 0 ]; do
  case "$1" in
    --arch) arch=$2; shift 2 ;;
    --release) release=1; shift ;;
    --pgo-generate) pgo=generate; shift ;;
    --pgo-use) pgo=use; pgo_dir=$(cd "$2" && pwd); shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

[ -d "$src" ] || { echo "run scripts/prepare.sh first" >&2; exit 1; }
cd "$src"

# Fresh mozconfig each time, then machine-specific options.
cp "$root/build/mozconfig" mozconfig
sed -i "s/^export MOZ_PKG_VERSION=.*/export MOZ_PKG_VERSION=${OVIZATRI_VERSION}/" mozconfig
if [ "$arch" = win64 ]; then
  winsysroot=${WINSYSROOT:-$HOME/.mozbuild/vs}
  [ -d "$winsysroot" ] || { echo "no Windows SDK in $winsysroot (see windows.yml)" >&2; exit 1; }
  # clang-cl takes GCC-style -f options only behind /clang:.
  sed -i -e 's|-ftrivial-auto-var-init=zero -fwrapv|/clang:-ftrivial-auto-var-init=zero /clang:-fwrapv|' mozconfig
  appsdk=${MOZ_WINDOWS_APP_SDK_DIR:-$HOME/.mozbuild/winappsdk-x86_64-pc-windows-msvc}
  cat >> mozconfig <<MOZ
ac_add_options --target=x86_64-pc-windows-msvc
# Let configure download Mozilla's public Windows build tools (wine, NSIS,
# 7-Zip, UPX, dxc, ...); bootstrap is off by default outside mozilla-central.
ac_add_options --enable-bootstrap
export WINSYSROOT=$winsysroot
export MOZ_WINDOWS_APP_SDK_DIR=$appsdk
MOZ
elif [ "$arch" != "$(uname -m)" ]; then
  echo "ac_add_options --target=${arch}-unknown-linux-gnu" >> mozconfig
fi
if [ "$release" = 1 ]; then
  cat >> mozconfig <<'MOZ'
ac_add_options --enable-lto=cross
ac_add_options MOZ_PGO=1
MOZ
fi
if [ "$pgo" = generate ]; then
  echo "ac_add_options --enable-profile-generate=cross" >> mozconfig
  # The training run drives the browser with a small helper add-on; this
  # build is never given to users.
  sed -i 's/^export MOZ_REQUIRE_SIGNING=.*/export MOZ_REQUIRE_SIGNING=/' mozconfig
elif [ "$pgo" = use ]; then
  for f in merged.profdata en-US.log; do
    [ -s "$pgo_dir/$f" ] || { echo "missing $pgo_dir/$f" >&2; exit 1; }
  done
  cat >> mozconfig <<MOZ
ac_add_options --enable-profile-use=cross
ac_add_options --with-pgo-profile-path=$pgo_dir/merged.profdata
ac_add_options --with-pgo-jarlog=$pgo_dir/en-US.log
ac_add_options --enable-lto=cross
MOZ
fi
if [ "$release" != 1 ]; then
  # CI builds: no debug symbols. Saves several GB of RAM when linking
  # libxul and keeps the build inside a 16 GB machine.
  echo "ac_add_options --disable-debug-symbols" >> mozconfig
fi
# Optional cap on parallel jobs for small machines (e.g. OVIZATRI_JOBS=3).
if [ -n "${OVIZATRI_JOBS:-}" ]; then
  echo "mk_add_options MOZ_PARALLEL_BUILD=$OVIZATRI_JOBS" >> mozconfig
  export CARGO_BUILD_JOBS="$OVIZATRI_JOBS"
fi
if command -v sccache >/dev/null 2>&1; then
  echo "ac_add_options --with-ccache=sccache" >> mozconfig
fi

./mach --no-interactive bootstrap --application-choice=browser
./mach build

mkdir -p "$root/dist"
if [ "$pgo" = generate ]; then
  # Packaging the instrumented build also records which files start-up
  # reads (the jar log). Only en-US is needed for the profile run.
  ./mach package
  out="$root/dist/ovizatri-instrumented.${arch}.tar.xz"
  if [ "$arch" = win64 ]; then
    out="$root/dist/ovizatri-instrumented.win64.zip"
    cp obj-*/dist/ovizatri-*.win64.zip "$out"
  else
    cp obj-*/dist/ovizatri-*.tar.xz "$out"
  fi
  echo "Built $out"
  exit 0
fi
./mach package-multi-locale --locales en-US bn

if [ "$arch" = win64 ]; then
  # Packaging for Windows makes the portable zip and, from that same zip,
  # the NSIS installer (obj-*/dist/*.installer.exe).
  base="$root/dist/ovizatri-${OVIZATRI_VERSION}.win64"
  zip=$(ls obj-*/dist/ovizatri-*.win64.zip | head -n 1)
  exe=$(find obj-*/dist -maxdepth 3 -name '*.installer.exe' | head -n 1)
  [ -n "$zip" ] && [ -n "$exe" ] || { ls -R obj-*/dist | head -50; exit 1; }
  cp "$zip" "$base.zip"
  cp "$exe" "$base.installer.exe"
  (cd "$root/dist" && sha256sum "${base##*/}.zip" "${base##*/}.installer.exe" > SHA256SUMS-win64)
  echo "Built $base.zip and $base.installer.exe"
  exit 0
fi

out="$root/dist/ovizatri-${OVIZATRI_VERSION}.${arch}.tar.xz"
cp obj-*/dist/ovizatri-*.tar.xz "$out"
(cd "$root/dist" && sha256sum "${out##*/}" > "${out##*/}.sha256")
echo "Built $out"
