#!/usr/bin/env python3
# Deep-merge Ovizatri's policies.json over LibreWolf's. Ovizatri wins on
# conflicts; a value of null in Ovizatri's file deletes the key.
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
import json
import sys


def merge(base, over):
    for key, value in over.items():
        if key.startswith("__COMMENT__"):
            continue
        if value is None:
            base.pop(key, None)
        elif isinstance(value, dict) and isinstance(base.get(key), dict):
            merge(base[key], value)
        else:
            base[key] = value
    return base


with open(sys.argv[1], encoding="utf-8") as f:
    base = json.load(f)
with open(sys.argv[2], encoding="utf-8") as f:
    over = json.load(f)
json.dump(merge(base, over), sys.stdout, indent=4, ensure_ascii=False)
sys.stdout.write("\n")
