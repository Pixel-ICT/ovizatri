# Ovizatri (অভিযাত্রী)

Ovizatri ("explorer") is a light, private web browser for Linux, built on
**Firefox ESR** with **LibreWolf's core privacy patches** and a Bengali
identity. Ovizatris are the Muktijoddha, the freedom fighters of 1971.

> Status: **Linux alpha (1.0a1, Firefox ESR 153.9)**. Not ready for daily use yet.

## What you get

- Firefox ESR engine with site isolation and the strict content sandbox kept on
- Cookies and logins kept when the browser closes
- No telemetry, studies, Pocket, sponsored content or AI chatbot
- uBlock Origin Lite built in (rules ready at startup), HTTPS-Only, Total Cookie Protection
- DNS over HTTPS with Quad9, on by default
- First-run choice of search engine (DuckDuckGo, Brave Search, Startpage,
  Mojeek, Google, Bing) and fingerprinting level (Strong or Lighter)
- A static new tab page: search, top sites and a daily 1971 quote in Bengali
  and English, with no network calls
- Tab overview grid (toolbar button or `Alt+Shift+O`), one ⋯ menu
- Idle tabs unloaded after 30 minutes (not pinned, audible or sharing tabs)
- Cream and dark themes that follow the system, in Bangladesh flag colours
- English and Bengali UI, following the system language
- Firefox Sync available

## How it is put together

```
Firefox ESR source (GPG + SHA-256 verified)
  + LibreWolf core patches and settings   patches/librewolf-keep.txt
  + Ovizatri's ESR rebases                 patches/esr-rebased/
  + Ovizatri patches                       patches/ovizatri/
  + settings overlay                       settings/
  + branding                               branding/
  + built-in add-on and theme              addon/
= Ovizatri
```

| Path | What it is |
| --- | --- |
| `upstream.conf` | Pinned Firefox ESR version and hash, LibreWolf commit, Ovizatri version |
| `scripts/prepare.sh` | Downloads, verifies and patches the source tree into `work/` |
| `scripts/build.sh` | Builds and packages a Linux tarball into `dist/` |
| `scripts/check-esr-rebase.sh` | Reports which LibreWolf patches apply to the pinned ESR |
| `scripts/rebase-workspace.sh` | Workspace for rebasing patches on a new ESR |
| `scripts/check-upstream.sh` | Tells you when a new ESR or LibreWolf commit is out |
| `settings/ovizatri.cfg` | Ovizatri's prefs, layered over LibreWolf's |
| `settings/search-engines.json` | Search engines and their picker order |
| `addon/extension/` | New tab, first-run picker, tab overview, idle-tab unloading |
| `addon/theme/` | Ovizatri theme (light and dark) |
| `packaging/` | Flatpak, RPM, DEB, desktop file, AppStream metadata, icons |
| `.github/workflows/` | Checks, builds, daily upstream watch |

See [docs/BUILDING.md](docs/BUILDING.md) to build it yourself.

## Licence

Ovizatri's own code is under the [Mozilla Public License 2.0](LICENSE), like
Firefox and LibreWolf, whose code it includes. uBlock Origin Lite (GPLv3) is
installed unmodified from addons.mozilla.org.

Ovizatri is based on Mozilla Firefox and LibreWolf. It is not made or endorsed
by Mozilla or the LibreWolf project. "Firefox" is a trademark of the Mozilla
Foundation.
