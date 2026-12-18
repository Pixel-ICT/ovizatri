# Daily 1971 quotes and pictures

The new tab page shows one quote and one picture per day (day number since
1 Jan 2026, modulo the list length, so nothing repeats until the list is used up).

* `batches/*.jsonl`: the collection. One quote per line:
  `{"file", "bn", "en", "source", "status", "src_bn"?, "note"?}`.
  `file` is the Bengali Wikisource page (as `fetch.py` saves it) the Bengali
  text was checked against. `status` is `ok` (ships) or `review` (waits for a
  decision, does not ship). `src_bn` holds the source's exact text when it has a
  misprint that `bn` corrects.
* `fetch.py PREFIX...`: downloads Wikisource pages to `src/` (slowly; Wikimedia
  rate-limits). `search.py` finds page titles.
* `verify.py`: checks every quote word for word against its downloaded source.
* `build.py OUT.json...`: writes the list. The browser ships
  `addon/extension/quotes/quotes.json`; the website serves the same file at
  https://ovizatri.prithusanyal.com/quotes/quotes.json, which the browser
  downloads once a day (no cookies, no user data), so new quotes appear without
  a browser update.
* `pictures/gen.py OUTDIR`: draws the built-in illustrations
  (`addon/extension/pictures/`). The website file may add a `pictures` list
  (`{url, caption, credit}`); only pictures from the Ovizatri website are used.

Editorial rules (from Prithu): nothing by or about Ziaur Rahman; no Islamist or
right-wing writers; political voices only Bangabandhu Sheikh Mujibur Rahman and
the left parties; poets and songwriters welcome. Public domain or permitted
texts only; anything unclear stays `review`. Translations are Ovizatri's own
unless the source says otherwise.
