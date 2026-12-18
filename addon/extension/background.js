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

// --- Daily 1971 quotes: fetch new ones from the Ovizatri website ----------------
// The list that ships with the browser (quotes/quotes.json) always works on its
// own. Once a day we also download the current list from the Ovizatri website,
// so new quotes appear without a browser update. The request sends no cookies
// and no data about the user; it is a plain download of one public file. If it
// fails or looks wrong, the saved or built-in list is used instead.
const QUOTES_URL = "https://ovizatri.prithusanyal.com/quotes/quotes.json";
const QUOTES_MAX_BYTES = 4 * 1024 * 1024;
const QUOTES_CHECK_MINUTES = 24 * 60;

function validQuotes(data) {
  if (!data || !Array.isArray(data.quotes) || !data.quotes.length) {
    return null;
  }
  const ok = data.quotes.filter(
    q =>
      q &&
      typeof q.bn === "string" && q.bn.length > 0 && q.bn.length <= 2000 &&
      typeof q.en === "string" && q.en.length > 0 && q.en.length <= 2000 &&
      typeof q.source === "string" && q.source.length <= 500
  );
  return ok.length ? ok.map(q => ({ bn: q.bn, en: q.en, source: q.source })) : null;
}

async function updateQuotes() {
  try {
    // At most about once a day, also when the browser is restarted often.
    const { quotesFetched = 0 } = await browser.storage.local.get("quotesFetched");
    if (Date.now() - quotesFetched < 20 * 60 * 60 * 1000) {
      return;
    }
    const response = await fetch(QUOTES_URL, {
      credentials: "omit",
      cache: "no-cache",
      referrerPolicy: "no-referrer",
    });
    if (!response.ok) {
      return;
    }
    const text = await response.text();
    if (text.length > QUOTES_MAX_BYTES) {
      return;
    }
    const data = JSON.parse(text);
    const quotes = validQuotes(data);
    if (quotes) {
      await browser.storage.local.set({ quotes, quotesFetched: Date.now() });
    }
    await updatePictures(data);
  } catch (e) {
    // Offline or site down: keep what we have.
  }
}

// Pictures: the same file may list pictures ({url, caption, credit}, url
// relative to the file). We keep the list and download only today's and
// tomorrow's picture, stored on the device so the new tab page never loads
// anything from the internet itself.
const PICTURE_MAX_BYTES = 1024 * 1024;
const PICTURE_TYPES = ["image/svg+xml", "image/jpeg", "image/png", "image/webp"];

function validPictures(data) {
  if (!data || !Array.isArray(data.pictures)) {
    return null;
  }
  const out = [];
  for (const p of data.pictures) {
    if (!p || typeof p.url !== "string") {
      continue;
    }
    let url;
    try {
      url = new URL(p.url, QUOTES_URL);
    } catch (e) {
      continue;
    }
    if (url.origin !== new URL(QUOTES_URL).origin) {
      continue; // only pictures from the Ovizatri website
    }
    out.push({
      url: url.href,
      caption: typeof p.caption === "string" ? p.caption.slice(0, 300) : "",
      credit: typeof p.credit === "string" ? p.credit.slice(0, 200) : "",
    });
  }
  return out.length ? out : null;
}

async function fetchPicture(url) {
  const response = await fetch(url, { credentials: "omit", referrerPolicy: "no-referrer" });
  const type = (response.headers.get("content-type") || "").split(";")[0].trim();
  if (!response.ok || !PICTURE_TYPES.includes(type)) {
    return null;
  }
  const blob = await response.blob();
  if (blob.size > PICTURE_MAX_BYTES) {
    return null;
  }
  if (type === "image/svg+xml") {
    // Shown with <img>, so scripts in an SVG never run; still refuse obvious ones.
    const text = await blob.text();
    if (/<script|\son\w+\s*=|javascript:/i.test(text)) {
      return null;
    }
  }
  return new Promise(resolve => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = () => resolve(null);
    reader.readAsDataURL(blob);
  });
}

async function updatePictures(data) {
  const pictures = validPictures(data);
  if (!pictures) {
    return;
  }
  const now = new Date();
  const day = Math.max(
    0,
    Math.floor((Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - Date.UTC(2026, 0, 1)) / 86400000)
  );
  const wanted = [pictures[day % pictures.length].url, pictures[(day + 1) % pictures.length].url];
  const { pictureCache = {} } = await browser.storage.local.get("pictureCache");
  const cache = {};
  for (const url of wanted) {
    cache[url] = pictureCache[url] || (await fetchPicture(url).catch(() => null));
    if (!cache[url]) {
      delete cache[url];
    }
  }
  await browser.storage.local.set({ pictures, pictureCache: cache });
}

browser.alarms.create("update-quotes", { delayInMinutes: 1, periodInMinutes: QUOTES_CHECK_MINUTES });
browser.alarms.onAlarm.addListener(alarm => {
  if (alarm.name === "update-quotes") {
    updateQuotes();
  }
});

// --- Windows: tell the user when a newer Ovizatri is available ------------------
// Windows has no package manager updates yet, so once a day we read one public
// file from the Ovizatri website (no cookies, no data about the user). If it
// names a newer build, a notification offers the download page.
const WIN_LATEST_URL = "https://ovizatri.prithusanyal.com/windows/latest.json";
const WIN_DOWNLOAD_PAGE = "https://ovizatri.prithusanyal.com/windows/";

async function checkWindowsUpdate() {
  try {
    if ((await browser.runtime.getPlatformInfo()).os !== "win") {
      return;
    }
    const { buildID } = await browser.runtime.getBrowserInfo();
    const response = await fetch(WIN_LATEST_URL, {
      credentials: "omit",
      cache: "no-cache",
      referrerPolicy: "no-referrer",
    });
    if (!response.ok) {
      return;
    }
    const latest = await response.json();
    if (
      typeof latest.buildID !== "string" ||
      !/^[0-9]{14}$/.test(latest.buildID) ||
      latest.buildID <= buildID
    ) {
      return;
    }
    const label = [latest.version, latest.label]
      .filter(v => typeof v === "string" && /^[0-9A-Za-z.~-]{1,20}$/.test(v))
      .join(" ");
    await browser.notifications.create("ovizatri-update", {
      type: "basic",
      iconUrl: "icons/ovizatri-64.png",
      title: ovzMessage("updateTitle"),
      message: ovzMessage("updateBody", label),
    });
  } catch (e) {
    // Offline or site down: try again tomorrow.
  }
}

browser.notifications.onClicked.addListener(id => {
  if (id === "ovizatri-update") {
    browser.tabs.create({ url: WIN_DOWNLOAD_PAGE, active: true });
  }
});
browser.alarms.create("windows-update", { delayInMinutes: 3, periodInMinutes: 24 * 60 });
browser.alarms.onAlarm.addListener(alarm => {
  if (alarm.name === "windows-update") {
    checkWindowsUpdate();
  }
});
