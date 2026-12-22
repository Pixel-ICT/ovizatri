#!/usr/bin/env python3
# Builds Ovizatri's help, report-a-problem, privacy, terms and credits pages
# (English + Bengali) for ovizatri.prithusanyal.com.
#   python3 site/gen.py /srv/ovizatri/www
# The browser links to /help/<topic-name>; nginx serves /help/index.html for
# every topic and the page shows the matching answer first.
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
import json
import os
import shutil
import sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Ovizatri</title><link rel="stylesheet" href="/assets/style.css"><script src="/assets/lang.js"></script>{extra}</head>
<body><nav><a href="/">Ovizatri <span lang="bn">অভিযাত্রী</span></a>
<span class="lang"><button data-l="en">English</button> <button data-l="bn">বাংলা</button></span></nav>
'''
FOOT = '''<p class="note"><span class="en"><a href="/help/">Help</a> · <a href="/feedback/">Report a problem</a> · <a href="/terms/">Terms of Use</a> · <a href="/privacy/">Privacy Notice</a> · <a href="/credits/">Credits</a> · <a href="/contact/">Contact</a> · <a href="/impressum/">Impressum</a><br>Ovizatri is published by Pixel-ICT and developed by Prithu Sanyal. <a href="https://github.com/Pixel-ICT/ovizatri">Source code</a></span><span class="bn" lang="bn"><a href="/help/">সাহায্য</a> · <a href="/feedback/">সমস্যা জানান</a> · <a href="/terms/">ব্যবহারের শর্তাবলি</a> · <a href="/privacy/">গোপনীয়তা নীতি</a> · <a href="/credits/">কৃতজ্ঞতা</a> · <a href="/contact/">যোগাযোগ</a> · <a href="/impressum/">Impressum</a><br>Ovizatri প্রকাশ করেছে Pixel-ICT, তৈরি করেছেন পৃথু স্যন্যাল। <a href="https://github.com/Pixel-ICT/ovizatri">সোর্স কোড</a></span></p>
</body></html>
'''


def page(path, title, body, extra=""):
    os.makedirs(os.path.join(OUT, path), exist_ok=True)
    with open(os.path.join(OUT, path, "index.html"), "w", encoding="utf-8") as f:
        f.write(HEAD.format(title=title, extra=extra) + body + FOOT)


def two(en, bn):
    return f'<div class="en">{en}</div><div class="bn" lang="bn">{bn}</div>\n'


os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
for a in ("style.css", "lang.js", "logo.png", "favicon.png"):
    shutil.copy(os.path.join(HERE, "assets", a), os.path.join(OUT, "assets", a))

# ---------------- Help ----------------
T = [
 ("start", [], "Getting started", "<p>On the first start Ovizatri asks you two things: which search engine to use, and how strong the fingerprinting protection should be (Lighter is the default; Strong can break some sites such as YouTube). To change them later, open the ⋯ menu, then Settings.</p><p>Click the active tab, or press Ctrl+L, to type an address or search. The grid button in the tab row (or Alt+Shift+O) shows all your tabs.</p>",
  "শুরু করা", "<p>প্রথমবার চালু করলে Ovizatri দুটি জিনিস জানতে চায়: কোন সার্চ ইঞ্জিন ব্যবহার করবেন, আর ফিঙ্গারপ্রিন্টিং সুরক্ষা কতটা শক্ত হবে (স্বাভাবিকভাবে হালকা; শক্ত রাখলে YouTube-এর মতো কিছু সাইট ঠিকমতো চলে না)। পরে বদলাতে ⋯ মেনু, তারপর সেটিংস খুলুন।</p><p>ঠিকানা লিখতে বা খুঁজতে সক্রিয় ট্যাবে ক্লিক করুন, বা Ctrl+L চাপুন। ট্যাবের সারির গ্রিড বোতাম (বা Alt+Shift+O) সব ট্যাব একসাথে দেখায়।</p>"),
 ("privacy-protection", ["tracking","tracker","content-blocking","cross-site","social-media","cryptominer","fingerprint","etp","protection","shield","bounce","redirect"],
  "Tracking and fingerprinting protection", "<p>Ovizatri blocks trackers, ads, cryptominers and social-media trackers on every site. The shield icon in the address bar shows what was blocked on the current page. If a site does not work, click the shield and turn protection off for that site only.</p><p>Fingerprinting protection hides details that sites use to recognise your computer. Lighter (default) keeps sites working; Strong hides more but can break some sites.</p>",
  "ট্র্যাকিং ও ফিঙ্গারপ্রিন্টিং সুরক্ষা", "<p>Ovizatri প্রতিটি সাইটে ট্র্যাকার, বিজ্ঞাপন, ক্রিপ্টোমাইনার আর সোশ্যাল মিডিয়া ট্র্যাকার আটকায়। ঠিকানা-বারের ঢাল চিহ্ন দেখায় এই পাতায় কী আটকানো হয়েছে। কোনো সাইট ঠিকমতো না চললে ঢালে ক্লিক করে শুধু সেই সাইটের জন্য সুরক্ষা বন্ধ করুন।</p><p>ফিঙ্গারপ্রিন্টিং সুরক্ষা সেই তথ্যগুলো লুকায় যা দিয়ে সাইট আপনার কম্পিউটার চিনে ফেলে। হালকা (স্বাভাবিক) সাইট সচল রাখে; শক্ত আরও বেশি লুকায় কিন্তু কিছু সাইট ভাঙতে পারে।</p>"),
 ("cookies", ["cookie","site-data","clear","history","delete-browsing","storage","forget","sanitize","cache"],
  "Cookies, history and site data", "<p>Cookies are small notes a website saves in your browser, for example to keep you signed in. Ovizatri keeps each site's cookies in a separate box, so one site can't follow you to another.</p><p>To delete history, cookies or cache: press Ctrl+Shift+Delete, choose what and from when, then click Clear. To remove data for one site only: click the lock icon in the address bar, then Clear cookies and site data.</p>",
  "কুকি, ইতিহাস ও সাইটের তথ্য", "<p>কুকি হলো ছোট নোট যা কোনো ওয়েবসাইট আপনার ব্রাউজারে রাখে, যেমন আপনাকে লগইন রাখার জন্য। Ovizatri প্রতিটি সাইটের কুকি আলাদা বাক্সে রাখে, তাই এক সাইট আপনাকে অন্য সাইটে অনুসরণ করতে পারে না।</p><p>ইতিহাস, কুকি বা ক্যাশ মুছতে: Ctrl+Shift+Delete চাপুন, কী এবং কবে থেকে বেছে নিয়ে মুছুন। শুধু একটি সাইটের তথ্য মুছতে: ঠিকানা-বারের তালা চিহ্নে ক্লিক করে কুকি ও সাইটের তথ্য মুছুন।</p>"),
 ("passwords", ["password","login","breach","lockwise","credential","primary-password","relay"],
  "Saved passwords", "<p>Ovizatri can remember passwords for you. Open the ⋯ menu, then Passwords, to see, edit or delete them. Set a Primary Password in Settings, Privacy and Security, so nobody else using your computer can read them. If a site you use had a data leak, change that password.</p>",
  "সংরক্ষিত পাসওয়ার্ড", "<p>Ovizatri আপনার পাসওয়ার্ড মনে রাখতে পারে। দেখতে, বদলাতে বা মুছতে ⋯ মেনু, তারপর পাসওয়ার্ড খুলুন। সেটিংস, গোপনীয়তা ও নিরাপত্তায় একটি মূল পাসওয়ার্ড দিন, যাতে আপনার কম্পিউটার ব্যবহারকারী অন্য কেউ সেগুলো পড়তে না পারে। আপনার ব্যবহার করা কোনো সাইটের তথ্য ফাঁস হলে সেই পাসওয়ার্ড বদলান।</p>"),
 ("sync", ["sync","account","fxa","pair","send-tab","devices"],
  "Sync between devices", "<p>Ovizatri can sync bookmarks, passwords, history and open tabs between your computer and phone. Sync uses a free Mozilla account (the same service Firefox uses), and your data is encrypted before it leaves your device. Open the ⋯ menu, then Sign in to sync.</p>",
  "ডিভাইসের মধ্যে সিঙ্ক", "<p>Ovizatri আপনার কম্পিউটার আর ফোনের মধ্যে বুকমার্ক, পাসওয়ার্ড, ইতিহাস ও খোলা ট্যাব সিঙ্ক করতে পারে। সিঙ্ক একটি বিনামূল্যের Mozilla অ্যাকাউন্ট ব্যবহার করে (Firefox-ও একই সেবা ব্যবহার করে), আর আপনার তথ্য ডিভাইস ছাড়ার আগেই এনক্রিপ্ট হয়। ⋯ মেনু থেকে সিঙ্কের জন্য সাইন ইন করুন।</p>"),
 ("addons", ["add-on","addon","extension","theme","recommended","plugin","permission-request","quarantine","blocklist","ublock","adblock"],
  "Add-ons and ad blocking", "<p>Ad blocking is built in. You can also add extensions and themes from addons.mozilla.org (Mozilla's add-on store, which Ovizatri uses): open the ⋯ menu, then Add-ons and themes. Only install add-ons you trust: they can read the pages you visit. Add-ons that break the store's safety rules are switched off automatically.</p>",
  "অ্যাড-অন ও বিজ্ঞাপন আটকানো", "<p>বিজ্ঞাপন আটকানো ভেতরেই আছে। addons.mozilla.org থেকে (Mozilla-র অ্যাড-অন দোকান, যা Ovizatri ব্যবহার করে) এক্সটেনশন ও থিমও যোগ করতে পারেন: ⋯ মেনু, তারপর অ্যাড-অন ও থিম। শুধু বিশ্বস্ত অ্যাড-অন ইনস্টল করুন: এগুলো আপনার দেখা পাতা পড়তে পারে। দোকানের নিরাপত্তা নিয়ম ভাঙা অ্যাড-অন নিজে থেকেই বন্ধ হয়ে যায়।</p>"),
 ("connection-errors", ["certificate","secure-connection","connection","error","insecure","https","mixed-content","what-does-your-connection","sec_error","ssl","captive","portal","time","clock","antivirus","mitm","doh","dns"],
  "Connection and security warnings", "<p>Ovizatri shows a warning page when it can't confirm a website is really who it says it is. Do not type passwords or card numbers on such a page.</p><p>Common causes: your computer's date and time are wrong; a public Wi-Fi wants you to sign in first (open any http:// page to see its login page); an antivirus program checks your connections. Ovizatri uses encrypted DNS (Quad9) and falls back to your normal DNS if it doesn't work.</p>",
  "সংযোগ ও নিরাপত্তা সতর্কবার্তা", "<p>কোনো ওয়েবসাইট সত্যিই যা দাবি করছে তা নিশ্চিত করতে না পারলে Ovizatri সতর্কবার্তার পাতা দেখায়। এমন পাতায় পাসওয়ার্ড বা কার্ড নম্বর লিখবেন না।</p><p>সাধারণ কারণ: কম্পিউটারের তারিখ ও সময় ভুল; পাবলিক Wi-Fi আগে লগইন চায় (লগইন পাতা দেখতে যেকোনো http:// পাতা খুলুন); কোনো অ্যান্টিভাইরাস আপনার সংযোগ পরীক্ষা করে। Ovizatri এনক্রিপ্টেড DNS (Quad9) ব্যবহার করে, কাজ না করলে সাধারণ DNS-এ ফিরে যায়।</p>"),
 ("permissions", ["permission","camera","microphone","location","geolocation","notification","autoplay","local-network","xr","vr","popup","pop-up","drm","eme","widevine","screen"],
  "Site permissions", "<p>Websites must ask before they use your camera, microphone, location or send notifications. Click the icon left of the address to see and change what a site may do. Videos with sound don't play by themselves until you allow it. Netflix-style protected video (DRM) is off by default; turn it on in Settings if you need it.</p>",
  "সাইটের অনুমতি", "<p>ক্যামেরা, মাইক্রোফোন, অবস্থান ব্যবহার বা নোটিফিকেশন পাঠানোর আগে ওয়েবসাইটকে জিজ্ঞেস করতে হয়। কোনো সাইট কী করতে পারবে দেখতে ও বদলাতে ঠিকানার বাঁ দিকের চিহ্নে ক্লিক করুন। শব্দসহ ভিডিও আপনি অনুমতি না দিলে নিজে থেকে চলে না। Netflix-এর মতো সুরক্ষিত ভিডিও (DRM) স্বাভাবিকভাবে বন্ধ; দরকার হলে সেটিংসে চালু করুন।</p>"),
 ("troubleshooting", ["crash","hang","troubleshoot","refresh","reset","safe-mode","slow","not-responding","unresponsive","fix","problem","video","audio","sound","high-cpu","memory","performance"],
  "When something goes wrong", "<p>If Ovizatri is slow, crashes or a site doesn't work: first restart Ovizatri and update your system (<code>sudo dnf upgrade --refresh</code> or <code>sudo apt update && sudo apt upgrade</code>). Then try the ⋯ menu, Help, Troubleshoot Mode, which starts without add-ons and custom settings. If it is still broken, <a href=\"/feedback/\">report the problem</a>.</p><p>Tabs you haven't used for 30 minutes are put to sleep to save memory; they reload when you click them.</p>",
  "কিছু ঠিকমতো না চললে", "<p>Ovizatri ধীর হলে, বন্ধ হয়ে গেলে বা কোনো সাইট না চললে: প্রথমে Ovizatri আবার চালু করুন ও সিস্টেম আপডেট করুন (<code>sudo dnf upgrade --refresh</code> বা <code>sudo apt update && sudo apt upgrade</code>)। তারপর ⋯ মেনু, সাহায্য, ট্রাবলশুট মোড চেষ্টা করুন, যা অ্যাড-অন ও নিজস্ব সেটিং ছাড়া চালু হয়। তবুও না ঠিক হলে <a href=\"/feedback/\">সমস্যা জানান</a>।</p><p>৩০ মিনিট ব্যবহার না করা ট্যাব মেমরি বাঁচাতে ঘুমিয়ে পড়ে; ক্লিক করলে আবার লোড হয়।</p>"),
 ("updates", ["update","upgrade","version","release","new","whats-new"],
  "Updates", "<p>Ovizatri updates come with your normal system updates (Software app, or <code>sudo dnf upgrade --refresh</code> / <code>sudo apt upgrade</code>). After an update, restart Ovizatri. What changed is listed on the <a href=\"/releases/\">releases page</a>.</p>",
  "আপডেট", "<p>Ovizatri-র আপডেট আসে সিস্টেমের সাধারণ আপডেটের সাথে (Software অ্যাপ, বা <code>sudo dnf upgrade --refresh</code> / <code>sudo apt upgrade</code>)। আপডেটের পরে Ovizatri আবার চালু করুন। কী বদলেছে তা <a href=\"/releases/\">রিলিজ পাতায়</a> আছে।</p>"),
 ("search", ["search","suggest","engine","address-bar","urlbar","awesome"],
  "Search and the address bar", "<p>You picked a search engine on the first start (DuckDuckGo, Brave Search, Startpage, Mojeek, Google or Bing). To change it: ⋯ menu, Settings, Search. Ovizatri doesn't send what you type to anyone except the search engine you chose.</p>",
  "সার্চ ও ঠিকানা-বার", "<p>প্রথমবার চালু করার সময় আপনি একটি সার্চ ইঞ্জিন বেছে নিয়েছেন (DuckDuckGo, Brave Search, Startpage, Mojeek, Google বা Bing)। বদলাতে: ⋯ মেনু, সেটিংস, সার্চ। আপনি যা লেখেন তা Ovizatri আপনার বেছে নেওয়া সার্চ ইঞ্জিন ছাড়া কাউকে পাঠায় না।</p>"),
 ("tabs", ["tab","container","new-tab","newtab","top-sites","widgets","home","window","bookmark","pin","group","view"],
  "Tabs, new tab page and bookmarks", "<p>All tabs stay in one row; the grid button shows them as an overview. The new tab page shows a search box, your top sites and a daily quote from the 1971 Liberation War. Press Ctrl+D to bookmark a page and Ctrl+Shift+O to manage bookmarks.</p>",
  "ট্যাব, নতুন ট্যাব পাতা ও বুকমার্ক", "<p>সব ট্যাব এক সারিতে থাকে; গ্রিড বোতাম সেগুলো একসাথে দেখায়। নতুন ট্যাব পাতায় আছে সার্চ বক্স, আপনার প্রিয় সাইট আর ১৯৭১-এর মুক্তিযুদ্ধের একটি দৈনিক উক্তি। পাতা বুকমার্ক করতে Ctrl+D, বুকমার্ক সাজাতে Ctrl+Shift+O চাপুন।</p>"),
 ("pdf", ["pdf","viewer","document","print"],
  "PDF files and printing", "<p>PDF files open right in Ovizatri. You can fill in forms, add text or signatures, and save. Press Ctrl+P to print a page or PDF.</p>",
  "PDF ফাইল ও প্রিন্ট", "<p>PDF ফাইল সরাসরি Ovizatri-তে খোলে। ফর্ম পূরণ, লেখা বা স্বাক্ষর যোগ করে সংরক্ষণ করতে পারেন। পাতা বা PDF প্রিন্ট করতে Ctrl+P চাপুন।</p>"),
 ("translations", ["translat","language","bengali","bangla","locale","spell","dictionar"],
  "Languages and translation", "<p>Ovizatri follows your system language: Bengali or English. To change it: ⋯ menu, Settings, Language. Ovizatri can translate web pages on your own computer, so the text is not sent to a translation company.</p>",
  "ভাষা ও অনুবাদ", "<p>Ovizatri আপনার সিস্টেমের ভাষা অনুসরণ করে: বাংলা বা ইংরেজি। বদলাতে: ⋯ মেনু, সেটিংস, ভাষা। Ovizatri আপনার নিজের কম্পিউটারেই ওয়েব পাতা অনুবাদ করতে পারে, তাই লেখা কোনো অনুবাদ কোম্পানির কাছে যায় না।</p>"),
 ("data", ["backup","import","profile","migrat","export","restore","default-browser","set-default"],
  "Your data, import and default browser", "<p>Your bookmarks, passwords and settings are kept in the <code>.ovizatri</code> folder in your home folder (older test versions used <code>.librewolf</code>; Ovizatri copies it over once). To bring bookmarks and passwords from another browser: ⋯ menu, Bookmarks, Manage bookmarks, Import. To make Ovizatri your default browser: Settings, General.</p>",
  "আপনার তথ্য, ইমপোর্ট ও ডিফল্ট ব্রাউজার", "<p>আপনার বুকমার্ক, পাসওয়ার্ড ও সেটিং হোম ফোল্ডারের <code>.ovizatri</code> ফোল্ডারে থাকে (পুরোনো পরীক্ষামূলক সংস্করণে <code>.librewolf</code> ছিল; Ovizatri একবার সেটি কপি করে নেয়)। অন্য ব্রাউজার থেকে বুকমার্ক ও পাসওয়ার্ড আনতে: ⋯ মেনু, বুকমার্ক, বুকমার্ক পরিচালনা, ইমপোর্ট। Ovizatri-কে ডিফল্ট ব্রাউজার করতে: সেটিংস, সাধারণ।</p>"),
 ("private", ["private","incognito"],
  "Private windows", "<p>A private window (Ctrl+Shift+P) forgets your history, cookies and form data when you close it. It does not hide you from your internet provider or the websites themselves.</p>",
  "প্রাইভেট উইন্ডো", "<p>প্রাইভেট উইন্ডো (Ctrl+Shift+P) বন্ধ করলে ইতিহাস, কুকি ও ফর্মের তথ্য ভুলে যায়। তবে এটি আপনাকে ইন্টারনেট সেবাদাতা বা ওয়েবসাইটের কাছ থেকে লুকায় না।</p>"),
]
idx = {t[0]: t[1] for t in T}
body = two('<h1>Help</h1><p>Short answers about Ovizatri. Can\'t find yours? <a href="/feedback/">Ask or report a problem</a>.</p>',
           '<h1>সাহায্য</h1><p>Ovizatri নিয়ে ছোট উত্তর। আপনারটা না পেলে <a href="/feedback/">প্রশ্ন করুন বা সমস্যা জানান</a>।</p>')
for tid, kw, et, eb, bt, bb in T:
    body += f'<section class="topic" id="{tid}">' + two(f"<h2>{et}</h2>{eb}", f"<h2>{bt}</h2>{bb}") + "</section>\n"
script = '''<script>
// Links from inside Ovizatri come as /help/<topic-name>: show the matching answer first.
document.addEventListener('DOMContentLoaded',function(){
  var K=%s;
  var slug=decodeURIComponent(location.pathname.replace(/^\\/help\\/?/,'')+' '+location.hash).toLowerCase();
  if(!slug.trim())return;
  var best=null,score=0;
  Object.keys(K).forEach(function(id){var s=0;K[id].forEach(function(k){if(slug.indexOf(k)>=0)s+=k.length});if(s>score){score=s;best=id}});
  var el=document.getElementById(best||'start');
  el.classList.add('hit');
  el.parentNode.insertBefore(el,document.querySelector('section.topic'));
  el.scrollIntoView();
});
</script>''' % json.dumps(idx)
page("help", "Help", body + script)

# ---------------- Report a problem ----------------
page("feedback", "Report a problem", two(
 '<h1>Report a problem</h1><p>Ovizatri is in alpha. To report a problem or share an idea, use the <a href="/contact/">contact form</a>. It helps to say:</p><ul><li>what you did, what you expected, and what happened instead;</li><li>the website address, if it is about a website;</li><li>your Ovizatri version (⋯ menu, Help, About Ovizatri) and your system (for example Fedora 44).</li></ul><p><a href="/contact/" class="button">Open the contact form</a></p><p>The <a href="/help/">help pages</a> answer common questions.</p>',
 '<h1>সমস্যা জানান</h1><p>Ovizatri এখন আলফা পর্যায়ে। সমস্যা জানাতে বা ভাবনা ভাগ করতে <a href="/contact/">যোগাযোগ ফর্ম</a> ব্যবহার করুন। লিখলে সুবিধা হয়:</p><ul><li>আপনি কী করেছিলেন, কী আশা করেছিলেন, আর কী ঘটেছে;</li><li>কোনো ওয়েবসাইট নিয়ে হলে তার ঠিকানা;</li><li>আপনার Ovizatri সংস্করণ (⋯ মেনু, সাহায্য, Ovizatri সম্পর্কে) ও সিস্টেম (যেমন Fedora 44)।</li></ul><p><a href="/contact/" class="button">যোগাযোগ ফর্ম খুলুন</a></p><p>সাধারণ প্রশ্নের উত্তর <a href="/help/">সাহায্য পাতায়</a> আছে।</p>'))

# ---------------- Privacy ----------------
ADDR_EN = 'Prithu Sanyal (Pixel-ICT), Josef-Schregel-Str. 38, 52349 Düren, Germany, e-mail <a href="mailto:mail@prithusanyal.com">mail@prithusanyal.com</a>'
ADDR_BN = 'পৃথু স্যন্যাল (Pixel-ICT), Josef-Schregel-Str. 38, 52349 Düren, জার্মানি, ই-মেইল <a href="mailto:mail@prithusanyal.com">mail@prithusanyal.com</a>'
AI_EN = ''
AI_BN = ''
page("privacy", "Privacy Notice", two(
 f'''<h1>Privacy Notice</h1><p class="note">Last updated 19 December 2026</p>
<p><b>Ovizatri collects nothing about you.</b> It has no telemetry, no usage statistics, no advertising and no account of its own. Your history, bookmarks, passwords and settings stay on your computer.</p>
<h2>Who is responsible</h2><p>The controller under the EU General Data Protection Regulation (GDPR) is {ADDR_EN}. See also the <a href="/impressum/">Impressum</a>.</p>
<h2>The browser: what leaves your computer, and why</h2><ul>
<li><b>Websites you visit</b> get what any browser sends them. Ovizatri blocks trackers and hides fingerprinting details.</li>
<li><b>Search</b>: what you type in the address bar goes only to the search engine you chose.</li>
<li><b>Encrypted DNS</b>: website names are looked up through Quad9 (dns.quad9.net, Switzerland), a non-profit that does not keep your IP address. If it fails, your normal DNS is used.</li>
<li><b>Safe-browsing and certificate checks</b> and <b>add-on updates</b> use Mozilla's services, as in Firefox.</li>
<li><b>Sync</b> (only if you sign in) uses a Mozilla account; your data is encrypted on your device first.</li></ul>
<p>Search engines, Quad9 and Mozilla run these services themselves; their own privacy notices apply.</p>
<h2>This website and updates</h2><p>This website and the update server run on our own server. Visits pass through Cloudflare (Cloudflare, Inc., USA), which delivers the pages and protects the site from attacks; to do that it handles your IP address. Cloudflare is certified under the EU-US Data Privacy Framework. When your package manager downloads Ovizatri updates, the same applies. Our own server keeps no visitor logs. Legal basis: our legitimate interest in a safe, working website and update service (Art. 6 (1) (f) GDPR).</p>
<h2>Contact form</h2><p>If you write to us through the <a href="/contact/">contact form</a>, we receive your message, the name and reply address you give (both optional) and the time. Your IP address is used for one hour, only in memory, to stop spam, and is not saved. We use your message only to answer you, and we don't sell or share it.{AI_EN} Legal basis: answering your request (Art. 6 (1) (b) and (f) GDPR). We delete messages when the conversation is finished, at the latest after 12 months.</p>
<h2>Crash reports</h2><p>Ovizatri never sends crash reports unless a future version asks you first and you say yes.</p>
<h2>Cookies and profiling</h2><p>This website uses no cookies and no tracking. We make no automated decisions or profiles about you.</p>
<h2>Your rights</h2><p>You can ask us what data we have about you, and ask us to correct it, delete it, limit its use, or give it to you in a portable form (Art. 15 to 20 GDPR). You can object to processing based on our legitimate interest (Art. 21 GDPR). You can also complain to a data protection authority, for example the one in the EU country where you live or, for us, the data protection authority of North Rhine-Westphalia (LDI NRW). Write to us at <a href="mailto:mail@prithusanyal.com">mail@prithusanyal.com</a> or through the <a href="/contact/">contact form</a>.</p>''',
 f'''<h1>গোপনীয়তা নীতি</h1><p class="note">সর্বশেষ হালনাগাদ ১৯ ডিসেম্বর ২০২৬</p>
<p><b>Ovizatri আপনার সম্পর্কে কিছুই সংগ্রহ করে না।</b> এতে কোনো টেলিমেট্রি, ব্যবহারের পরিসংখ্যান, বিজ্ঞাপন বা নিজস্ব অ্যাকাউন্ট নেই। আপনার ইতিহাস, বুকমার্ক, পাসওয়ার্ড ও সেটিং আপনার কম্পিউটারেই থাকে।</p>
<h2>দায়িত্বে কে</h2><p>ইউরোপীয় ইউনিয়নের সাধারণ ডেটা সুরক্ষা বিধি (GDPR) অনুযায়ী দায়িত্বপ্রাপ্ত ব্যক্তি (controller): {ADDR_BN}। <a href="/impressum/">Impressum</a>-ও দেখুন।</p>
<h2>ব্রাউজার: কী আপনার কম্পিউটারের বাইরে যায়, আর কেন</h2><ul>
<li><b>যে ওয়েবসাইটে যান</b> সেগুলো যেকোনো ব্রাউজারের মতোই তথ্য পায়। Ovizatri ট্র্যাকার আটকায় ও ফিঙ্গারপ্রিন্টিংয়ের তথ্য লুকায়।</li>
<li><b>সার্চ</b>: ঠিকানা-বারে যা লেখেন তা শুধু আপনার বেছে নেওয়া সার্চ ইঞ্জিনে যায়।</li>
<li><b>এনক্রিপ্টেড DNS</b>: ওয়েবসাইটের নাম খোঁজা হয় Quad9 (dns.quad9.net, সুইজারল্যান্ড) দিয়ে, একটি অলাভজনক প্রতিষ্ঠান যা আপনার IP ঠিকানা রাখে না। কাজ না করলে আপনার সাধারণ DNS ব্যবহার হয়।</li>
<li><b>নিরাপদ ব্রাউজিং ও সার্টিফিকেট যাচাই</b> এবং <b>অ্যাড-অন আপডেট</b> Firefox-এর মতোই Mozilla-র সেবা ব্যবহার করে।</li>
<li><b>সিঙ্ক</b> (শুধু সাইন ইন করলে) একটি Mozilla অ্যাকাউন্ট ব্যবহার করে; তথ্য আগে আপনার ডিভাইসেই এনক্রিপ্ট হয়।</li></ul>
<p>এই সেবাগুলো সার্চ ইঞ্জিন, Quad9 ও Mozilla নিজেরাই চালায়; তাদের নিজস্ব গোপনীয়তা নীতি প্রযোজ্য।</p>
<h2>এই ওয়েবসাইট ও আপডেট</h2><p>এই ওয়েবসাইট ও আপডেট সার্ভার আমাদের নিজস্ব সার্ভারে চলে। ভিজিট Cloudflare (Cloudflare, Inc., যুক্তরাষ্ট্র)-এর মধ্য দিয়ে যায়, যা পাতা পৌঁছে দেয় ও সাইটকে আক্রমণ থেকে রক্ষা করে; এজন্য এটি আপনার IP ঠিকানা ব্যবহার করে। Cloudflare, EU-US Data Privacy Framework-এর অধীনে সনদপ্রাপ্ত। আপনার সিস্টেম Ovizatri-র আপডেট নামালেও একই কথা প্রযোজ্য। আমাদের নিজস্ব সার্ভার ভিজিটরদের কোনো লগ রাখে না। আইনি ভিত্তি: নিরাপদ ও সচল ওয়েবসাইট ও আপডেট সেবায় আমাদের বৈধ স্বার্থ (GDPR অনুচ্ছেদ ৬ (১) (চ))।</p>
<h2>যোগাযোগ ফর্ম</h2><p><a href="/contact/">যোগাযোগ ফর্ম</a> দিয়ে লিখলে আমরা পাই আপনার বার্তা, আপনার দেওয়া নাম ও উত্তরের ঠিকানা (দুটোই ঐচ্ছিক) এবং সময়। স্প্যাম ঠেকাতে আপনার IP ঠিকানা এক ঘণ্টা শুধু মেমরিতে ব্যবহার হয়, কোথাও সংরক্ষণ হয় না। বার্তাটি শুধু আপনাকে উত্তর দিতে ব্যবহার হয়; আমরা তা বিক্রি করি না, কাউকে দিই না।{AI_BN} আইনি ভিত্তি: আপনার অনুরোধের উত্তর দেওয়া (GDPR অনুচ্ছেদ ৬ (১) (খ) ও (চ))। কথোপকথন শেষ হলে, সর্বোচ্চ ১২ মাস পরে, বার্তা মুছে ফেলা হয়।</p>
<h2>ক্র্যাশ রিপোর্ট</h2><p>ভবিষ্যতের কোনো সংস্করণ আগে আপনাকে জিজ্ঞেস না করলে এবং আপনি রাজি না হলে Ovizatri কখনো ক্র্যাশ রিপোর্ট পাঠায় না।</p>
<h2>কুকি ও প্রোফাইলিং</h2><p>এই ওয়েবসাইটে কোনো কুকি বা ট্র্যাকিং নেই। আমরা আপনার সম্পর্কে কোনো স্বয়ংক্রিয় সিদ্ধান্ত নিই না, প্রোফাইলও বানাই না।</p>
<h2>আপনার অধিকার</h2><p>আপনার সম্পর্কে আমাদের কাছে কী তথ্য আছে তা জানতে চাইতে, এবং তা সংশোধন, মুছে ফেলা, ব্যবহার সীমিত করা বা বহনযোগ্য আকারে পাওয়ার অনুরোধ করতে পারেন (GDPR অনুচ্ছেদ ১৫ থেকে ২০)। আমাদের বৈধ স্বার্থের ভিত্তিতে প্রক্রিয়াকরণে আপত্তি জানাতে পারেন (GDPR অনুচ্ছেদ ২১)। কোনো ডেটা সুরক্ষা কর্তৃপক্ষের কাছে অভিযোগও করতে পারেন, যেমন আপনি যে EU দেশে থাকেন সেখানকার কর্তৃপক্ষ, অথবা আমাদের ক্ষেত্রে নর্থ রাইন-ওয়েস্টফালিয়ার ডেটা সুরক্ষা কর্তৃপক্ষ (LDI NRW)। লিখুন <a href="mailto:mail@prithusanyal.com">mail@prithusanyal.com</a> ঠিকানায় অথবা <a href="/contact/">যোগাযোগ ফর্মে</a>।</p>'''))

# ---------------- Terms ----------------
page("terms", "Terms of Use", two(
 '''<h1>Terms of Use</h1><p class="note">Last updated 19 December 2026</p>
<p>Ovizatri is free and open-source software. You may use it for any purpose, share it and change it under the <a href="https://www.mozilla.org/MPL/2.0/">Mozilla Public License 2.0</a>. Parts of Ovizatri come from other open-source projects under their own licenses; in Ovizatri open <code>about:license</code> to read them.</p>
<h2>Test version (alpha)</h2><p>Ovizatri is an early test version (alpha). It is meant for testing. It may have bugs, change without notice, stop working, or lose data such as bookmarks, passwords or settings. Keep backups and don't rely on it for important work.</p>
<h2>Warranty and liability</h2><p>Ovizatri is given to you free of charge. As far as the law allows, there is no warranty; the license says the same.</p><p>We are fully liable for harm caused on purpose or by gross negligence, for injury to life, body or health, and under the German Product Liability Act (Produkthaftungsgesetz). Because Ovizatri is a free gift, we are otherwise not liable; for defects, we answer only for defects we knowingly hid (German Civil Code, §§ 521, 523 and 524 BGB).</p>
<h2>Names and logo</h2><p>The name Ovizatri (অভিযাত্রী) and its logo identify this browser. If you change the code and share your own version, please give it a different name and logo so people don't mix them up.</p>
<h2>Other services</h2><p>Websites, search engines and services you use through Ovizatri (for example Mozilla's Sync and add-on store) have their own terms.</p>
<h2>Which law applies</h2><p>These terms are governed by German law, without the UN Convention on Contracts for the International Sale of Goods (CISG). If you are a consumer living in another country, you keep the protection of the mandatory consumer laws of your country.</p>
<h2>Who makes Ovizatri</h2><p>Ovizatri is published by Pixel-ICT and developed and built by Prithu Sanyal. Full address and e-mail: <a href="/impressum/">Impressum</a>. You can also use the <a href="/contact/">contact form</a>.</p>
<h2>Built on Firefox and LibreWolf</h2><p>Ovizatri is built on Firefox by Mozilla and on LibreWolf. It is not made by or affiliated with Mozilla or the LibreWolf project. Firefox and Mozilla are trademarks of the Mozilla Foundation.</p>''',
 '''<h1>ব্যবহারের শর্তাবলি</h1><p class="note">সর্বশেষ হালনাগাদ ১৯ ডিসেম্বর ২০২৬</p>
<p>Ovizatri বিনামূল্যের ও মুক্ত-উৎসের সফটওয়্যার। <a href="https://www.mozilla.org/MPL/2.0/">Mozilla Public License 2.0</a>-এর অধীনে আপনি যেকোনো কাজে এটি ব্যবহার, বিতরণ ও পরিবর্তন করতে পারেন। Ovizatri-র কিছু অংশ অন্য মুক্ত-উৎস প্রকল্প থেকে এসেছে, তাদের নিজস্ব লাইসেন্সে; Ovizatri-তে <code>about:license</code> খুলে সেগুলো পড়ুন।</p>
<h2>পরীক্ষামূলক সংস্করণ (আলফা)</h2><p>Ovizatri একটি প্রাথমিক পরীক্ষামূলক সংস্করণ (আলফা), শুধু পরীক্ষার জন্য। এতে ত্রুটি থাকতে পারে, আগাম না জানিয়ে বদলে যেতে বা কাজ বন্ধ করে দিতে পারে, অথবা বুকমার্ক, পাসওয়ার্ড বা সেটিংয়ের মতো তথ্য হারিয়ে যেতে পারে। ব্যাকআপ রাখুন এবং গুরুত্বপূর্ণ কাজে এর উপর নির্ভর করবেন না।</p>
<h2>ওয়ারেন্টি ও দায়</h2><p>Ovizatri আপনাকে বিনামূল্যে দেওয়া হয়। আইন যতটা অনুমতি দেয়, ততটা পর্যন্ত কোনো ওয়ারেন্টি নেই; লাইসেন্সেও একই কথা বলা আছে।</p><p>ইচ্ছাকৃত বা গুরুতর অবহেলায় ঘটা ক্ষতি, জীবন, শরীর বা স্বাস্থ্যের ক্ষতি, এবং জার্মান পণ্য দায় আইনের (Produkthaftungsgesetz) অধীনে ক্ষতির জন্য আমরা পূর্ণ দায় নিই। Ovizatri বিনামূল্যের উপহার বলে এর বাইরে আমরা দায়ী নই; ত্রুটির ক্ষেত্রে শুধু সেই ত্রুটির দায় নিই যা আমরা জেনেশুনে গোপন করেছি (জার্মান দেওয়ানি বিধি, BGB §§ ৫২১, ৫২৩ ও ৫২৪)।</p>
<h2>নাম ও লোগো</h2><p>Ovizatri (অভিযাত্রী) নাম ও লোগো এই ব্রাউজারকে চেনায়। কোড বদলে নিজের সংস্করণ বিতরণ করলে দয়া করে আলাদা নাম ও লোগো দিন, যাতে মানুষ গুলিয়ে না ফেলে।</p>
<h2>অন্যান্য সেবা</h2><p>Ovizatri দিয়ে ব্যবহার করা ওয়েবসাইট, সার্চ ইঞ্জিন ও সেবার (যেমন Mozilla-র সিঙ্ক ও অ্যাড-অন দোকান) নিজস্ব শর্ত আছে।</p>
<h2>কোন আইন প্রযোজ্য</h2><p>এই শর্তাবলিতে জার্মান আইন প্রযোজ্য, তবে জাতিসংঘের আন্তর্জাতিক পণ্য বিক্রয় চুক্তি সনদ (CISG) প্রযোজ্য নয়। আপনি অন্য দেশে বসবাসকারী ভোক্তা হলে, আপনার দেশের বাধ্যতামূলক ভোক্তা-সুরক্ষা আইনের সুরক্ষা আপনি পাবেন।</p>
<h2>Ovizatri কারা তৈরি করে</h2><p>Ovizatri প্রকাশ করেছে Pixel-ICT, তৈরি ও নির্মাণ করেছেন পৃথু স্যন্যাল। পূর্ণ ঠিকানা ও ই-মেইল: <a href="/impressum/">Impressum</a>। <a href="/contact/">যোগাযোগ ফর্মও</a> ব্যবহার করতে পারেন।</p>
<h2>Firefox ও LibreWolf-এর ভিত্তিতে তৈরি</h2><p>Ovizatri, Mozilla-র Firefox এবং LibreWolf-এর ভিত্তিতে তৈরি। এটি Mozilla বা LibreWolf প্রকল্পের তৈরি নয়, তাদের সাথে যুক্তও নয়। Firefox ও Mozilla, Mozilla Foundation-এর ট্রেডমার্ক।</p>'''))

# ---------------- Impressum ----------------
page("impressum", "Impressum", two(
 '''<h1>Impressum</h1><p class="note">Information under § 5 DDG and § 18 MStV</p>
<p>Prithu Sanyal<br>Pixel-ICT (publishing name of Prithu Sanyal)<br>Josef-Schregel-Str. 38<br>52349 Düren<br>Germany</p>
<p>E-mail: <a href="mailto:mail@prithusanyal.com">mail@prithusanyal.com</a><br>You can also write to us through the <a href="/contact/">contact form</a>.</p>
<p>Responsible for the content (§ 18 (2) MStV): Prithu Sanyal, address as above.</p>
<p>Consumer dispute resolution: we are not willing or obliged to take part in dispute resolution proceedings before a consumer arbitration board.</p>
<p>See also the <a href="/terms/">Terms of Use</a> and the <a href="/privacy/">Privacy Notice</a>.</p>''',
 '''<h1>Impressum (প্রকাশকের তথ্য)</h1><p class="note">জার্মান আইন § 5 DDG ও § 18 MStV অনুযায়ী তথ্য</p>
<p>পৃথু স্যন্যাল (Prithu Sanyal)<br>Pixel-ICT (পৃথু স্যন্যালের প্রকাশনা-নাম)<br>Josef-Schregel-Str. 38<br>52349 Düren<br>জার্মানি</p>
<p>ই-মেইল: <a href="mailto:mail@prithusanyal.com">mail@prithusanyal.com</a><br><a href="/contact/">যোগাযোগ ফর্ম</a> দিয়েও লিখতে পারেন।</p>
<p>বিষয়বস্তুর দায়িত্বে (§ 18 (2) MStV): পৃথু স্যন্যাল, ঠিকানা উপরে।</p>
<p>ভোক্তা বিরোধ নিষ্পত্তি: ভোক্তা সালিশি বোর্ডের সামনে বিরোধ নিষ্পত্তি প্রক্রিয়ায় অংশ নিতে আমরা ইচ্ছুক নই, বাধ্যও নই।</p>
<p><a href="/terms/">ব্যবহারের শর্তাবলি</a> ও <a href="/privacy/">গোপনীয়তা নীতি</a>-ও দেখুন।</p>'''))

# ---------------- Credits ----------------
page("credits", "Credits", two(
 '''<h1>Credits</h1>
<h2>Made by</h2><ul><li>Publisher: <b>Pixel-ICT</b></li><li>Developer and builder: <b>Prithu Sanyal</b></li>
<li>Website: <a href="/">ovizatri.prithusanyal.com</a></li><li>Source code: <a href="https://github.com/Pixel-ICT/ovizatri">github.com/Pixel-ICT/ovizatri</a></li></ul>
<p><a href="/contact/" class="button">Contact us</a></p>
<h2>Thank you</h2><p>Ovizatri stands on the work of many people. Thank you:</p><ul>
<li><b>Mozilla</b> and the thousands of contributors to <a href="https://www.mozilla.org/credits/">Firefox</a>, the engine and most of the browser.</li>
<li>The <b><a href="https://librewolf.net/">LibreWolf</a></b> project, for its privacy settings and patches.</li>
<li><b>Raymond Hill</b> and contributors of uBlock Origin, and the authors of the filter lists.</li>
<li>The translators of <b>Mozilla's Bengali localisation</b>.</li>
<li><b>Quad9</b> for free encrypted DNS, and the search engines in the first-run picker.</li>
<li>The designers of the <b>Noto Sans Bengali</b> and <b>Outfit</b> fonts used in the logo.</li></ul>
<p>The full list of licenses is inside Ovizatri at <code>about:license</code>.</p>''',
 '''<h1>কৃতজ্ঞতা</h1>
<h2>নির্মাতা</h2><ul><li>প্রকাশক: <b>Pixel-ICT</b></li><li>ডেভেলপার ও নির্মাতা: <b>পৃথু স্যন্যাল (Prithu Sanyal)</b></li>
<li>ওয়েবসাইট: <a href="/">ovizatri.prithusanyal.com</a></li><li>সোর্স কোড: <a href="https://github.com/Pixel-ICT/ovizatri">github.com/Pixel-ICT/ovizatri</a></li></ul>
<p><a href="/contact/" class="button">যোগাযোগ করুন</a></p>
<h2>ধন্যবাদ</h2><p>Ovizatri অনেক মানুষের কাজের ওপর দাঁড়িয়ে আছে। ধন্যবাদ:</p><ul>
<li><b>Mozilla</b> ও <a href="https://www.mozilla.org/credits/">Firefox</a>-এর হাজারো অবদানকারীকে, যাঁদের তৈরি ইঞ্জিন ও ব্রাউজারের বেশিরভাগ অংশ।</li>
<li><b><a href="https://librewolf.net/">LibreWolf</a></b> প্রকল্পকে, এর গোপনীয়তা সেটিং ও প্যাচের জন্য।</li>
<li>uBlock Origin-এর <b>Raymond Hill</b> ও অবদানকারীদের, আর ফিল্টার তালিকার লেখকদের।</li>
<li><b>Mozilla-র বাংলা অনুবাদের</b> অনুবাদকদের।</li>
<li>বিনামূল্যের এনক্রিপ্টেড DNS-এর জন্য <b>Quad9</b>-কে, আর প্রথমবারের তালিকার সার্চ ইঞ্জিনগুলোকে।</li>
<li>লোগোর <b>Noto Sans Bengali</b> ও <b>Outfit</b> ফন্টের নকশাকারদের।</li></ul>
<p>সব লাইসেন্সের পূর্ণ তালিকা Ovizatri-র ভেতরে <code>about:license</code>-এ আছে।</p>'''))

# ---------------- Contact ----------------
FORM = """<form class="contact" method="post" action="/api/contact">
<input type="hidden" name="lang" value="{lang}"><input type="hidden" name="t" value="">
<label class="hp" aria-hidden="true">Website <input name="website" tabindex="-1" autocomplete="off"></label>
<label>{l_name}<input name="name" maxlength="100" autocomplete="name"></label>
<label>{l_reply}<input name="reply" maxlength="200" autocomplete="email" placeholder="{p_reply}"></label>
<label>{l_topic}<select name="topic">{opts}</select></label>
<label>{l_msg}<textarea name="message" rows="8" maxlength="5000" required minlength="5"></textarea></label>
<button type="submit">{send}</button></form>"""
def opts(names):
    return "".join(f'<option value="{v}">{n}</option>' for v, n in zip(("question","problem","idea","press","other"), names))
MSG = {"sent": ("Thank you! Your message was sent. If you gave a reply address, we'll answer you there.", "ধন্যবাদ! আপনার বার্তা পাঠানো হয়েছে। উত্তরের ঠিকানা দিলে সেখানে উত্তর দেব।"),
       "slow": ("Please wait a few seconds before sending, then try again.", "পাঠানোর আগে কয়েক সেকেন্ড অপেক্ষা করে আবার চেষ্টা করুন।"),
       "empty": ("Please write a message.", "অনুগ্রহ করে একটি বার্তা লিখুন।"),
       "limit": ("Too many messages right now. Please try again later.", "এই মুহূর্তে অনেক বার্তা এসেছে। পরে আবার চেষ্টা করুন।"),
       "error": ("Something went wrong. Please try again.", "কিছু ভুল হয়েছে। আবার চেষ্টা করুন।")}
en = ('<h1>Contact</h1><p>Questions, problems, ideas or press: write to the Ovizatri team here. '
      'Name and reply address are optional; without a reply address we can read your message but can\'t answer it.</p>'
      '<p class="result" data-r="sent" hidden>%s</p>' % MSG["sent"][0]
      + "".join('<p class="result err" data-r="%s" hidden>%s</p>' % (k, v[0]) for k, v in MSG.items() if k != "sent")
      + FORM.format(lang="en", l_name="Your name (optional)", l_reply="Reply e-mail (optional)", p_reply="so we can answer you",
                    l_topic="About", opts=opts(("A question", "A problem or bug", "An idea", "Press or partnership", "Something else")),
                    l_msg="Message", send="Send message")
      + '<p class="note">Ovizatri is published by Pixel-ICT and developed by Prithu Sanyal. This form uses no cookies and no outside services. See the <a href="/privacy/">Privacy Notice</a>.</p>')
bn = ('<h1>যোগাযোগ</h1><p>প্রশ্ন, সমস্যা, ভাবনা বা সংবাদমাধ্যম: এখানে Ovizatri দলকে লিখুন। '
      'নাম ও উত্তরের ঠিকানা ঐচ্ছিক; উত্তরের ঠিকানা না দিলে আমরা বার্তা পড়তে পারি, কিন্তু উত্তর দিতে পারি না।</p>'
      '<p class="result" data-r="sent" hidden>%s</p>' % MSG["sent"][1]
      + "".join('<p class="result err" data-r="%s" hidden>%s</p>' % (k, v[1]) for k, v in MSG.items() if k != "sent")
      + FORM.format(lang="bn", l_name="আপনার নাম (ঐচ্ছিক)", l_reply="উত্তরের ই-মেইল (ঐচ্ছিক)", p_reply="যাতে আমরা উত্তর দিতে পারি",
                    l_topic="বিষয়", opts=opts(("প্রশ্ন", "সমস্যা বা ত্রুটি", "ভাবনা", "সংবাদমাধ্যম বা অংশীদারি", "অন্য কিছু")),
                    l_msg="বার্তা", send="বার্তা পাঠান")
      + '<p class="note">Ovizatri প্রকাশ করেছে Pixel-ICT, তৈরি করেছেন পৃথু স্যন্যাল। এই ফর্মে কোনো কুকি বা বাইরের সেবা নেই। <a href="/privacy/">গোপনীয়তা নীতি</a> দেখুন।</p>')
cscript = """<script>
document.addEventListener('DOMContentLoaded',function(){
  var t=Date.now();document.querySelectorAll('form.contact input[name=t]').forEach(function(e){e.value=t});
  var r=new URLSearchParams(location.search).get('r');
  if(r)document.querySelectorAll('.result[data-r="'+r+'"]').forEach(function(e){e.hidden=false});
  if(r==='sent')document.querySelectorAll('form.contact').forEach(function(f){f.hidden=true});
});
</script>"""
page("contact", "Contact", two(en, bn) + cscript)
print("site pages written to", OUT)
