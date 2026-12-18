#!/bin/sh
# Publish the newest successful CI packages to the repositories
# (from build.yml, package.yml or the optimised release.yml, newest wins).
# Run by ovizatri-fetch.timer on the web server; needs `gh` logged in with
# read access to the GitHub repository.
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu
repo=${OVZ_REPO:-Pixel-ICT/ovizatri}
base=/srv/ovizatri
state=$base/last-published-run
latest=""
for wf in build.yml package.yml release.yml; do
  gh run list -R "$repo" -w "$wf" -b main -s success -L 1 \
    --json databaseId,createdAt --jq '.[] | "\(.createdAt) \(.databaseId)"' 2>/dev/null
done | sort | tail -1 > /tmp/ovz-latest || true
latest=$(cut -d' ' -f2 /tmp/ovz-latest)
[ -n "$latest" ] || { echo "no successful run found"; exit 0; }
[ "$latest" = "$(cat "$state" 2>/dev/null)" ] && exit 0
dir=$base/incoming/$latest
rm -rf "$dir"; mkdir -p "$dir"
for arch in x86_64 aarch64; do
  gh run download "$latest" -R "$repo" -n "ovizatri-$arch-packages" -D "$dir" 2>/dev/null || true
done
ls "$dir"/*.rpm "$dir"/*.deb >/dev/null 2>&1 || { echo "run $latest has no packages"; echo "$latest" > "$state"; exit 0; }
(cd "$dir" && sha256sum -c SHA256SUMS-* )
"$base/bin/publish.sh" "$dir"
echo "$latest" > "$state"
rm -rf "$dir"
