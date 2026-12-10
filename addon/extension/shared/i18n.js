/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

/* global browser */

"use strict";

// Fill every element that has data-i18n="messageName" (text) or
// data-i18n-placeholder / data-i18n-title / data-i18n-aria-label.
function localize(root = document) {
  const t = browser.i18n.getMessage;
  for (const el of root.querySelectorAll("[data-i18n]")) {
    el.textContent = t(el.dataset.i18n);
  }
  for (const attr of ["placeholder", "title", "aria-label"]) {
    const key = "i18n" + attr.replace(/(^|-)(\w)/g, (_, __, c) => c.toUpperCase());
    for (const el of root.querySelectorAll(`[data-i18n-${attr}]`)) {
      el.setAttribute(attr, t(el.dataset[key]));
    }
  }
  document.documentElement.lang = browser.i18n.getUILanguage();
}
localize();
