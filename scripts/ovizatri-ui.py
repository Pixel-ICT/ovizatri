#!/usr/bin/env python3
# Ovizatri browser-window changes, applied to the prepared Firefox source.
# Uses exact text edits with checks, so an ESR update that moves the code
# fails loudly here instead of building something half-changed.
#
#  * One-row layout: back/forward, tabs, downloads, tab overview, library and
#    the ⋯ menu in the tab row; the address bar opens over it on demand.
#  * Active tab shows the domain, a reload button and a ⋮ menu.
#  * Help menu: Mozilla-only entries hidden (ui/ovizatri.css).
#
# usage: scripts/ovizatri-ui.py <repo root> <firefox source dir>
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
import os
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

# 6. Stylesheet: install and import it.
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
