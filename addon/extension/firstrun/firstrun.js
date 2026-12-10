/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

/* global browser */

"use strict";

async function renderEngines() {
  const box = document.getElementById("engines");
  // Already in Ovizatri's order: DuckDuckGo, Brave Search, Startpage,
  // Mojeek, Google, Bing (settings/search-engines.json).
  const engines = await browser.ovizatri.listSearchEngines();
  engines.forEach((engine, i) => {
    const label = document.createElement("label");
    label.className = "choice";
    const input = document.createElement("input");
    input.type = "radio";
    input.name = "engine";
    input.value = engine.id;
    input.checked = i === 0;
    const body = document.createElement("span");
    body.className = "choice-body engine-name";
    if (engine.icon) {
      const img = document.createElement("img");
      img.src = engine.icon;
      img.alt = "";
      img.width = img.height = 20;
      body.append(img);
    }
    const name = document.createElement("strong");
    name.textContent = engine.name;
    body.append(name);
    label.append(input, body);
    box.append(label);
  });
}

document.getElementById("setup").addEventListener("submit", async event => {
  event.preventDefault();
  const form = new FormData(event.target);
  const engine = form.get("engine");
  if (engine) {
    await browser.ovizatri.setDefaultSearchEngine(engine);
  }
  await browser.ovizatri.setFingerprintingLevel(form.get("fp"));
  await browser.ovizatri.setFirstRunCompleted();
  const tab = await browser.tabs.getCurrent();
  await browser.tabs.create({ active: true });
  await browser.tabs.remove(tab.id);
});

renderEngines();
