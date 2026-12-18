/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

/* global browser */

"use strict";

// Static page: no network calls. Search goes through the user's default
// engine, top sites come from local history, quotes ship with the browser
// (background.js may add newer ones from the Ovizatri website once a day).

const MAX_SITES = 8;

async function setupSearch() {
  const form = document.getElementById("search");
  const input = document.getElementById("q");
  const engines = await browser.search.get();
  const current = engines.find(e => e.isDefault);
  if (current) {
    input.placeholder = ovzMessage("searchWith", current.name);
    if (current.favIconUrl) {
      const icon = document.getElementById("engine-icon");
      icon.src = current.favIconUrl;
      icon.hidden = false;
    }
  }
  form.addEventListener("submit", event => {
    event.preventDefault();
    const query = input.value.trim();
    if (query) {
      browser.search.search({ query, disposition: "CURRENT_TAB" });
    }
  });
}

async function setupTopSites() {
  const list = document.getElementById("sites");
  const sites = await browser.topSites.get({
    includeFavicon: true,
    limit: MAX_SITES,
    onePerDomain: true,
  });
  for (const site of sites.slice(0, MAX_SITES)) {
    const li = document.createElement("li");
    const a = document.createElement("a");
    a.href = site.url;
    const host = new URL(site.url).hostname.replace(/^www\./, "");
    const icon = document.createElement("span");
    icon.className = "tile-icon";
    if (site.favicon) {
      const img = document.createElement("img");
      img.src = site.favicon;
      img.alt = "";
      icon.append(img);
    } else {
      icon.textContent = host.charAt(0).toUpperCase();
    }
    const title = document.createElement("span");
    title.className = "tile-title";
    title.textContent = host;
    a.append(icon, title);
    li.append(a);
    list.append(li);
  }
}

// Days since 1 Jan 2026 in the user's own time zone: a new quote each day,
// the same one all day, and no repeats until the whole list has been shown.
function dayNumber(now = new Date()) {
  return Math.floor(
    (Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - Date.UTC(2026, 0, 1)) / 86400000
  );
}

async function loadQuotes() {
  // Newer list downloaded from the Ovizatri website (see background.js), if any.
  try {
    const { quotes } = await browser.storage.local.get("quotes");
    if (Array.isArray(quotes) && quotes.length) {
      return quotes;
    }
  } catch (e) {}
  // Built-in list.
  const response = await fetch("../quotes/quotes.json");
  return (await response.json()).quotes;
}

async function loadPictures() {
  let builtIn = [];
  try {
    builtIn = (await (await fetch("../pictures/pictures.json")).json()).map(p => ({
      ...p,
      src: "../pictures/" + p.file,
    }));
  } catch (e) {}
  // Pictures from the Ovizatri website, already downloaded by background.js.
  try {
    const { pictures, pictureCache } = await browser.storage.local.get(["pictures", "pictureCache"]);
    if (Array.isArray(pictures) && pictures.length) {
      return { list: pictures, cache: pictureCache || {}, builtIn };
    }
  } catch (e) {}
  return { list: builtIn, cache: {}, builtIn };
}

async function setupPicture(day) {
  const { list, cache, builtIn } = await loadPictures();
  if (!list.length) {
    return;
  }
  let pic = list[day % list.length];
  let src = pic.src || cache[pic.url];
  if (!src && builtIn.length) {
    // Not downloaded yet (offline?): show a built-in picture instead.
    pic = builtIn[day % builtIn.length];
    src = pic.src;
  }
  if (!src) {
    return;
  }
  const box = document.querySelector(".quote-picture");
  const img = box.querySelector("img");
  img.src = src;
  img.alt = pic.caption || "";
  img.title = pic.caption || "";
  box.querySelector(".picture-credit").textContent = pic.credit || "";
  box.hidden = false;
}

async function setupQuote() {
  const quotes = await loadQuotes();
  if (!quotes || !quotes.length) {
    return;
  }
  const day = dayNumber();
  const n = quotes.length;
  const quote = quotes[((day % n) + n) % n];
  const box = document.getElementById("quote");
  box.querySelector(".quote-bn").textContent = quote.bn;
  box.querySelector(".quote-en").textContent = quote.en;
  box.querySelector(".quote-source").textContent = quote.source;
  await setupPicture(Math.max(day, 0)).catch(e => console.error(e));
  box.hidden = false;
}

setupSearch();
setupTopSites();
setupQuote();
