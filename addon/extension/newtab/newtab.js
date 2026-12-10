/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

/* global browser */

"use strict";

// Static page: no network calls. Search goes through the user's default
// engine, top sites come from local history, quotes ship with the browser.

const MAX_SITES = 8;

async function setupSearch() {
  const form = document.getElementById("search");
  const input = document.getElementById("q");
  const engines = await browser.search.get();
  const current = engines.find(e => e.isDefault);
  if (current) {
    input.placeholder = browser.i18n.getMessage("searchWith", current.name);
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

async function setupQuote() {
  const response = await fetch("../quotes/quotes.json");
  const { quotes } = await response.json();
  if (!quotes.length) {
    return;
  }
  // Same quote all day, a new one each day.
  const now = new Date();
  const day = Math.floor(
    (Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - Date.UTC(now.getFullYear(), 0, 0)) / 86400000
  );
  const quote = quotes[(day + now.getFullYear()) % quotes.length];
  const box = document.getElementById("quote");
  box.querySelector(".quote-bn").textContent = quote.bn;
  box.querySelector(".quote-en").textContent = quote.en;
  box.querySelector(".quote-source").textContent = quote.source;
  box.hidden = false;
}

setupSearch();
setupTopSites();
setupQuote();
