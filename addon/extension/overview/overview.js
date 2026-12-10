/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

/* global browser */

"use strict";

// Grid of the open tabs in this window. Loaded tabs show a small screenshot;
// unloaded (discarded) tabs show their icon, so opening the overview never
// reloads a tab or wakes it up.

const grid = document.getElementById("grid");
const filter = document.getElementById("filter");
let selfId = null;

function card(tab, previousTabId) {
  const li = document.createElement("li");
  li.className = "card";
  li.tabIndex = 0;
  li.dataset.id = tab.id;
  li.dataset.search = `${tab.title} ${tab.url}`.toLowerCase();
  if (tab.id === previousTabId) {
    li.classList.add("current");
  }

  const thumb = document.createElement("div");
  thumb.className = "thumb";
  const fav = document.createElement("img");
  fav.className = "fav";
  fav.alt = "";
  fav.src = tab.favIconUrl || "../icons/ovizatri-32.png";
  thumb.append(fav);
  if (!tab.discarded) {
    browser.tabs
      .captureTab(tab.id, { format: "jpeg", quality: 60, scale: 0.35 })
      .then(dataUrl => {
        const shot = document.createElement("img");
        shot.className = "shot";
        shot.alt = "";
        shot.src = dataUrl;
        thumb.replaceChildren(shot);
      })
      .catch(() => {}); // e.g. about: pages can't be captured
  }

  const meta = document.createElement("div");
  meta.className = "meta";
  const icon = document.createElement("img");
  icon.alt = "";
  icon.src = tab.favIconUrl || "../icons/ovizatri-32.png";
  const title = document.createElement("span");
  title.className = "title";
  title.textContent = tab.title || tab.url;
  meta.append(icon, title);

  const close = document.createElement("button");
  close.className = "close";
  close.textContent = "×";
  close.title = browser.i18n.getMessage("overviewClose");
  close.setAttribute("aria-label", close.title);
  close.addEventListener("click", async e => {
    e.stopPropagation();
    await browser.tabs.remove(tab.id);
    li.remove();
    updateCount();
  });

  li.append(thumb, meta, close);
  if (tab.discarded) {
    const badge = document.createElement("div");
    badge.className = "badge";
    badge.textContent = browser.i18n.getMessage("overviewUnloaded");
    li.append(badge);
  }

  const activate = async () => {
    await browser.tabs.update(tab.id, { active: true });
    if (selfId !== null) {
      browser.tabs.remove(selfId);
    }
  };
  li.addEventListener("click", activate);
  li.addEventListener("keydown", e => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      activate();
    } else if (e.key === "Delete") {
      close.click();
    }
  });
  return li;
}

function updateCount() {
  const visible = grid.querySelectorAll(".card:not([hidden])").length;
  document.getElementById("count").textContent = browser.i18n.getMessage("overviewCount", String(visible));
}

async function render() {
  const self = await browser.tabs.getCurrent();
  selfId = self ? self.id : null;
  const tabs = (await browser.tabs.query({ currentWindow: true })).filter(t => t.id !== selfId);
  // The tab you came from is the most recently used one besides this page.
  const previous = tabs.reduce((a, b) => ((b.lastAccessed || 0) > (a?.lastAccessed || 0) ? b : a), null);
  grid.replaceChildren(...tabs.map(t => card(t, previous?.id)));
  updateCount();
}

filter.addEventListener("input", () => {
  const q = filter.value.trim().toLowerCase();
  for (const li of grid.children) {
    li.hidden = q !== "" && !li.dataset.search.includes(q);
  }
  updateCount();
});

document.getElementById("new-tab").addEventListener("click", async () => {
  await browser.tabs.create({ active: true });
  if (selfId !== null) {
    browser.tabs.remove(selfId);
  }
});

document.addEventListener("keydown", e => {
  if (e.key === "Escape" && selfId !== null) {
    browser.tabs.remove(selfId);
  }
});

render();
