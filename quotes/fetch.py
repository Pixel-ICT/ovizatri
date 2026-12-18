#!/usr/bin/env python3
"""Download Bengali Wikisource pages under given prefixes as plain text (rendered HTML).
usage: fetch.py PREFIX [PREFIX...]   -> src/<title with / replaced by __>.txt
Skips files already fetched with real content.
"""
import html, json, urllib.error, os, re, sys, time, urllib.parse, urllib.request

API = "https://bn.wikisource.org/w/api.php"
UA = "OvizatriQuotes/0.2 (quote research for a browser new-tab page; 1 req per 3 s)"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
DELAY = 3.0


def fetch(url):
    for attempt in range(8):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read().decode("utf-8")
            time.sleep(DELAY)
            return data
        except urllib.error.HTTPError as e:
            if e.code == 404:
                print("missing", url, file=sys.stderr, flush=True)
                return None
            print("retry", attempt, e, file=sys.stderr, flush=True)
            time.sleep(20 * (attempt + 1))
        except Exception as e:
            print("retry", attempt, e, file=sys.stderr, flush=True)
            time.sleep(20 * (attempt + 1))
    raise SystemExit("failed: " + url)


def list_prefix(prefix):
    titles, cont = [], {}
    while True:
        p = {"action": "query", "list": "allpages", "apprefix": prefix, "aplimit": "500", "format": "json"}
        p.update(cont)
        d = json.loads(fetch(API + "?" + urllib.parse.urlencode(p)))
        titles += [x["title"] for x in d["query"]["allpages"]]
        if "continue" not in d:
            return titles
        cont = d["continue"]


def to_text(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", h, flags=re.S)
    h = re.sub(r'<span[^>]*class="[^"]*pagenum[^"]*"[^>]*>.*?</span>', "", h, flags=re.S)
    h = re.sub(r'<sup[^>]*class="reference".*?</sup>', "", h, flags=re.S)
    h = re.sub(r"<br\s*/?>|</p>|</div>|</h\d>|</li>|</tr>", "\n", h)
    h = re.sub(r"<[^>]+>", "", h)
    h = html.unescape(h)
    lines = [re.sub(r"[ \t\u00a0\u2003\u2002]+", " ", l).strip() for l in h.split("\n")]
    out, blank = [], False
    for l in lines:
        if not l:
            if not blank:
                out.append("")
            blank = True
        else:
            out.append(l)
            blank = False
    return "\n".join(out).strip()


def main():
    os.makedirs(OUT, exist_ok=True)
    for prefix in sys.argv[1:]:
        titles = list_prefix(prefix) if prefix.endswith("/") else [prefix]
        print(prefix, len(titles), "pages", flush=True)
        for t in titles:
            path = os.path.join(OUT, t.replace("/", "__") + ".txt")
            if os.path.exists(path) and os.path.getsize(path) > 300 and "too many requests" not in open(path).read():
                continue
            url = "https://bn.wikisource.org/wiki/" + urllib.parse.quote(t.replace(" ", "_")) + "?action=render"
            page = fetch(url)
            if page is None:
                continue
            text = to_text(page)
            with open(path, "w") as f:
                f.write("# " + t + "\n" + text + "\n")
        print(prefix, "done", flush=True)


if __name__ == "__main__":
    main()
