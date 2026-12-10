#!/usr/bin/env python3
# Build Ovizatri's search-config-v2.json from Firefox ESR's and LibreWolf's,
# per settings/search-engines.json. Mozilla partner codes are stripped from
# every engine taken from Firefox: Ovizatri has no search deals.
#
# usage: make-search-config.py <firefox-config> <librewolf-config> <ovizatri-engines>
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
import copy
import fnmatch
import json
import sys

ff = json.load(open(sys.argv[1], encoding="utf-8"))["data"]
lw = json.load(open(sys.argv[2], encoding="utf-8"))["data"]
ov = json.load(open(sys.argv[3], encoding="utf-8"))

ts = max(r.get("last_modified", 0) for r in ff)


def engines(records):
    return [r for r in records if r.get("recordType") == "engine"]


def strip_partner(record):
    record = copy.deepcopy(record)

    def clean(obj):
        if isinstance(obj, dict):
            for key in ("partnerCode", "telemetrySuffix"):
                obj.pop(key, None)
            if "params" in obj:
                obj["params"] = [
                    p for p in obj["params"]
                    if "{partnerCode}" not in json.dumps(p)
                    and p.get("experimentConfig") is None
                    and p.get("searchAccessPoint") is None
                ]
                if not obj["params"]:
                    del obj["params"]
            for value in obj.values():
                clean(value)
        elif isinstance(obj, list):
            for value in obj:
                clean(value)

    clean(record)
    # Keep only the desktop, all-regions variant; drop distribution deals.
    variants = [v for v in record.get("variants", [])
                if not v["environment"].get("distributions")
                and not v["environment"].get("applications")]
    for v in variants:
        v.pop("subVariants", None)
    record["variants"] = variants or [{"environment": {"allRegionsAndLocales": True}}]
    return record


out = []
for pattern, spec in ov["engines"].items():
    source = {"librewolf": engines(lw), "firefox": engines(ff)}.get(spec["from"])
    if spec["from"] == "ovizatri":
        rec = dict(ov["records"][pattern])
        rec.setdefault("last_modified", ts)
        rec.setdefault("schema", ts)
        out.append(rec)
        continue
    matched = [r for r in source if fnmatch.fnmatchcase(r["identifier"], pattern)]
    if not matched:
        sys.exit(f"error: no engine matching {pattern!r} in {spec['from']} config")
    for r in matched:
        out.append(strip_partner(r) if spec["from"] == "firefox" else r)

# Records that are not engines: locales from Firefox, then our default/order.
for r in ff:
    if r.get("recordType") == "availableLocales":
        out.append(r)
out.append({
    "globalDefault": ov["default"],
    "globalDefaultPrivate": ov["default"],
    "id": "f3891684-2348-4e7a-9765-0c5d2d0ab1b9",
    "last_modified": ts, "schema": ts,
    "recordType": "defaultEngines",
})
out.append({
    "id": "3e1fed64-5ec7-4b1c-bedc-741fe3c59bc3",
    "last_modified": ts, "schema": ts,
    "orders": [{"environment": {"allRegionsAndLocales": True},
                "order": ov["order"] + ["wikipedia*"]}],
    "recordType": "engineOrders",
})

json.dump({"data": out, "timestamp": ts}, sys.stdout, indent=2, ensure_ascii=False)
sys.stdout.write("\n")
