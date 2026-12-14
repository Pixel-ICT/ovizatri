#!/usr/bin/env python3
# Ovizatri browser-window changes, applied to the prepared Firefox source.
# Uses exact text edits with checks, so an ESR update that moves the code
# fails loudly here instead of building something half-changed.
#
#  * One-row layout: back/forward, tabs, downloads, tab overview, library and
#    the ⋯ menu in the tab row; the address bar opens over it on demand.
#  * Active tab shows the domain, a reload button and a ⋮ menu.
#  * Help menu: Mozilla-only entries hidden (ui/ovizatri.css).
#  * Ovizatri's own mouse pointer (ui/cursors) in widget/gtk.
#
# usage: scripts/ovizatri-ui.py <repo root> <firefox source dir>
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
import os
import re
import shutil
import sys

root, src = sys.argv[1], sys.argv[2]


def edit(path, old, new, after=None):
    full = os.path.join(src, path)
    with open(full, encoding="utf-8") as f:
        text = f.read()
    start = 0
    if after is not None:
        start = text.find(after)
        if start < 0:
            sys.exit(f"ovizatri-ui: anchor not found in {path}: {after[:60]!r}")
    i = text.find(old, start)
    if i < 0:
        sys.exit(f"ovizatri-ui: text not found in {path}: {old[:80]!r}")
    if after is None and text.count(old) != 1:
        sys.exit(f"ovizatri-ui: text not unique in {path}: {old[:80]!r}")
    text = text[:i] + new + text[i + len(old):]
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"  edited {path}")


CUI = "browser/components/customizableui/CustomizableUI.sys.mjs"
WIDGET = "ovizatri_ovizatri_prithusanyal_com-browser-action"

# 1. Default toolbar placements.
edit(CUI,
     '      lazy.resetPBMToolbarButtonEnabled ? "reset-pbm-toolbar-button" : null,\n'
     '    ].filter(name => name);\n',
     '      lazy.resetPBMToolbarButtonEnabled ? "reset-pbm-toolbar-button" : null,\n'
     '    ].filter(name => name);\n'
     '    // Ovizatri one-row layout: only the address bar stays in the nav-bar,\n'
     '    // which opens over the tab row while you edit the address.\n'
     '    if (Services.prefs.getBoolPref("ovizatri.ui.compact", true)) {\n'
     '      navbarPlacements = ["urlbar-container"];\n'
     '    }\n')
edit(CUI,
     '        defaultPlacements: [\n'
     '          "firefox-view-button",\n'
     '          "tabbrowser-tabs",\n'
     '          "new-tab-button",\n'
     '          "alltabs-button",\n'
     '        ],\n',
     '        defaultPlacements: Services.prefs.getBoolPref(\n'
     '          "ovizatri.ui.compact",\n'
     '          true\n'
     '        )\n'
     '          ? [\n'
     '              "back-button",\n'
     '              "forward-button",\n'
     '              "tabbrowser-tabs",\n'
     '              "new-tab-button",\n'
     '              "downloads-button",\n'
     f'              "{WIDGET}",\n'
     '              "library-button",\n'
     '            ]\n'
     '          : [\n'
     '              "firefox-view-button",\n'
     '              "tabbrowser-tabs",\n'
     '              "new-tab-button",\n'
     '              "alltabs-button",\n'
     '            ],\n')
# 2. Move existing profiles to the new layout once.
edit(CUI,
     '  loadSavedState() {\n',
     '  loadSavedState() {\n'
     '    // Ovizatri: put profiles made before the one-row layout on it once.\n'
     '    let ovzResetBars =\n'
     '      Services.prefs.getIntPref("ovizatri.ui.layoutVersion", 0) < 2 &&\n'
     '      Services.prefs.getBoolPref("ovizatri.ui.compact", true);\n'
     '    Services.prefs.setIntPref("ovizatri.ui.layoutVersion", 2);\n')
edit(CUI,
     '    if (!("currentVersion" in gSavedState)) {\n'
     '      gSavedState.currentVersion = 0;\n'
     '    }\n',
     '    if (!("currentVersion" in gSavedState)) {\n'
     '      gSavedState.currentVersion = 0;\n'
     '    }\n'
     '\n'
     '    if (ovzResetBars) {\n'
     '      delete gSavedState.placements[CustomizableUI.AREA_NAVBAR];\n'
     '      delete gSavedState.placements[CustomizableUI.AREA_TABSTRIP];\n'
     '    }\n')

# 3. The ⋯ menu button moves from the nav-bar to the end of the tab row.
TOOLBOX = "browser/base/content/navigator-toolbox.inc.xhtml"
panelui = ('    <toolbaritem id="PanelUI-button"\n'
           '                 removable="false">\n'
           '      <toolbarbutton id="PanelUI-menu-button"\n'
           '                     class="toolbarbutton-1"\n'
           '                     delegatesanchor="true"\n'
           '                     badged="true"\n'
           '                     consumeanchor="PanelUI-button"\n'
           '                     data-l10n-id="appmenu-menu-button-closed2"/>\n'
           '    </toolbaritem>\n')
edit(TOOLBOX, panelui, "")
edit(TOOLBOX,
     '    <hbox class="titlebar-spacer" type="post-tabs"/>\n',
     panelui + '\n    <hbox class="titlebar-spacer" type="post-tabs"/>\n',
     after='<toolbar id="TabsToolbar"')

# Back and forward are removable="false", so CustomizableUI keeps them in
# whatever toolbar holds them in the markup: move the markup to the tab row.
backfwd = ('      <toolbarbutton id="back-button" class="toolbarbutton-1 chromeclass-toolbar-additional"\n'
           '                     data-l10n-id="toolbar-button-back-2"\n'
           '                     removable="false" overflows="false"\n'
           '                     keepbroadcastattributeswhencustomizing="true"\n'
           '                     command="Browser:BackOrBackDuplicate"\n'
           '                     tooltip="back-button-tooltip"\n'
           '                     context="backForwardMenu"/>\n'
           '      <toolbarbutton id="forward-button" class="toolbarbutton-1 chromeclass-toolbar-additional"\n'
           '                     data-l10n-id="toolbar-button-forward-2"\n'
           '                     removable="false" overflows="false"\n'
           '                     keepbroadcastattributeswhencustomizing="true"\n'
           '                     command="Browser:ForwardOrForwardDuplicate"\n'
           '                     tooltip="forward-button-tooltip"\n'
           '                     context="backForwardMenu"/>\n')
edit(TOOLBOX, backfwd, "")
tabs_target = '      <hbox id="TabsToolbar-customization-target" flex="1">\n'
edit(TOOLBOX, tabs_target, tabs_target + backfwd)

# The AI-window code puts the ⋯ menu back before the nav-bar's post-tabs
# spacer on every start; point it at the tab row in the one-row layout.
AIWIN = "browser/components/aiwindow/ui/modules/AIWindow.sys.mjs"
edit(AIWIN,
     '    const postTabsSpacer = win.document\n'
     '      .getElementById("nav-bar")\n',
     '    const postTabsSpacer = win.document\n'
     '      .getElementById(\n'
     '        Services.prefs.getBoolPref("ovizatri.ui.compact", false)\n'
     '          ? "TabsToolbar"\n'
     '          : "nav-bar"\n'
     '      )\n')

# 4. Active tab: reload and ⋮ buttons; clicking its name opens the address bar.
TAB = "browser/components/tabbrowser/content/tab.js"
close_line = ('          <image class="tab-close-button close-icon" role="button" '
              'data-l10n-id="tabbrowser-close-tabs-button" '
              'data-l10n-args=\'{"tabCount": 1}\' keyNav="false"/>\n')
edit(TAB, close_line,
     close_line +
     '          <image class="tab-reload-button" role="button" keyNav="false"/>\n'
     '          <image class="tab-menu-button" role="button" keyNav="false"/>\n')
edit(TAB,
     '    on_mousedown(event) {\n',
     '    on_mousedown(event) {\n'
     '      // Ovizatri: remember whether this tab was already the active one.\n'
     '      this._ovzWasSelected = this.selected;\n')
edit(TAB,
     '      if (event.getModifierState("Accel") || event.shiftKey) {\n'
     '        return;\n'
     '      }\n',
     '      if (event.getModifierState("Accel") || event.shiftKey) {\n'
     '        return;\n'
     '      }\n'
     '\n'
     '      // Ovizatri: reload / ⋮ buttons and click-to-edit on the active tab.\n'
     '      if (event.target.classList.contains("tab-reload-button")) {\n'
     '        if (this.hasAttribute("busy")) {\n'
     '          this.linkedBrowser.stop();\n'
     '        } else {\n'
     '          gBrowser.reloadTab(this);\n'
     '        }\n'
     '        return;\n'
     '      }\n'
     '      if (event.target.classList.contains("tab-menu-button")) {\n'
     '        document\n'
     '          .getElementById("tabContextMenu")\n'
     '          .openPopup(event.target, "after_end", 0, 0, true, false, event);\n'
     '        return;\n'
     '      }\n'
     '      if (\n'
     '        this._ovzWasSelected &&\n'
     '        this.selected &&\n'
     '        !this.pinned &&\n'
     '        Services.prefs.getBoolPref("ovizatri.ui.compact", true) &&\n'
     '        event.target.closest?.(".tab-label-container, .tab-icon-stack")\n'
     '      ) {\n'
     '        gURLBar.select();\n'
     '        return;\n'
     '      }\n',
     after='    on_click(event) {\n')

# 5. Tabs show the site's domain; the tooltip keeps the full page title.
TABBROWSER = "browser/components/tabbrowser/content/tabbrowser.js"
edit(TABBROWSER,
     '      return this._setTabLabel(aTab, title, { isContentTitle, isURL });\n'
     '    }\n',
     '      // Ovizatri: show the site\'s domain instead of the page title.\n'
     '      let ovzFullTitle = null;\n'
     '      if (\n'
     '        Services.prefs.getBoolPref("ovizatri.tabs.showDomain", true) &&\n'
     '        !aTab.hasAttribute("customizemode")\n'
     '      ) {\n'
     '        try {\n'
     '          let uri = browser.currentURI;\n'
     '          if ((uri.schemeIs("https") || uri.schemeIs("http")) && uri.host) {\n'
     '            ovzFullTitle = title;\n'
     '            title = uri.host.replace(/^www\\./, "");\n'
     '          }\n'
     '        } catch (e) {}\n'
     '      }\n'
     '      let ovzChanged = this._setTabLabel(aTab, title, {\n'
     '        isContentTitle,\n'
     '        isURL,\n'
     '      });\n'
     '      if (ovzFullTitle) {\n'
     '        aTab._fullLabel = ovzFullTitle;\n'
     '      }\n'
     '      return ovzChanged;\n'
     '    }\n',
     after='    setTabTitle(aTab) {\n')

# 6. Ovizatri's own mouse pointer (arrow, link hand, text) everywhere: in the
# browser's own buttons and in web pages that use the normal pointers. Pages
# that pick their own pointer image keep it, and other shapes (resize, wait,
# ...) stay the system's. ovizatri.cursor.theme picks the set from ui/cursors
# ("" = the system pointer). The PNGs are built into the program as data.
CURSORS = os.path.join(root, "ui", "cursors")
KINDS = ("arrow", "hand", "text")
sets = sorted(d for d in os.listdir(CURSORS)
              if os.path.isdir(os.path.join(CURSORS, d)))
if "lal-sobuj" not in sets:
    sys.exit("ovizatri-ui: ui/cursors/lal-sobuj is missing")
hdr = ["// Generated by scripts/ovizatri-ui.py from ui/cursors. Do not edit.",
       "struct OvzCursorImage { const unsigned char* data; unsigned int length; };",
       "struct OvzCursorSet {",
       "  const char* name;",
       "  OvzCursorImage small[3];  // 48 px: arrow, hand, text",
       "  OvzCursorImage large[3];  // 128 px",
       "  double hotX[3], hotY[3];  // click point on the 32 px grid",
       "};"]
entries = []
for n, s in enumerate(sets):
    hot = []
    for k in KINDS:
        with open(os.path.join(CURSORS, s, f"{k}.svg"), encoding="utf-8") as f:
            svg = f.read()
        m = re.search(r'data-hotspot="([\d.]+),([\d.]+)"', svg)
        if not m:
            sys.exit(f"ovizatri-ui: no data-hotspot in ui/cursors/{s}/{k}.svg")
        hot.append((m.group(1), m.group(2)))
        for px in (48, 128):
            with open(os.path.join(CURSORS, s, f"{k}-{px}.png"), "rb") as f:
                data = f.read()
            body = ",".join(str(b) for b in data)
            hdr.append(f"static const unsigned char kOvzCursor{n}_{k}_{px}[] = {{{body}}};")
    small = ", ".join(f"{{kOvzCursor{n}_{k}_48, sizeof(kOvzCursor{n}_{k}_48)}}" for k in KINDS)
    large = ", ".join(f"{{kOvzCursor{n}_{k}_128, sizeof(kOvzCursor{n}_{k}_128)}}" for k in KINDS)
    entries.append(f'  {{"{s}", {{{small}}}, {{{large}}}, '
                   f'{{{", ".join(x for x, _ in hot)}}}, {{{", ".join(y for _, y in hot)}}}}},')
hdr += ["static const OvzCursorSet kOvzCursorSets[] = {"] + entries + ["};", ""]
with open(os.path.join(src, "widget/gtk/ovizatri-cursors.h"), "w", encoding="utf-8") as f:
    f.write("\n".join(hdr))
print(f"  added widget/gtk/ovizatri-cursors.h ({', '.join(sets)})")

NSWINDOW = "widget/gtk/nsWindow.cpp"
edit(NSWINDOW,
     'static GdkCursor* get_gtk_cursor(nsCursor aCursor);\n',
     'static GdkCursor* get_gtk_cursor(nsCursor aCursor);\n'
     'static GdkCursor* ovz_cursor(nsCursor aCursor, gint aScale);\n')
edit(NSWINDOW,
     '  for (auto& cursor : gCursorCache) {\n'
     '    if (cursor) {\n'
     '      g_object_unref(cursor);\n'
     '      cursor = nullptr;\n'
     '    }\n'
     '  }\n',
     '  for (auto& cursor : gCursorCache) {\n'
     '    if (cursor) {\n'
     '      g_object_unref(cursor);\n'
     '      cursor = nullptr;\n'
     '    }\n'
     '  }\n'
     '  ovz_cursor(eCursor_none, 0);  // Ovizatri: free the pointer cache\n')
# Like a page's own pointer image, ours is set after clearing the pointer
# (works around https://gitlab.gnome.org/GNOME/gtk/-/issues/6242).
edit(NSWINDOW,
     '  GdkCursor* nonImageCursor =\n'
     '      get_gtk_cursor(imageCursor ? eCursor_none : aCursor.mDefaultCursor);\n',
     '  // Ovizatri: our own arrow / link hand / text pointer, when no page\n'
     '  // pointer image is in use.\n'
     '  GdkCursor* ovzCursor =\n'
     '      imageCursor ? nullptr\n'
     '                  : ovz_cursor(aCursor.mDefaultCursor, GdkCeiledScaleFactor());\n'
     '  GdkCursor* nonImageCursor =\n'
     '      get_gtk_cursor((imageCursor || ovzCursor) ? eCursor_none\n'
     '                                                : aCursor.mDefaultCursor);\n',
     after='void nsWindow::SetCursor(const Cursor& aCursor) {\n')
edit(NSWINDOW,
     '  if (imageCursor) {\n'
     '    gdk_window_set_cursor(mGdkWindow, imageCursor);\n'
     '  }\n',
     '  if (imageCursor) {\n'
     '    gdk_window_set_cursor(mGdkWindow, imageCursor);\n'
     '  } else if (ovzCursor) {\n'
     '    gdk_window_set_cursor(mGdkWindow, ovzCursor);\n'
     '  }\n',
     after='void nsWindow::SetCursor(const Cursor& aCursor) {\n')
edit(NSWINDOW,
     'static GdkCursor* get_gtk_cursor(nsCursor aCursor) {\n',
     '''// Ovizatri: our own pointer set (ui/cursors), drawn at the desktop's pointer
// size. Returns a cached cursor (don't unref), or nullptr to use the system
// pointer. ovz_cursor(eCursor_none, 0) empties the cache.
#include "ovizatri-cursors.h"

static GdkCursor* gOvzCursorCache[3];
static int gOvzCursorSet = -1;
static gint gOvzCursorScale = 0;
static gint gOvzCursorSize = 0;

static GdkCursor* ovz_cursor(nsCursor aCursor, gint aScale) {
  int kind;
  switch (aCursor) {
    case eCursor_standard:
      kind = 0;
      break;
    case eCursor_hyperlink:
      kind = 1;
      break;
    case eCursor_select:
      kind = 2;
      break;
    default:
      kind = -1;
  }

  if (aScale <= 0) {  // shutting down: empty the cache
    for (auto& cursor : gOvzCursorCache) {
      if (cursor) {
        g_object_unref(cursor);
        cursor = nullptr;
      }
    }
    gOvzCursorSet = -1;
    return nullptr;
  }
  if (kind < 0) {
    return nullptr;
  }

  int set = -1;
  nsAutoCString name;
  mozilla::Preferences::GetCString("ovizatri.cursor.theme", name);
  for (size_t i = 0; i < sizeof(kOvzCursorSets) / sizeof(kOvzCursorSets[0]);
       i++) {
    if (name.Equals(kOvzCursorSets[i].name)) {
      set = int(i);
      break;
    }
  }
  gint size = 0;
  if (GtkSettings* settings = gtk_settings_get_default()) {
    g_object_get(settings, "gtk-cursor-theme-size", &size, nullptr);
  }
  if (size <= 0 || size > 256) {
    size = 24;
  }

  // Start over when the set, the screen scale or the pointer size changes.
  if (set != gOvzCursorSet || aScale != gOvzCursorScale ||
      size != gOvzCursorSize) {
    for (auto& cursor : gOvzCursorCache) {
      if (cursor) {
        g_object_unref(cursor);
        cursor = nullptr;
      }
    }
    gOvzCursorSet = set;
    gOvzCursorScale = aScale;
    gOvzCursorSize = size;
  }
  if (set < 0) {
    return nullptr;
  }
  if (gOvzCursorCache[kind]) {
    return gOvzCursorCache[kind];
  }

  const OvzCursorSet& s = kOvzCursorSets[set];
  const gint px = size * aScale;
  const OvzCursorImage& img = px <= 48 ? s.small[kind] : s.large[kind];

  GdkPixbufLoader* loader = gdk_pixbuf_loader_new_with_type("png", nullptr);
  if (!loader) {
    return nullptr;
  }
  bool ok = gdk_pixbuf_loader_write(loader, img.data, img.length, nullptr);
  ok = gdk_pixbuf_loader_close(loader, nullptr) && ok;
  GdkPixbuf* pixbuf = ok ? gdk_pixbuf_loader_get_pixbuf(loader) : nullptr;
  GdkPixbuf* scaled =
      pixbuf ? gdk_pixbuf_scale_simple(pixbuf, px, px, GDK_INTERP_HYPER)
             : nullptr;
  g_object_unref(loader);
  if (!scaled) {
    return nullptr;
  }

  cairo_surface_t* surface =
      gdk_cairo_surface_create_from_pixbuf(scaled, aScale, nullptr);
  g_object_unref(scaled);
  if (!surface) {
    return nullptr;
  }
  GdkCursor* cursor = gdk_cursor_new_from_surface(
      gdk_display_get_default(), surface, s.hotX[kind] * size / 32.0,
      s.hotY[kind] * size / 32.0);
  cairo_surface_destroy(surface);

  gOvzCursorCache[kind] = cursor;
  return cursor;
}

static GdkCursor* get_gtk_cursor(nsCursor aCursor) {
''')

# 7. Stylesheet: install and import it.
shutil.copy(os.path.join(root, "ui", "ovizatri.css"),
            os.path.join(src, "browser/themes/shared/ovizatri.css"))
print("  added browser/themes/shared/ovizatri.css")
edit("browser/themes/shared/jar.inc.mn",
     '  skin/classic/browser/browser-shared.css                      (../shared/browser-shared.css)\n',
     '  skin/classic/browser/browser-shared.css                      (../shared/browser-shared.css)\n'
     '  skin/classic/browser/ovizatri.css                            (../shared/ovizatri.css)\n')
shared = os.path.join(src, "browser/themes/shared/browser-shared.css")
with open(shared, encoding="utf-8") as f:
    lines = f.readlines()
last = max(i for i, l in enumerate(lines) if l.startswith("@import url("))
lines.insert(last + 1, '@import url("chrome://browser/skin/ovizatri.css");\n')
with open(shared, "w", encoding="utf-8") as f:
    f.writelines(lines)
print("  edited browser/themes/shared/browser-shared.css")
