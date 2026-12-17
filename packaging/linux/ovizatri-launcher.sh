#!/bin/sh
# /usr/bin/ovizatri: starts Ovizatri (installed from scripts/package.sh;
# @LIBDIR@ is replaced with the install folder).
#
# Ovizatri 1.0a1 builds up to December 2026 kept your bookmarks, passwords
# and settings in ~/.librewolf (a name inherited from LibreWolf, which also
# made Ovizatri share that folder with a real LibreWolf). Newer builds use
# ~/.ovizatri. On the first start after the update the old folder is
# copied once; the old folder itself is left untouched.
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
app=@LIBDIR@/ovizatri
old="$HOME/.librewolf"
new="$HOME/.ovizatri"
if [ -n "$HOME" ] && [ ! -e "$new" ] && [ -f "$old/profiles.ini" ]; then
  # An older Ovizatri still running on that folder: open the window there.
  for lock in "$old"/*/lock; do
    [ -L "$lock" ] || continue
    pid=$(readlink "$lock" | sed 's/.*+//')
    case "$pid" in ''|*[!0-9]*) continue ;; esac
    if kill -0 "$pid" 2>/dev/null; then
      exec "$app" --profile "$(dirname "$lock")" "$@"
    fi
  done
  tmp="$new.copying.$$"
  if cp -a "$old" "$tmp" 2>/dev/null; then
    mv "$tmp" "$new"
  else
    rm -rf "$tmp"
  fi
fi
exec "$app" "$@"
