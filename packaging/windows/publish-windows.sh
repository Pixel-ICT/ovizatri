#!/usr/bin/env bash
# Publish a Windows test build on ovizatri.prithusanyal.com/windows/ and in
# cloudzuhause (Nextcloud). Runs on prithuzserver.
# usage: publish-windows.sh <dir with ovizatri-*.win64.zip, .installer.exe, SHA256SUMS-win64> <label e.g. test1>
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -euo pipefail
IN=$(realpath "$1"); L=$2
WWW=${OVZ_WWW:-/srv/ovizatri/www/windows}
NC=${OVZ_NC:-/mnt/nextcloud-data/WindowsApp/Ovizatri}
mkdir -p "$WWW" "$NC"

zip=$(ls "$IN"/ovizatri-*.win64.zip | head -n 1)
exe=$(ls "$IN"/ovizatri-*.win64.installer.exe | head -n 1)
( cd "$IN" && sha256sum -c SHA256SUMS-win64 )
ver=$(basename "$zip" .win64.zip); ver=${ver#ovizatri-}
# BuildID of this build (the browser compares it with its own).
bid=$(python3 -I -c 'import sys,zipfile,re
z=zipfile.ZipFile(sys.argv[1])
n=[x for x in z.namelist() if x.endswith("/application.ini")][0]
print(re.search(r"^BuildID=([0-9]{14})", z.read(n).decode(), re.M).group(1))' "$zip" 2>/dev/null || echo "")
SETUP="Ovizatri-$ver-$L-setup-win64.exe"
PORT="Ovizatri-$ver-$L-portable-win64.zip"

for pair in "$exe:$SETUP" "$zip:$PORT"; do
  src=${pair%%:*}; dst=${pair#*:}
  cp "$src" "$WWW/$dst.tmp" && mv "$WWW/$dst.tmp" "$WWW/$dst"
  cp "$src" "$NC/$dst"
done
( cd "$WWW" && sha256sum "$SETUP" "$PORT" > "SHA256SUMS-$L.txt" )
# Stable names that always mean "newest" (the home page links to these).
ln -f "$WWW/$SETUP" "$WWW/ovizatri-setup-win64.exe.tmp" && mv -f "$WWW/ovizatri-setup-win64.exe.tmp" "$WWW/ovizatri-setup-win64.exe"
ln -f "$WWW/$PORT" "$WWW/ovizatri-portable-win64.zip.tmp" && mv -f "$WWW/ovizatri-portable-win64.zip.tmp" "$WWW/ovizatri-portable-win64.zip"
chmod 644 "$WWW"/*

size() { du -m "$WWW/$1" | cut -f1; }
sum() { sha256sum "$WWW/$1" | cut -d' ' -f1; }
now=$(date -u '+%Y-%m-%d %H:%M UTC')

# Update notice feed for the browser (see the Windows updates plan).
cat > "$WWW/latest.json.tmp" <<EOF
{"version": "$ver", "label": "$L", "buildID": "$bid", "date": "$now",
 "installer": "https://ovizatri.prithusanyal.com/windows/$SETUP",
 "portable": "https://ovizatri.prithusanyal.com/windows/$PORT",
 "sha256": {"installer": "$(sum "$SETUP")", "portable": "$(sum "$PORT")"}}
EOF
python3 -m json.tool "$WWW/latest.json.tmp" > /dev/null && mv "$WWW/latest.json.tmp" "$WWW/latest.json"

cat > "$WWW/index.html" <<EOF
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Windows · Ovizatri</title><link rel="stylesheet" href="/assets/style.css"><link rel="icon" href="/assets/favicon.png"><script src="/assets/lang.js"></script></head>
<body><nav><a href="/"><img src="/assets/logo.png" alt="" width="40" height="40" style="vertical-align:middle;margin-right:.4rem">Ovizatri <span lang="bn">অভিযাত্রী</span></a>
<span class="lang"><button data-l="en">English</button> <button data-l="bn">বাংলা</button></span></nav>
<div class="en">
<h1>Ovizatri for Windows (test version)</h1>
<p>For Windows 10 and 11, 64-bit. Version $ver, $L, built $now.</p>
<p><a href="$SETUP"><b>Download the installer</b></a> ($(size "$SETUP") MB) &nbsp;·&nbsp; <a href="$PORT">Portable zip</a> ($(size "$PORT") MB, runs without installing: unzip it and open <code>ovizatri.exe</code>)</p>
<h2>"Windows protected your PC"</h2>
<p>This test version is not code-signed yet, so Windows shows a blue warning the first time you open it. Click <b>More info</b>, then <b>Run anyway</b>.</p>
<p>Updates: Ovizatri checks this page once a day and shows a notice when a newer version is ready. Installing it keeps your bookmarks, passwords and settings.</p>
<p class="note">Check the download: <a href="SHA256SUMS-$L.txt">SHA-256 checksums</a>.</p>
</div>
<div class="bn" lang="bn">
<h1>উইন্ডোজের জন্য Ovizatri (পরীক্ষামূলক সংস্করণ)</h1>
<p>উইন্ডোজ ১০ ও ১১, ৬৪-বিট। সংস্করণ $ver, $L, তৈরি $now।</p>
<p><a href="$SETUP"><b>ইনস্টলার ডাউনলোড করুন</b></a> ($(size "$SETUP") MB) &nbsp;·&nbsp; <a href="$PORT">পোর্টেবল zip</a> ($(size "$PORT") MB, ইনস্টল ছাড়াই চলে: আনজিপ করে <code>ovizatri.exe</code> খুলুন)</p>
<h2>"Windows protected your PC"</h2>
<p>এই পরীক্ষামূলক সংস্করণে এখনো কোড-সাইন নেই, তাই প্রথমবার খুললে উইন্ডোজ একটি নীল সতর্কবার্তা দেখায়। <b>More info</b>, তারপর <b>Run anyway</b> চাপুন।</p>
<p>আপডেট: Ovizatri দিনে একবার এই পাতা দেখে এবং নতুন সংস্করণ এলে জানিয়ে দেয়। নতুনটি ইনস্টল করলে আপনার বুকমার্ক, পাসওয়ার্ড ও সেটিংস থেকে যায়।</p>
</div>
<p class="note"><a href="/help/">Help</a> · <a href="/contact/">Contact</a> · <a href="/credits/">Credits</a> · <a href="https://github.com/Pixel-ICT/ovizatri">Source</a></p>
</body></html>
EOF
chmod 644 "$WWW/index.html"
[ -n "${OVZ_NC:-}" ] || sudo -n /snap/bin/nextcloud.occ files:scan --all >/dev/null 2>&1 || echo "note: Nextcloud rescan failed (files are there, may show later)"
echo "PUBLISHED $SETUP and $PORT"
