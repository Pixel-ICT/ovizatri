#!/bin/sh
# Report whether Mozilla shipped a newer Firefox ESR, or LibreWolf moved on,
# since the versions pinned in upstream.conf. Used by the daily CI job.
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
. "$root/upstream.conf"

latest_esr=$(curl -fsSL https://product-details.mozilla.org/1.0/firefox_versions.json |
  python3 -c 'import json,sys; print(json.load(sys.stdin)["FIREFOX_ESR"].removesuffix("esr"))')
latest_lw=$(git ls-remote "$LW_GIT_URL" refs/heads/main | cut -f1)

status=0
if [ "$latest_esr" != "$FF_VERSION" ]; then
  echo "NEW FIREFOX ESR: $latest_esr (pinned $FF_VERSION). Security fixes: ship within 72 hours."
  status=1
else
  echo "Firefox ESR up to date: $FF_VERSION"
fi
if [ "$latest_lw" != "$LW_COMMIT" ]; then
  echo "LibreWolf moved: $latest_lw (pinned $LW_COMMIT). Review its patch changes."
else
  echo "LibreWolf up to date"
fi
exit $status
