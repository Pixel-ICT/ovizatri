#!/usr/bin/env python3
# Add the Mojeek icon (from LibreWolf) and Ovizatri's own engine icons to the
# Remote Settings dump that ships inside the browser.
#
# usage: add-search-icons.py <dumps/main dir> <librewolf assets dir> <ovizatri icons dir>
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
import hashlib
import json
import os
import shutil
import sys

dump, lw_assets, ov_icons = sys.argv[1:4]
icons_dir = os.path.join(dump, "search-config-icons")
listing_path = os.path.join(dump, "search-config-icons.json")
engines = json.load(open(os.path.join(ov_icons, "..", "search-engines.json"), encoding="utf-8"))

listing = json.load(open(listing_path, encoding="utf-8"))
ts = max(r.get("last_modified", 0) for r in listing["data"])
new_ids = []

# Mojeek, exactly as LibreWolf ships it.
mojeek_id = "2c4b8834-030c-4097-a887-c7506689095c"
shutil.copy(os.path.join(lw_assets, mojeek_id), icons_dir)
shutil.copy(os.path.join(lw_assets, mojeek_id + ".meta.json"), icons_dir)
listing["data"].append(json.load(open(os.path.join(lw_assets, mojeek_id + ".meta.json"))))
new_ids.append(mojeek_id)

# Ovizatri's own icons.
for engine, spec in engines["icons"].items():
    data = open(os.path.join(ov_icons, spec["file"]), "rb").read()
    meta = {
        "schema": ts,
        "imageSize": 16,
        "attachment": {
            "hash": hashlib.sha256(data).hexdigest(),
            "size": len(data),
            "filename": spec["file"],
            "location": f"main-workspace/search-config-icons/{spec['id']}",
            "mimetype": spec["mimetype"],
        },
        "engineIdentifiers": [engine],
        "id": spec["id"],
        "last_modified": ts,
    }
    open(os.path.join(icons_dir, spec["id"]), "wb").write(data)
    json.dump(meta, open(os.path.join(icons_dir, spec["id"] + ".meta.json"), "w"))
    listing["data"].append(meta)
    new_ids.append(spec["id"])

json.dump(listing, open(listing_path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

# Register the files in moz.build so they are packaged.
mb_path = os.path.join(dump, "moz.build")
lines = open(mb_path, encoding="utf-8").read().split("\n")
icon_lines = [i for i, l in enumerate(lines) if '"search-config-icons/' in l]
if not icon_lines:
    sys.exit("error: no search-config-icons entries in moz.build")
indent = lines[icon_lines[0]][: len(lines[icon_lines[0]]) - len(lines[icon_lines[0]].lstrip())]
entries = {lines[i].strip() for i in icon_lines}
for icon_id in new_ids:
    entries.add(f'"search-config-icons/{icon_id}",')
    entries.add(f'"search-config-icons/{icon_id}.meta.json",')
block = [indent + e for e in sorted(entries)]
lines[icon_lines[0]: icon_lines[-1] + 1] = block
open(mb_path, "w", encoding="utf-8").write("\n".join(lines))
print(f"added icons: {', '.join(new_ids)}")
