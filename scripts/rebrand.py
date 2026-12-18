#!/usr/bin/env python3
# Ovizatri full rebrand pass over a prepared source tree.
#
#   python3 scripts/rebrand.py <repo root> <source tree>
#
# Runs at the end of scripts/prepare.sh, after the Bengali strings are in
# place (lw/l10n/bn). It:
#   1. replaces "Firefox" with "Ovizatri" in user-visible strings
#      (English + Bengali), except names of Mozilla services Ovizatri
#      really uses (Sync, Monitor, Relay, ...) and "import from Firefox";
#   2. overrides whole messages from rebrand/l10n/<locale>/... (About
#      window, default bookmarks, onboarding, ...);
#   3. points help, terms and privacy links to ovizatri.prithusanyal.com;
#   4. replaces the About window links, the licence page header,
#      about:credits and about:mozilla, the default bookmarks folder;
#   5. moves the profile folder from ~/.librewolf to ~/.ovizatri and sets
#      the application vendor to Ovizatri.
# Legally required licence texts and true statements about Mozilla
# services (add-on store, certificate store, Sync) are left alone.
#
# Every change is checked: if upstream moved a string the script stops,
# so a future ESR update can't silently bring Firefox branding back.
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
import base64
import os
import re
import sys

SITE = "https://ovizatri.prithusanyal.com"
HELP = SITE + "/help/"

root, src = os.path.abspath(sys.argv[1]), sys.argv[2]
os.chdir(src)
changed = []


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


BACKUP = os.environ.get("OVZ_REBRAND_BACKUP")  # keep originals (testing)


def write(p, s):
    if BACKUP and p not in changed and os.path.exists(p):
        b = os.path.join(BACKUP, p)
        if not os.path.exists(b):
            os.makedirs(os.path.dirname(b), exist_ok=True)
            with open(p, "rb") as fi, open(b, "wb") as fo:
                fo.write(fi.read())
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)
    changed.append(p)


def sub(p, old, new, count=1):
    """Replace and insist that it matched (count="any": at least once)."""
    s = read(p)
    n = s.count(old)
    if n == 0 or (count != "any" and n != count):
        sys.exit(f"rebrand: {p}: expected {count} match(es) of {old!r}, found {n}")
    write(p, s.replace(old, new))


# ---------------------------------------------------------------------------
# 1. "Firefox" -> "Ovizatri" in strings
# ---------------------------------------------------------------------------
KEEP_AFTER = (r"Sync|Color|Monitor|Relay|Send|Focus|Profiler|Data|Telemetry|"
              r"for Android|Account|account|Nightly|Developer Edition|ESR")
FF = re.compile(r"(?<![\w.{$/-])Firefox(?!\s+(?:%s))(?![\w-])" % KEEP_AFTER)
FF_BN = re.compile(r"ফায়ারফক্স")
# Message ids whose "Firefox" means the real Firefox browser.
KEEP_IDS = {
    "migration-wizard-migrator-display-name-firefox",
}
SKIP_FILES = {
    # Term definitions handled in step 2 (Mozilla service names).
    "toolkit/toolkit/branding/brandings.ftl",
    # Remote debugging of the real Firefox for Android.
    "devtools/client/aboutdebugging.ftl",
    # Windows-only updater text (not shipped on Linux).
    "browser/updater/updater.ini",
}
L10N_ROOTS = {
    # l10n-repo relative path prefix -> en-US source dir
    "browser/": "browser/locales/en-US/",
    "toolkit/": "toolkit/locales/en-US/",
    "devtools/client/": "devtools/client/locales/en-US/",
    "devtools/shared/": "devtools/shared/locales/en-US/",
    "security/manager/": "security/manager/locales/en-US/",
    "dom/": "dom/locales/en-US/",
    "netwerk/": "netwerk/locales/en-US/",
}


def en_path(l10n_rel):
    for pre, d in L10N_ROOTS.items():
        if l10n_rel.startswith(pre):
            return d + l10n_rel[len(pre):]
    sys.exit("rebrand: no en-US mapping for " + l10n_rel)


def string_files():
    """(locale, l10n-relative path, real path) of every string file."""
    for pre, d in L10N_ROOTS.items():
        for dirpath, _, files in os.walk(d):
            for f in files:
                p = os.path.join(dirpath, f)
                yield "en-US", pre + p[len(d):], p
    bn = "lw/l10n/bn/"
    for dirpath, _, files in os.walk(bn):
        for f in files:
            p = os.path.join(dirpath, f)
            yield "bn", p[len(bn):], p


VALUE_LINE = re.compile(r"^(\s*\.?[\w.-]+\s*=\s*)(.*)$")


def rebrand_value(v, bn):
    v = FF.sub("Ovizatri", v)
    if bn:
        v = FF_BN.sub("Ovizatri", v)
    return v


def rebrand_strings(path, bn):
    s = read(path)
    out = []
    cur_id = None
    ext = path.rsplit(".", 1)[-1]
    for line in s.split("\n"):
        st = line.strip()
        if not st or st.startswith("#") or st.startswith("<!--"):
            out.append(line)
            continue
        if ext == "dtd":
            m = re.match(r'^(\s*<!ENTITY\s+[\w.-]+\s+")(.*)("\s*>.*)$', line)
            out.append(m.group(1) + rebrand_value(m.group(2), bn) + m.group(3)
                       if m else line)
            continue
        m = VALUE_LINE.match(line)
        if m and not line[0].isspace():
            cur_id = m.group(1).split("=")[0].strip()
        if cur_id in KEEP_IDS or (ext == "ftl" and cur_id and cur_id.startswith("-")):
            out.append(line)
            continue
        if m:
            out.append(m.group(1) + rebrand_value(m.group(2), bn))
        elif line[:1].isspace():  # FTL continuation line
            out.append(rebrand_value(line, bn))
        else:
            out.append(line)
    s2 = "\n".join(out)
    if s2 != s:
        write(path, s2)


for loc, rel, p in list(string_files()):
    if rel in SKIP_FILES or not p.endswith((".ftl", ".properties", ".dtd", ".ini")):
        continue
    rebrand_strings(p, loc == "bn")

# ---------------------------------------------------------------------------
# 2. Whole-message overrides (rebrand/l10n/<locale>/<l10n path>.ftl)
# ---------------------------------------------------------------------------
ENTRY = re.compile(r"^(-?[A-Za-z][\w-]*)\s*=")


def ftl_entries(text):
    """{id: (first line, end line)} of each message/term in FTL text."""
    out = {}
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        m = ENTRY.match(lines[i])
        if not m:
            i += 1
            continue
        j = i + 1
        while j < len(lines) and (lines[j].startswith((" ", "\t")) or
                                  (lines[j] == "" and j + 1 < len(lines) and
                                   lines[j + 1].startswith((" ", "\t")))):
            j += 1
        out[m.group(1)] = (i, j)
        i = j
    return out


def apply_ftl_override(target, override_text, may_append):
    s = read(target) if os.path.exists(target) else ""
    over = ftl_entries(override_text)
    olines = override_text.split("\n")
    for mid, (a, b) in over.items():
        block = "\n".join(olines[a:b]).rstrip("\n")
        cur = ftl_entries(s)
        if mid in cur:
            lines = s.split("\n")
            ca, cb = cur[mid]
            lines[ca:cb] = [block]
            s = "\n".join(lines)
        elif may_append:
            s = s.rstrip("\n") + "\n" + block + "\n"
        else:
            sys.exit(f"rebrand: {target}: message {mid} not found (upstream changed?)")
    write(target, s)


ov_root = os.path.join(root, "rebrand", "l10n")
for loc in ("en-US", "bn"):
    base = os.path.join(ov_root, loc)
    for dirpath, _, files in os.walk(base):
        for f in files:
            if not f.endswith(".ftl"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, f), base)
            text = read(os.path.join(dirpath, f))
            if loc == "en-US":
                apply_ftl_override(en_path(rel), text, may_append=False)
            else:
                t = os.path.join("lw/l10n/bn", rel)
                os.makedirs(os.path.dirname(t), exist_ok=True)
                # Missing Bengali messages fall back to English; adding
                # ours gives a Bengali text instead.
                apply_ftl_override(t, text, may_append=True)

# ---------------------------------------------------------------------------
# 3. Help, terms and privacy links -> Ovizatri's site
# ---------------------------------------------------------------------------
END = r"[^\"'\s<)`]*"
URL_RULES = [
    (r"https://support\.mozilla\.org/1/(?:firefox|mobile)/%VERSION%/%OS%/%LOCALE%/", HELP),
    (r"https://support\.mozilla\.org/(?:%LOCALE%/|[a-z]{2,3}(?:-[A-Z]{2})?/)?kb/", HELP),
    (r"https://support\.mozilla\.org/(?:%LOCALE%/|[a-z]{2,3}(?:-[A-Z]{2})?/)?products/firefox" + END, HELP),
    (r"https://support\.mozilla\.org/?(?=[\"'\s<)`])", HELP),
    (r"https://(?:www\.)?mozilla\.org/(?:%LOCALE%/|[a-z]{2}(?:-[A-Z]{2})?/)?privacy/firefox/?" + END, SITE + "/privacy/"),
    (r"https://(?:www\.)?mozilla\.org/(?:%LOCALE%/|[a-z]{2}(?:-[A-Z]{2})?/)?about/legal/terms/firefox/?" + END, SITE + "/terms/"),
    (r"https://(?:www\.)?mozilla\.org/(?:%LOCALE%/)?firefox/(?:geolocation|xr)/", HELP + "permissions"),
    (r"https://(?:www\.)?mozilla\.org/(?:%LOCALE%/)?firefox/%VERSION%/tour/", HELP),
]
URL_RULES = [(re.compile(a), b) for a, b in URL_RULES]
# ".../help/<slug>?utm_..." -> keep the slug only.
UTM = re.compile(re.escape(HELP) + r"([\w%-]*)\?utm_" + END)
SLUG = re.compile(re.escape(HELP) + r"([\w%#-]*)")
URL_DIRS = ["browser", "toolkit", "modules/libpref", "services", "dom/base",
            "docshell", "uriloader", "netwerk/base", "widget/gtk", "lw"]
URL_EXT = (".js", ".mjs", ".jsx", ".html", ".xhtml", ".ftl", ".properties", ".inc",
           ".cpp", ".h", ".yaml", ".json", ".cfg")
SKIP_DIR = re.compile(r"/(tests?|docs|storybook|crashtests|mochitest|xpcshell|browser-tests)(/|$)")


def rewrite_urls(p):
    try:
        s = read(p)
    except (UnicodeDecodeError, OSError):
        return False
    if "support.mozilla.org" not in s and "mozilla.org/" not in s:
        return False
    s2 = s
    for rx, rep in URL_RULES:
        s2 = rx.sub(rep, s2)
    s2 = UTM.sub(lambda m: HELP + m.group(1), s2)
    # Help topic names: "firefox-backup" -> "ovizatri-backup".
    s2 = SLUG.sub(lambda m: HELP + m.group(1).replace("firefox", "ovizatri"), s2)
    if s2 != s:
        write(p, s2)
        return True
    return False


n_url = 0
for d in URL_DIRS:
    for dirpath, dirnames, files in os.walk(d):
        if SKIP_DIR.search("/" + dirpath):
            dirnames[:] = []
            continue
        for f in files:
            if f.endswith(URL_EXT) and not f.startswith("test_"):
                n_url += rewrite_urls(os.path.join(dirpath, f))
for loc, rel, p in list(string_files()):
    if loc == "bn" and p.endswith((".ftl", ".properties")):
        n_url += rewrite_urls(p)
print(f"rebrand: help/terms/privacy links rewritten in {n_url} files")

# ---------------------------------------------------------------------------
# 4. About window, licence header, about:credits, bookmarks
# ---------------------------------------------------------------------------
about = "browser/base/content/aboutDialog.xhtml"
sub(about, 'href="https://www.mozilla.org/?utm_source=firefox-browser&#38;utm_medium=firefox-desktop&#38;utm_campaign=about-dialog"',
    f'href="{SITE}/"', count=2)
sub(about, 'href="https://foundation.mozilla.org/?form=firefox-about"', f'href="{SITE}/feedback/"')
sub(about, 'href="https://www.mozilla.org/contribute/?utm_source=firefox-browser&#38;utm_medium=firefox-desktop&#38;utm_campaign=about-dialog"',
    f'href="{SITE}/contact/"')
s = read(about)
bad = re.findall(r'href="https?://[^"]*(?:mozilla|firefox)[^"]*"', s)
if bad:
    sys.exit(f"rebrand: {about} still links to {bad}")

write("browser/base/content/overrides/app-license.html",
      read(os.path.join(root, "rebrand", "app-license.html")))

redir = "docshell/base/nsAboutRedirector.cpp"
sub(redir, '{"credits", "https://www.mozilla.org/credits/",', f'{{"credits", "{SITE}/credits/",')
sub(redir, '{"mozilla", "chrome://global/content/mozilla.html",', f'{{"mozilla", "{SITE}/credits/",')

# Default bookmarks: one "Ovizatri" folder (texts in rebrand/l10n).
bm = "browser/base/content/default-bookmarks.html"
with open(os.path.join(root, "branding/ovizatri/default32.png"), "rb") as f:
    icon = "data:image/png;base64," + base64.b64encode(f.read()).decode()
s = read(bm)
start = s.index('<dt><h3 data-l10n-id="default-bookmarks-firefox-heading">')
end = s.index("</dl><p>", start) + len("</dl><p>")
folder = f'''<dt><h3 data-l10n-id="default-bookmarks-firefox-heading">default-bookmarks-firefox-heading</h3></dt>
        <dl><p>
            <dt><a href="{SITE}/help/" icon="{icon}" data-l10n-id="default-bookmarks-firefox-get-help">default-bookmarks-firefox-get-help</a></dt>
            <dt><a href="{SITE}/feedback/" icon="{icon}" data-l10n-id="default-bookmarks-firefox-community">default-bookmarks-firefox-community</a></dt>
            <dt><a href="{SITE}/" icon="{icon}" data-l10n-id="default-bookmarks-firefox-about">default-bookmarks-firefox-about</a></dt>
        </dl><p>'''
write(bm, s[:start] + folder + s[end:])

# ---------------------------------------------------------------------------
# 5. Profile folder ~/.ovizatri, vendor "Ovizatri"
# ---------------------------------------------------------------------------
sub("toolkit/moz.configure", 'default="LibreWolf",', 'default="Ovizatri",')
sub("toolkit/moz.configure", 'default="librewolf",', 'default="ovizatri",')
sub("browser/moz.configure", 'imply_option("MOZ_APP_VENDOR", "Mozilla")',
    'imply_option("MOZ_APP_VENDOR", "Ovizatri")')
xre = "toolkit/xre/nsXREDirProvider.cpp"
sub(xre, '".librewolf"', '".ovizatri"', count="any")
sub(xre, '"LibreWolf"', '"Ovizatri"', count="any")
sub(xre, "share/librewolf/extensions", "share/ovizatri/extensions", count="any")

# ---------------------------------------------------------------------------
# 6. Windows file properties (Explorer: Properties > Details) of ovizatri.exe
#    and its DLLs. module.ver is Latin-1, so edit it as bytes, ASCII only.
# ---------------------------------------------------------------------------
ver = "browser/app/module.ver"
with open(ver, "rb") as f:
    data = f.read()
lines = []
for line in data.split(b"\n"):
    if line.startswith(b"WIN32_MODULE_COMPANYNAME="):
        line = b"WIN32_MODULE_COMPANYNAME=Pixel-ICT"
    elif line.startswith(b"WIN32_MODULE_COPYRIGHT="):
        line = (b"WIN32_MODULE_COPYRIGHT=Pixel-ICT and the Firefox and Mozilla "
                b"developers; available under the MPL 2 license.")
    elif line.startswith(b"WIN32_MODULE_TRADEMARKS="):
        line = b"WIN32_MODULE_TRADEMARKS=Ovizatri is built on Firefox by Mozilla."
    lines.append(line)
new = b"\n".join(lines)
if b"Pixel-ICT" not in new or b"Mozilla Corporation" in new:
    sys.exit(f"rebrand: {ver}: company name not found")
with open(ver, "wb") as f:
    f.write(new)
changed.append(ver)

print(f"rebrand: {len(set(changed))} files changed")
