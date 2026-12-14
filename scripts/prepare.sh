#!/bin/sh
# Ovizatri source preparation pipeline.
#
#   Firefox ESR tarball (GPG signature + pinned SHA-256 verified)
#     + LibreWolf core patches and settings (pinned commit; see
#       patches/librewolf-keep.txt for which patches)
#     + Ovizatri's ESR rebases of the LibreWolf patches that need it
#     + Ovizatri patches, branding, settings overlay, built-in add-on, theme
#   = work/ovizatri-<version>/   (ready for ./mach build)
#
# usage: scripts/prepare.sh                # fetch + patch
#        SKIP_FETCH=1 scripts/prepare.sh   # reuse downloads already in work/
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu

root=$(cd "$(dirname "$0")/.." && pwd)
. "$root/upstream.conf"

work="$root/work"
mkdir -p "$work"
cd "$work"

ff_rel="${FF_VERSION}esr"
ff_tar="firefox-${ff_rel}.source.tar.xz"
ff_url="https://archive.mozilla.org/pub/firefox/releases/${ff_rel}/source/$ff_tar"
lw="$work/librewolf"
src="$work/ovizatri-${OVIZATRI_VERSION}"
ff_short=$(printf '%s' "$FF_VERSION" | cut -d. -f1-2)

log() { printf '\n==> %s\n' "$*"; }
# GNU patch if installed (allows fuzz), otherwise git apply with reduced context.
if command -v patch >/dev/null 2>&1; then
  apply() { patch -p1 -s --forward --no-backup-if-mismatch -i "$1"; }
else
  # Keep git from treating the Ovizatri repo above work/ as the target repo.
  apply() { GIT_CEILING_DIRECTORIES="$work" git apply -p1 -C1 --whitespace=nowarn "$1"; }
fi

for tool in curl gpg git python3 sha256sum tar; do
  command -v "$tool" >/dev/null 2>&1 || { echo "error: '$tool' is required" >&2; exit 1; }
done

# --- 1. LibreWolf source at the pinned commit -------------------------------
if [ ! -d "$lw/.git" ]; then
  log "Cloning LibreWolf source"
  git clone -q "$LW_GIT_URL" "$lw"
fi
git -C "$lw" cat-file -e "$LW_COMMIT^{commit}" 2>/dev/null || git -C "$lw" fetch -q origin
git -C "$lw" -c advice.detachedHead=false checkout -q --detach "$LW_COMMIT"

# --- 2. Firefox ESR source, verified -----------------------------------------
if [ "${SKIP_FETCH:-0}" != 1 ] || [ ! -f "$ff_tar" ]; then
  log "Downloading Firefox $ff_rel"
  curl -qfL --proto =https --tlsv1.2 -o "$ff_tar" "$ff_url"
  curl -qfL --proto =https --tlsv1.2 -o "$ff_tar.asc" "$ff_url.asc"
fi
log "Verifying Firefox source signature and checksum"
gnupghome=$(mktemp -d)
GNUPGHOME=$gnupghome gpg -q --import "$lw/assets/MOZILLA_PUBKEY.asc"
GNUPGHOME=$gnupghome gpg -q --verify "$ff_tar.asc" "$ff_tar"
rm -rf "$gnupghome"
printf '%s  %s\n' "$FF_SHA256" "$ff_tar" | sha256sum -c -

# --- 3. Fresh source tree ----------------------------------------------------
log "Extracting to $src"
rm -rf "$src" "firefox-$FF_VERSION"
tar -xf "$ff_tar"
mv "firefox-$FF_VERSION" "$src"
cd "$src"

# --- 4. LibreWolf's non-patch source changes (from its scripts/patch.sh) ----
log "Telemetry and AI removal"
# Have all pings follow the data-reporting preference (which is off).
find . -type f -name '*.yaml' -exec sed -i 's/follows_collection_enabled: false/follows_collection_enabled: true/g' {} +
# Remove the OpenAI integration.
rm -f toolkit/components/ml/content/backends/OpenAIPipeline.mjs
rm -rf toolkit/components/ml/vendor/openai/

# --- 5. Settings: LibreWolf's, with Ovizatri's layered on top ---------------
log "Merging settings"
mkdir -p lw
# File names stay as LibreWolf's patches expect them (internal only).
cat "$lw/settings/librewolf.cfg" "$root/settings/ovizatri.cfg" > lw/librewolf.cfg
cp "$lw/settings/defaults/pref/local-settings.js" lw/
python3 -I "$root/scripts/merge-policies.py" \
  "$lw/settings/distribution/policies.json" "$root/settings/policies.json" > lw/policies.json

# --- 6. LibreWolf core patches -----------------------------------------------
log "Applying LibreWolf core patches"
grep -v '^\s*#' "$root/patches/librewolf-keep.txt" | while read -r name mode; do
  [ -z "$name" ] && continue
  case "$mode" in
    as-is)   echo "  apply $name"; apply "$lw/patches/$name" ;;
    rebased) echo "  (rebased) $name" ;;
    *)       echo "error: bad mode '$mode' for $name" >&2; exit 1 ;;
  esac
done
for p in "$root"/patches/esr-rebased/*.patch; do
  echo "  apply esr-rebased/${p##*/}"
  apply "$p"
done
# Vendored Rust crates touched by the patches need fresh checksums.
python3 -I "$root/scripts/fix-cargo-checksums.py" third_party/rust/glean-core

# --- 7. Search engines for the first-run picker ------------------------------
log "Search engines"
python3 -I "$root/scripts/make-search-config.py" \
  services/settings/dumps/main/search-config-v2.json \
  "$lw/assets/search-config-v2.json" \
  "$root/settings/search-engines.json" > search-config-v2.json.new
mv search-config-v2.json.new services/settings/dumps/main/search-config-v2.json
python3 -I "$root/scripts/add-search-icons.py" services/settings/dumps/main \
  "$lw/assets" "$root/settings/search-icons"

# --- 8. Ovizatri branding, built-in add-on and theme -------------------------
log "Ovizatri branding"
rm -rf browser/branding/ovizatri
cp -R "$lw/themes/browser/branding/librewolf" browser/branding/ovizatri
rm -f browser/branding/ovizatri/file_librewolf.svg
cp -R "$root/branding/ovizatri/." browser/branding/ovizatri/

log "Ovizatri built-in add-on and theme"
rm -rf browser/extensions/ovizatri
cp -R "$root/addon" browser/extensions/ovizatri

log "Ad blocker filter lists"
bash "$root/adblock/fetch-lists.sh" browser/extensions/ovizatri/filters/filters.txt

# --- 9. Ovizatri patches -----------------------------------------------------
log "Applying Ovizatri patches"
grep -v '^\s*#' "$root/patches/ovizatri/series" | while read -r p; do
  [ -z "$p" ] && continue
  echo "  apply $p"
  apply "$root/patches/ovizatri/$p"
done
log "Ovizatri window layout and Help menu"
python3 "$root/scripts/ovizatri-ui.py" "$root" "$src"

# --- 10. mozconfig and version -----------------------------------------------
log "mozconfig and version"
cp "$root/build/mozconfig" mozconfig
sed -i "s/^export MOZ_PKG_VERSION=.*/export MOZ_PKG_VERSION=${OVIZATRI_VERSION}/" mozconfig
# Gecko's own version.txt stays as is (add-on and site compatibility);
# only the version shown in About changes: "Ovizatri 1.0a1 (ESR 153.9)".
printf '%s (ESR %s)' "$OVIZATRI_VERSION" "$ff_short" > browser/config/version_display.txt

# --- 11. UI languages: English and Bengali -----------------------------------
log "Fetching Bengali (bn) strings pinned to this ESR"
printf 'en-US\nbn\n' > browser/locales/shipped-locales
bn_rev=$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["bn"]["revision"])' \
  browser/locales/l10n-changesets.json)
mkdir -p lw/l10n
tmp=$(mktemp -d)
git -C "$tmp" init -q
git -C "$tmp" remote add origin https://github.com/mozilla-l10n/firefox-l10n.git
git -C "$tmp" fetch -q --depth 1 origin "$bn_rev"
git -C "$tmp" -c advice.detachedHead=false checkout -q FETCH_HEAD -- bn
rm -rf lw/l10n/bn
mv "$tmp/bn" lw/l10n/bn
rm -rf "$tmp"
# Ovizatri's own Bengali strings on top.
cp -R "$root/l10n/bn/." lw/l10n/bn/

log "Rebranding user-visible strings"
find . -path '*/appstrings.properties' -exec sed -i 's/Firefox/Ovizatri/g' {} +

log "Done. Source tree: $src"
echo "Next: scripts/build.sh"
