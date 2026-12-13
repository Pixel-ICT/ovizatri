/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

/* global ExtensionAPI, ExtensionUtils, Services, ChromeUtils, Ci */

"use strict";

const lazy = {};
ChromeUtils.defineESModuleGetters(lazy, {
  AboutNewTab: "resource:///modules/AboutNewTab.sys.mjs",
  AddonManager: "resource://gre/modules/AddonManager.sys.mjs",
  SearchService: "moz-src:///toolkit/components/search/SearchService.sys.mjs",
});

const FP_PREFS = {
  // Strong: Firefox's resistFingerprinting (LibreWolf's default).
  strong: {
    "privacy.resistFingerprinting": true,
    "privacy.resistFingerprinting.pbmode": true,
    "privacy.fingerprintingProtection": false,
  },
  // Lighter: Firefox's fingerprinting protection, which breaks fewer sites.
  lighter: {
    "privacy.resistFingerprinting": false,
    "privacy.resistFingerprinting.pbmode": false,
    "privacy.fingerprintingProtection": true,
    "privacy.fingerprintingProtection.pbmode": true,
  },
};

this.ovizatri = class extends ExtensionAPI {
  getAPI(context) {
    const { extension } = context;
    return {
      ovizatri: {
        async setNewTabPage(path) {
          const url = extension.baseURI.resolve(path);
          lazy.AboutNewTab.newTabURL = url;
          // Home page too, unless the user picked their own.
          const defaults = Services.prefs.getDefaultBranch("");
          defaults.setStringPref("browser.startup.homepage", url);
        },

        async listSearchEngines() {
          await lazy.SearchService.init();
          const engines = await lazy.SearchService.getVisibleEngines();
          const out = [];
          for (const engine of engines) {
            if (engine.id.startsWith("wikipedia")) {
              continue;
            }
            out.push({
              id: engine.id,
              name: engine.name,
              icon: (await engine.getIconURL(32)) || "",
            });
          }
          return out;
        },

        async setDefaultSearchEngine(engineId) {
          await lazy.SearchService.init();
          const engine = lazy.SearchService.getEngineById(engineId);
          if (!engine) {
            throw new ExtensionUtils.ExtensionError(`Unknown engine ${engineId}`);
          }
          const reason = lazy.SearchService.CHANGE_REASON.USER ?? lazy.SearchService.CHANGE_REASON.UNKNOWN;
          await lazy.SearchService.setDefault(engine, reason);
          await lazy.SearchService.setDefaultPrivate(engine, reason);
        },

        async setFingerprintingLevel(level) {
          for (const [name, value] of Object.entries(FP_PREFS[level])) {
            Services.prefs.setBoolPref(name, value);
          }
          Services.prefs.setStringPref("ovizatri.fingerprinting.level", level);
        },

        async getSettings() {
          return {
            firstRunCompleted: Services.prefs.getBoolPref("ovizatri.firstrun.completed", false),
            unloadIdleMinutes: Services.prefs.getIntPref("ovizatri.tabs.unloadIdleMinutes", 30),
            fingerprintingLevel: Services.prefs.getStringPref("ovizatri.fingerprinting.level", "strong"),
          };
        },

        // Ovizatri 1.0a1 shipped the full uBlock Origin, which holds back
        // every page at startup until its lists are compiled (12-17 s on a
        // new profile). It was replaced by uBlock Origin Lite, whose rules
        // are prebuilt and applied by the browser. Remove the old one once;
        // anyone who wants it back can install it again from addons.
        async migrateAdBlocker() {
          const PREF = "ovizatri.adblock.migratedToLite";
          if (Services.prefs.getBoolPref(PREF, false)) {
            return false;
          }
          let removed = false;
          const old = await lazy.AddonManager.getAddonByID("uBlock0@raymondhill.net");
          if (old) {
            try {
              await old.uninstall();
              removed = true;
            } catch (e) {
              console.error("Ovizatri: could not remove old uBlock Origin", e);
              return false; // try again next start
            }
          }
          Services.prefs.setBoolPref(PREF, true);
          return removed;
        },

        async setFirstRunCompleted() {
          Services.prefs.setBoolPref("ovizatri.firstrun.completed", true);
        },
      },
    };
  }
};
