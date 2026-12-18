#!/usr/bin/env python3
# Ovizatri contact form backend.
# Receives POST /api/contact from ovizatri.prithusanyal.com/contact/, checks it
# for spam (hidden honeypot field, minimum fill-in time, per-address and daily
# limits, size limits), keeps a copy in a local file and e-mails it to the
# team's mailbox. The address is only in the config file, never on the page.
# No cookies, no third-party services, no tracking.
#
# Config (environment file, mode 600): SMTP_HOST, SMTP_PORT, SMTP_USER,
# SMTP_PASSWORD, MAIL_FROM, CONTACT_TO, optional LISTEN (default 172.17.0.1:8096)
# and SPOOL (default /srv/ovizatri/contact).
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
import json
import os
import re
import smtplib
import ssl
import threading
import time
from email.message import EmailMessage
from email.utils import formataddr
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

E = os.environ
HOST, PORT = E.get("LISTEN", "172.17.0.1:8096").rsplit(":", 1)
SPOOL = E.get("SPOOL", "/srv/ovizatri/contact")
PER_IP_HOUR = 5
PER_DAY = 100
MIN_SECONDS = 4
LIMITS = {"name": 100, "reply": 200, "topic": 40, "message": 5000, "lang": 5}
TOPICS = {"question": "Question", "problem": "Problem / bug", "idea": "Idea",
          "press": "Press / partnership", "other": "Other"}

lock = threading.Lock()
hits = {}      # ip -> [timestamps]
day = [0, 0]   # [day number, count]


def allowed(ip):
    now = time.time()
    with lock:
        d = int(now // 86400)
        if day[0] != d:
            day[:] = [d, 0]
            hits.clear()
        recent = [t for t in hits.get(ip, []) if now - t < 3600]
        if len(recent) >= PER_IP_HOUR or day[1] >= PER_DAY:
            hits[ip] = recent
            return False
        recent.append(now)
        hits[ip] = recent
        day[1] += 1
        return True


def send(rec):
    msg = EmailMessage()
    msg["Subject"] = f"[Ovizatri contact] {TOPICS.get(rec['topic'], 'Other')}: {rec['name'] or 'no name'}"
    msg["From"] = formataddr(("Ovizatri contact form", E["MAIL_FROM"]))
    msg["To"] = E["CONTACT_TO"]
    if re.fullmatch(r"[^@\s<>,]+@[^@\s<>,]+\.[^@\s<>,]+", rec["reply"]):
        msg["Reply-To"] = rec["reply"]
    msg.set_content(
        f"Name: {rec['name']}\nReply to: {rec['reply'] or '(none given)'}\n"
        f"Topic: {TOPICS.get(rec['topic'], 'Other')}\nPage language: {rec['lang']}\n"
        f"Time (UTC): {rec['time']}\n\n{rec['message']}\n")
    with smtplib.SMTP(E["SMTP_HOST"], int(E.get("SMTP_PORT", "587")), timeout=20) as s:
        s.starttls(context=ssl.create_default_context())
        s.login(E["SMTP_USER"], E["SMTP_PASSWORD"])
        s.send_message(msg)


class H(BaseHTTPRequestHandler):
    server_version = "ovizatri-contact"
    sys_version = ""

    def log_message(self, fmt, *args):   # no IP addresses in logs
        pass

    def back(self, lang, result):
        q = "?lang=bn&" if lang == "bn" else "?"
        self.send_response(303)
        self.send_header("Location", f"/contact/{q}r={result}")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        self.send_response(404)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        if self.path.split("?")[0] != "/api/contact":
            return self.do_GET()
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > 20000:
            return self.back("en", "error")
        f = {k: v[0] for k, v in parse_qs(self.rfile.read(n).decode("utf-8", "replace")).items()}
        lang = "bn" if f.get("lang") == "bn" else "en"
        # Honeypot: real people never see or fill the "website" field.
        if f.get("website"):
            return self.back(lang, "sent")
        try:
            age = time.time() - int(f.get("t", "0")) / 1000
        except ValueError:
            age = -1
        if not (MIN_SECONDS <= age <= 86400):
            return self.back(lang, "slow")
        rec = {k: (f.get(k) or "").strip()[:m] for k, m in LIMITS.items()}
        rec["reply"] = rec["reply"].replace("\r", "").replace("\n", "")
        rec["name"] = rec["name"].replace("\r", "").replace("\n", " ")
        if len(rec["message"]) < 5:
            return self.back(lang, "empty")
        ip = self.headers.get("CF-Connecting-IP") or self.headers.get("X-Real-IP") or "?"
        if not allowed(ip):
            return self.back(lang, "limit")
        rec["time"] = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
        os.makedirs(SPOOL, exist_ok=True)
        with open(os.path.join(SPOOL, "messages.jsonl"), "a", encoding="utf-8") as out:
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
        try:
            send(rec)
        except Exception as e:   # kept in the spool file; say so in the journal
            print("mail failed:", type(e).__name__, e, flush=True)
        return self.back(lang, "sent")


if __name__ == "__main__":
    ThreadingHTTPServer((HOST, int(PORT)), H).serve_forever()
