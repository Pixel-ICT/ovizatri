#!/bin/sh
# Make the .deb and .rpm from dist/ovizatri-<version>.<arch>.tar.xz.
# Used by build.yml after a full build and by package.yml, which reuses the
# tarball of an earlier build so packaging fixes take minutes, not hours.
# usage: scripts/package.sh <x86_64|aarch64>   (needs dpkg-deb and rpmbuild)
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu
arch=$1
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
. ./upstream.conf
tarball="dist/ovizatri-$OVIZATRI_VERSION.$arch.tar.xz"
[ -f "$tarball" ] || { echo "missing $tarball" >&2; exit 1; }

# Release number: UTC build time, so every build is newer than the last one
# and dnf/apt offer it as an update.
release=${OVZ_RELEASE:-$(date -u +%Y%m%d%H%M)}
echo "Packaging $OVIZATRI_VERSION release $release"
packaging/deb/build-deb.sh "$OVIZATRI_VERSION" "$arch" "$release"

rpmsrc=$(mktemp -d)
trap 'rm -rf "$rpmsrc"' EXIT
cp "$tarball" LICENSE \
   packaging/linux/com.prithusanyal.Ovizatri.desktop \
   packaging/linux/com.prithusanyal.Ovizatri.metainfo.xml \
   packaging/linux/ovizatri-launcher.sh "$rpmsrc"/
tar -cf "$rpmsrc/ovizatri-icons.tar" -C packaging/icons hicolor
rpmbuild -bb packaging/rpm/ovizatri.spec \
  --define "_sourcedir $rpmsrc" --define "_rpmdir $root/dist" \
  --define "ovz_version $OVIZATRI_VERSION" --define "ovz_release $release" --define "ovz_arch $arch" \
  --target "$arch"
find dist -mindepth 2 -name '*.rpm' -exec mv {} dist/ \;

# Guard: the .rpm must not require any library that it bundles itself.
bundled=$(tar -tf "$tarball" | sed -n 's|.*/\(lib[^/]*\.so\)$|\1|p' | sort -u)
for rpmfile in dist/*.rpm; do
  for lib in $bundled; do
    if rpm -qp --requires "$rpmfile" | grep -q "^$lib"; then
      echo "error: $rpmfile requires bundled $lib (add it to __requires_exclude)" >&2
      exit 1
    fi
  done
done
(cd dist && sha256sum *.deb *.rpm > "SHA256SUMS-$arch")
cat "dist/SHA256SUMS-$arch"
