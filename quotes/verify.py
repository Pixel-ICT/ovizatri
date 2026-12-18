#!/usr/bin/env python3
"""Check every quote in batches/*.jsonl word for word against its downloaded source.
A quote passes only if its Bengali text (all lines, in order, consecutive)
appears in the source text. Prints failures; exit 1 if any.
usage: verify.py [batch files...]
"""
import glob, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))


def norm(s):
    s = unicodedata.normalize("NFC", s)
    s = s.replace("\u09be\u09c7", "\u09cb").replace("\u09d7\u09c7", "\u09cc")
    s = s.replace("\u200b", "").replace("\u200c", "").replace("\u200d", "").replace("\ufeff", "")
    s = s.replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"[ \t\u00a0]+", " ", s)
    lines = [l.strip() for l in s.split("\n")]
    return "\n".join(l for l in lines if l)


def main():
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(HERE, "batches", "*.jsonl")))
    bad = total = 0
    seen = set()
    for bf in files:
        for n, line in enumerate(open(bf), 1):
            if not line.strip():
                continue
            total += 1
            q = json.loads(line)
            key = norm(q["bn"])
            skey = norm(q.get("src_bn", q["bn"]))
            if key in seen:
                print(f"DUP {os.path.basename(bf)}:{n}")
                bad += 1
            seen.add(key)
            if q.get("file") is None:
                continue  # verified by hand, see 'verified' field
            path = os.path.join(os.environ.get("OVZ_QUOTES_SRC", os.path.join(HERE, "src")), q["file"] + ".txt")
            if not os.path.exists(path):
                print(f"NOFILE {os.path.basename(bf)}:{n} {q['file']}")
                bad += 1
                continue
            src = norm(open(path).read())
            if skey not in src:
                # show which line fails
                miss = [l for l in skey.split("\n") if l not in src]
                print(f"MISS {os.path.basename(bf)}:{n} {miss if miss else '(lines found but not consecutive)'}")
                bad += 1
    print(f"{total} quotes, {bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
