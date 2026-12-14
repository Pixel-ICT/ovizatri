# Built-in ad blocker

Ovizatri blocks ads and trackers the way Brave does: with Brave's own
engine, [adblock-rust](https://github.com/brave/adblock-rust) (MPL 2.0).

Firefox ESR 153 already contains adblock-rust as its "content classifier"
(toolkit/components/content-classifier). It checks every request on the URL
classifier thread, next to Enhanced Tracking Protection, and respects the
per-site shield switch. Mozilla only uses it for tests so far; Ovizatri
turns it on:

- `lists.txt` lists the filter lists (decided 2026-12-13: Brave's defaults,
  EasyList, EasyPrivacy, uBlock filters, IndianList, plus cookie notices and
  annoyances).
- `fetch-lists.sh` downloads them and joins them into one file during
  `scripts/prepare.sh`. The file goes into the built-in add-on's jar
  (`addon/jar.mn`) as `chrome://browser/content/ovizatri/filters.txt`.
- `settings/ovizatri.cfg` (BUILT-IN AD BLOCKER) points the classifier at it.
- `patches/ovizatri/adblock-load-at-startup.patch` builds the engine when the
  classifier starts. Upstream only does this when a pref changes.

Measured on the laptop (2026-12-14): about 200,000 rules, ready about half a
second after the first request; ad requests blocked, normal files allowed.

Still to come: daily list updates from ovizatri.prithusanyal.com, a shield
with a counter, cosmetic filtering (hiding ad boxes) and scriptlets. Until
then uBlock Origin Lite also ships and handles the cosmetic part.

The lists are data under their own licences (EasyList: GPLv3 / CC BY-SA 3.0,
uAssets: GPLv3).
