#!/usr/bin/env python3
"""Slow Wikisource title search: search.py "q1" "q2" ... (5 s between requests)."""
import json, sys, time, urllib.parse, urllib.request
UA = "OvizatriQuotes/0.2 (quote research for a browser new-tab page; slow)"
for q in sys.argv[1:]:
    url = "https://bn.wikisource.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "list": "search", "srsearch": q, "srlimit": 8, "format": "json", "srwhat": "text"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                d = json.load(r)
            break
        except Exception as e:
            time.sleep(30 * (attempt + 1))
    else:
        print("==", q, "FAILED", flush=True); continue
    print("==", q, flush=True)
    for x in d["query"]["search"]:
        print("   ", x["title"], flush=True)
    time.sleep(5)
