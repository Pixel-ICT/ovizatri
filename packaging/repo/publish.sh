#!/bin/sh
# Add Ovizatri packages to the signed dnf and apt repositories.
# Runs on the web server (prithuzserver). usage: publish.sh <dir with .rpm/.deb>
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu
src=$1
www=${OVZ_WWW:-/srv/ovizatri/www}
export GNUPGHOME=${OVZ_GNUPGHOME:-$HOME/.ovizatri-gnupg}
key=packages@ovizatri.prithusanyal.com
keep=3   # versions kept per architecture

# --- RPM (dnf) ---
for rpm in "$src"/*.rpm; do
  [ -e "$rpm" ] || continue
  arch=$(rpm -qp --qf '%{ARCH}' "$rpm" 2>/dev/null)
  mkdir -p "$www/rpm/$arch"
  cp "$rpm" "$www/rpm/$arch/"
  rpmsign --addsign --define "_gpg_name $key" --define "_gpg_path $GNUPGHOME" \
    "$www/rpm/$arch/$(basename "$rpm")" >/dev/null
done
for dir in "$www"/rpm/*/; do
  [ -d "$dir" ] || continue
  ls -1t "$dir"*.rpm 2>/dev/null | tail -n +$((keep + 1)) | xargs -r rm -f
  createrepo_c --quiet --update "$dir"
  rm -f "$dir/repodata/repomd.xml.asc"
  gpg --batch --yes --local-user "$key" --detach-sign --armor "$dir/repodata/repomd.xml"
done

# --- DEB (apt) ---
pool="$www/deb/pool/main"
mkdir -p "$pool"
for deb in "$src"/*.deb; do
  [ -e "$deb" ] || continue
  cp "$deb" "$pool/"
done
for a in amd64 arm64; do
  ls -1t "$pool"/*_"$a".deb 2>/dev/null | tail -n +$((keep + 1)) | xargs -r rm -f
done
cd "$www/deb"
for a in amd64 arm64; do
  d="dists/stable/main/binary-$a"
  mkdir -p "$d"
  apt-ftparchive --arch "$a" packages pool/main > "$d/Packages"
  gzip -9fk "$d/Packages"
done
apt-ftparchive \
  -o APT::FTPArchive::Release::Origin=Ovizatri \
  -o APT::FTPArchive::Release::Label=Ovizatri \
  -o APT::FTPArchive::Release::Suite=stable \
  -o APT::FTPArchive::Release::Codename=stable \
  -o APT::FTPArchive::Release::Architectures="amd64 arm64" \
  -o APT::FTPArchive::Release::Components=main \
  release dists/stable > dists/stable/Release.new
mv dists/stable/Release.new dists/stable/Release
gpg --batch --yes --local-user "$key" --clearsign -o dists/stable/InRelease dists/stable/Release
gpg --batch --yes --local-user "$key" --detach-sign --armor -o dists/stable/Release.gpg dists/stable/Release
echo "published from $src"
