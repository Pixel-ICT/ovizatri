#!/bin/sh
# Build a .deb (Ubuntu/Debian) from the release tarball made by scripts/build.sh.
# usage: packaging/deb/build-deb.sh <version> <x86_64|aarch64> [release]
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu
version=$1
arch=$2
release=${3:-1}
root=$(cd "$(dirname "$0")/../.." && pwd)
case "$arch" in
  x86_64) debarch=amd64 ;;
  aarch64) debarch=arm64 ;;
  *) echo "unknown arch $arch" >&2; exit 2 ;;
esac
debversion=$(printf '%s' "$version" | sed 's/a/~a/')-$release
pkg=$(mktemp -d)
trap 'rm -rf "$pkg"' EXIT

mkdir -p "$pkg/usr/lib/ovizatri" "$pkg/usr/bin" "$pkg/DEBIAN" \
         "$pkg/usr/share/applications" "$pkg/usr/share/metainfo" \
         "$pkg/usr/share/doc/ovizatri"
tar -xf "$root/dist/ovizatri-$version.$arch.tar.xz" --strip-components=1 -C "$pkg/usr/lib/ovizatri"
# Launcher script: moves 1.0a1 profiles from ~/.librewolf to ~/.ovizatri.
sed "s#@LIBDIR@#/usr/lib/ovizatri#" "$root/packaging/linux/ovizatri-launcher.sh" > "$pkg/usr/bin/ovizatri"
chmod 755 "$pkg/usr/bin/ovizatri"
install -m644 "$root/packaging/linux/com.prithusanyal.Ovizatri.desktop" "$pkg/usr/share/applications/"
install -m644 "$root/packaging/linux/com.prithusanyal.Ovizatri.metainfo.xml" "$pkg/usr/share/metainfo/"
# Same icon set as the .rpm: every PNG size plus scalable and symbolic SVGs.
for f in $(cd "$root/packaging/icons" && find hicolor -type f); do
  name=$(basename "$f" | sed 's/^ovizatri/com.prithusanyal.Ovizatri/')
  install -Dm644 "$root/packaging/icons/$f" "$pkg/usr/share/icons/$(dirname "$f")/$name"
done
cp "$root/LICENSE" "$pkg/usr/share/doc/ovizatri/copyright"

size_kb=$(du -sk "$pkg/usr" | cut -f1)
cat > "$pkg/DEBIAN/control" <<CTRL
Package: ovizatri
Version: $debversion
Architecture: $debarch
Maintainer: Pixel-ICT (Prithu Sanyal) <security@ovizatri.prithusanyal.com>
Installed-Size: $size_kb
Depends: libgtk-3-0 | libgtk-3-0t64, libdbus-glib-1-2, libasound2 | libasound2t64, libx11-xcb1
Recommends: fonts-noto-core
Provides: www-browser, gnome-www-browser
Section: web
Priority: optional
Homepage: https://ovizatri.prithusanyal.com
Description: Light, private web browser (অভিযাত্রী)
 Ovizatri is a web browser built on Firefox ESR and LibreWolf's privacy
 patches: light on memory, ad blocking built in, encrypted DNS, no
 telemetry, in English and Bengali. Not affiliated with Mozilla or LibreWolf.
CTRL
cat > "$pkg/DEBIAN/postinst" <<'POST'
#!/bin/sh
set -e
if [ "$1" = configure ]; then
  update-alternatives --install /usr/bin/x-www-browser x-www-browser /usr/bin/ovizatri 40
fi
POST
cat > "$pkg/DEBIAN/prerm" <<'PRE'
#!/bin/sh
set -e
if [ "$1" = remove ]; then
  update-alternatives --remove x-www-browser /usr/bin/ovizatri
fi
PRE
chmod 755 "$pkg/DEBIAN/postinst" "$pkg/DEBIAN/prerm"
mkdir -p "$root/dist"
dpkg-deb --root-owner-group --build "$pkg" "$root/dist/ovizatri_${debversion}_${debarch}.deb"
