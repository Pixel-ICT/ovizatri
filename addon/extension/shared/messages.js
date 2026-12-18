/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

/* global browser */

"use strict";

// UI strings. Built-in add-ons cannot use _locales (the add-on manager can't
// read a _locales folder inside the browser's omni.ja), so they live here.
// Use $1, $2 ... for substitutions.
const OVIZATRI_MESSAGES = {
  "en": {
    "extName": "Ovizatri",
    "extDescription": "Ovizatri's new tab page, first-run setup, tab overview and idle-tab unloading.",
    "overviewButton": "Tab overview",
    "newtabTitle": "New tab",
    "searchPlaceholder": "Search the web",
    "searchWith": "Search with $1",
    "topSitesLabel": "Top sites",
    "quoteLabel": "1971: words of the Liberation War",
    "firstrunTitle": "Welcome to Ovizatri",
    "firstrunIntro": "Two quick choices and you're ready. You can change both later in Settings.",
    "firstrunSearchHeading": "Choose your search engine",
    "firstrunFpHeading": "Choose your fingerprinting protection",
    "firstrunFpStrong": "Strong",
    "firstrunFpStrongDesc": "Makes you look like every other Ovizatri user. Best privacy, but some sites may show the wrong time zone, need extra logins or look different, and YouTube videos may stop playing.",
    "firstrunFpLighter": "Lighter",
    "firstrunFpLighterDesc": "Blocks the most common fingerprinting tricks and breaks fewer sites.",
    "firstrunBlocking": "uBlock Origin Lite is installed and blocks ads and trackers from the moment Ovizatri starts. You can choose a stricter filtering mode in its settings.",
    "firstrunDone": "Start exploring",
    "overviewTitle": "Tab overview",
    "overviewFilter": "Find a tab",
    "overviewClose": "Close tab",
    "overviewNewTab": "New tab",
    "overviewCount": "$1 tabs",
    "overviewUnloaded": "Unloaded to save memory",
    "updateTitle": "A new Ovizatri is ready",
    "updateBody": "Version $1 is available. Click here to download it; your bookmarks and settings stay."
  },
  "bn": {
    "extName": "অভিযাত্রী",
    "extDescription": "অভিযাত্রীর নতুন ট্যাব পাতা, প্রথমবারের সেটআপ, ট্যাবের সারসংক্ষেপ এবং অলস ট্যাব আনলোড।",
    "overviewButton": "ট্যাবের সারসংক্ষেপ",
    "newtabTitle": "নতুন ট্যাব",
    "searchPlaceholder": "ওয়েবে খুঁজুন",
    "searchWith": "$1 দিয়ে খুঁজুন",
    "topSitesLabel": "প্রিয় সাইট",
    "quoteLabel": "১৯৭১: মুক্তিযুদ্ধের বাণী",
    "firstrunTitle": "অভিযাত্রীতে স্বাগতম",
    "firstrunIntro": "দুটি ছোট সিদ্ধান্ত, তারপরই শুরু। পরে সেটিংস থেকে দুটোই বদলাতে পারবেন।",
    "firstrunSearchHeading": "আপনার সার্চ ইঞ্জিন বেছে নিন",
    "firstrunFpHeading": "ফিঙ্গারপ্রিন্টিং সুরক্ষা বেছে নিন",
    "firstrunFpStrong": "শক্তিশালী",
    "firstrunFpStrongDesc": "আপনাকে অন্য সব অভিযাত্রী ব্যবহারকারীর মতো দেখায়। সবচেয়ে ভালো গোপনীয়তা, তবে কিছু সাইটে ভুল সময় অঞ্চল দেখাতে পারে, বারবার লগইন চাইতে পারে বা অন্যরকম দেখাতে পারে, আর ইউটিউব ভিডিও মাঝপথে থেমে যেতে পারে।",
    "firstrunFpLighter": "হালকা",
    "firstrunFpLighterDesc": "সবচেয়ে প্রচলিত ফিঙ্গারপ্রিন্টিং কৌশল আটকায়, সাইট কম ভাঙে।",
    "firstrunBlocking": "uBlock Origin Lite ইনস্টল করা আছে এবং Ovizatri চালু হওয়ার মুহূর্ত থেকেই বিজ্ঞাপন ও ট্র্যাকার আটকায়। এর সেটিংসে আরও কড়া ফিল্টারিং মোড বেছে নেওয়া যায়।",
    "firstrunDone": "যাত্রা শুরু করুন",
    "overviewTitle": "ট্যাবের সারসংক্ষেপ",
    "overviewFilter": "ট্যাব খুঁজুন",
    "overviewClose": "ট্যাব বন্ধ করুন",
    "overviewNewTab": "নতুন ট্যাব",
    "overviewCount": "$1টি ট্যাব",
    "overviewUnloaded": "মেমরি বাঁচাতে আনলোড করা",
    "updateTitle": "নতুন Ovizatri এসেছে",
    "updateBody": "সংস্করণ $1 পাওয়া যাচ্ছে। ডাউনলোড করতে এখানে ক্লিক করুন; আপনার বুকমার্ক ও সেটিংস থেকে যাবে।"
  }
};

function ovzLang() {
  const ui = (browser.i18n.getUILanguage() || "en").toLowerCase();
  return ui.startsWith("bn") ? "bn" : "en";
}

function ovzMessage(key, ...subs) {
  const table = OVIZATRI_MESSAGES[ovzLang()];
  let s = (table && table[key]) ?? OVIZATRI_MESSAGES.en[key] ?? "";
  subs.flat().forEach((v, i) => { s = s.split("$" + (i + 1)).join(String(v)); });
  return s;
}
