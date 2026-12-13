/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

/* global browser */

"use strict";

const NEWTAB = "newtab/newtab.html";
const FIRSTRUN = "firstrun/firstrun.html";
const OVERVIEW = "overview/overview.html";

// --- New tab and home page ---------------------------------------------------
browser.ovizatri.setNewTabPage(NEWTAB);

// --- Ad blocker: move 1.0a1 profiles from uBlock Origin to uBO Lite ----------
browser.ovizatri.migrateAdBlocker().catch(e => console.error(e));

// --- First run: search engine and fingerprinting picker ----------------------
(async () => {
  const settings = await browser.ovizatri.getSettings();
  if (!settings.firstRunCompleted) {
    await browser.tabs.create({ url: FIRSTRUN, active: true });
  }
})();

// --- Tab overview (grid of open tabs) -----------------------------------------
async function openOverview() {
  const url = browser.runtime.getURL(OVERVIEW);
  const [existing] = await browser.tabs.query({ currentWindow: true, url });
  if (existing) {
    await browser.tabs.update(existing.id, { active: true });
  } else {
    await browser.tabs.create({ url: OVERVIEW, active: true });
  }
}
browser.browserAction.onClicked.addListener(openOverview);
browser.browserAction.setTitle({ title: ovzMessage("overviewButton") });
browser.commands.onCommand.addListener(command => {
  if (command === "open-overview") {
    openOverview();
  }
});

// --- Unload idle tabs ----------------------------------------------------------
// Every minute, discard tabs not used for ovizatri.tabs.unloadIdleMinutes
// (default 30). Pinned tabs, tabs playing audio, tabs sharing camera,
// microphone or screen, and active tabs are kept.
// A discarded tab stays in the tab strip and reloads when selected.
browser.alarms.create("unload-idle-tabs", { periodInMinutes: 1 });
browser.alarms.onAlarm.addListener(async alarm => {
  if (alarm.name !== "unload-idle-tabs") {
    return;
  }
  const { unloadIdleMinutes } = await browser.ovizatri.getSettings();
  if (!unloadIdleMinutes || unloadIdleMinutes <= 0) {
    return;
  }
  const cutoff = Date.now() - unloadIdleMinutes * 60 * 1000;
  const tabs = await browser.tabs.query({
    active: false,
    pinned: false,
    audible: false,
    discarded: false,
  });
  const idle = tabs.filter(
    t =>
      t.lastAccessed &&
      t.lastAccessed < cutoff &&
      // Never unload a tab that is using the camera, microphone or screen.
      !(t.sharingState && (t.sharingState.camera || t.sharingState.microphone || t.sharingState.screen))
  );
  if (idle.length) {
    await browser.tabs.discard(idle.map(t => t.id));
  }
});
