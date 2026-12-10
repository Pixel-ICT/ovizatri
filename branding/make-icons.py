#!/usr/bin/env python3
# Regenerate the browser branding icons from the approved v7 logo PNGs in
# branding/source/. Run from the repo root: python3 branding/make-icons.py
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
import os
import shutil

from PIL import Image

SRC = "branding/source"
OUT = "branding/ovizatri"
os.makedirs(f"{OUT}/content", exist_ok=True)


def load(name):
    return Image.open(f"{SRC}/{name}.png").convert("RGBA")


full = load("ovizatri-icon-512")    # full icon, 64 px and up
small48 = load("ovizatri-icon-small-48")  # fighter + flag, 32-48 px
small32 = load("ovizatri-icon-small-32")
tiny16 = load("ovizatri-icon-tiny-16")    # flag on pole, 16 px
mark = load("ovizatri-mark-512")


def resized(img, size):
    return img if img.size == (size, size) else img.resize((size, size), Image.LANCZOS)


sizes = {16: tiny16, 22: small48, 24: small48, 32: small32, 48: small48,
         64: full, 128: full, 256: full}
icons = {}
for size, base in sizes.items():
    icons[size] = resized(base, size)
    icons[size].save(f"{OUT}/default{size}.png", optimize=True)

# About dialog and about: pages.
resized(mark, 192).save(f"{OUT}/content/about-logo.png", optimize=True)
resized(mark, 384).save(f"{OUT}/content/about-logo@2x.png", optimize=True)
resized(mark, 192).save(f"{OUT}/content/about-logo-private.png", optimize=True)
resized(mark, 384).save(f"{OUT}/content/about-logo-private@2x.png", optimize=True)
resized(full, 256).save(f"{OUT}/content/about.png", optimize=True)
shutil.copy(f"{SRC}/ovizatri-mark.svg", f"{OUT}/content/about-logo.svg")
shutil.copy(f"{SRC}/ovizatri-logo-horizontal.svg", f"{OUT}/content/about-wordmark.svg")
shutil.copy(f"{SRC}/ovizatri-logo-horizontal.svg", f"{OUT}/content/firefox-wordmark.svg")
shutil.copy(f"{SRC}/ovizatri-icon.svg", f"{OUT}/file.svg")

# Windows and macOS app icons (used from Phase 2 on; kept current now).
ico_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
icons[256].save(f"{OUT}/firefox.ico", sizes=ico_sizes)
icons[256].save(f"{OUT}/firefox64.ico", sizes=ico_sizes)
resized(full, 1024).save(f"{OUT}/firefox.icns")

# Linux desktop icons for packaging (hicolor theme sizes).
for size in (16, 22, 24, 32, 48, 64, 128, 256, 512):
    d = f"packaging/icons/hicolor/{size}x{size}/apps"
    os.makedirs(d, exist_ok=True)
    (icons.get(size) or resized(full, size)).save(f"{d}/ovizatri.png", optimize=True)
d = "packaging/icons/hicolor/scalable/apps"
os.makedirs(d, exist_ok=True)
shutil.copy(f"{SRC}/ovizatri-icon.svg", f"{d}/ovizatri.svg")
d = "packaging/icons/hicolor/symbolic/apps"
os.makedirs(d, exist_ok=True)
shutil.copy(f"{SRC}/ovizatri-icon-mono.svg", f"{d}/ovizatri-symbolic.svg")
print("icons written")
