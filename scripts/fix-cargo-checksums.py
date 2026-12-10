#!/usr/bin/env python3
# Recompute .cargo-checksum.json entries for vendored Rust crates after
# patching them, so cargo accepts the modified sources.
#
# usage: fix-cargo-checksums.py <crate dir> [<crate dir> ...]
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
import hashlib
import json
import os
import sys

for crate in sys.argv[1:]:
    path = os.path.join(crate, ".cargo-checksum.json")
    data = json.load(open(path, encoding="utf-8"))
    changed = 0
    for rel, old in data["files"].items():
        new = hashlib.sha256(open(os.path.join(crate, rel), "rb").read()).hexdigest()
        if new != old:
            data["files"][rel] = new
            changed += 1
    json.dump(data, open(path, "w", encoding="utf-8"), separators=(",", ":"))
    print(f"{crate}: {changed} checksum(s) updated")
