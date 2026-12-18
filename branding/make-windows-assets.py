#!/usr/bin/env python3
# Windows-only branding: installer pictures, Start-menu tiles, jump-list and
# document icons. Generated from the approved v7 logo PNGs in branding/source/.
# Run from the repo root: python3 branding/make-windows-assets.py
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
from PIL import Image, ImageDraw

SRC = "branding/source"
OUT = "branding/ovizatri"
GREEN = (0, 106, 78)      # #006A4E, Bangladesh flag green
GREEN_DARK = (0, 70, 52)
SILVER = (226, 228, 231)


def load(name):
    return Image.open(f"{SRC}/{name}.png").convert("RGBA")


def fit(img, w, h):
    img = img.copy()
    img.thumbnail((w, h), Image.LANCZOS)
    return img


def gradient(w, h, top, bottom):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(h - 1, 1)
        d.line([(0, y), (w, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return im


def paste_center(bg, fg, cy=None):
    x = (bg.width - fg.width) // 2
    y = (bg.height - fg.height) // 2 if cy is None else cy - fg.height // 2
    bg.paste(fg, (x, y), fg)


icon = load("ovizatri-icon-512")
icon_mono = load("ovizatri-icon-mono-512")
logo_white = load("ovizatri-logo-mono-white-900")

# Installer welcome/finish picture (left side), 164 x 314.
wm = gradient(164, 314, GREEN, GREEN_DARK)
paste_center(wm, fit(logo_white, 140, 200), cy=140)
wm.save(f"{OUT}/wizWatermark.bmp")

# Installer header picture (top right of the other pages), 150 x 57.
hd = Image.new("RGB", (150, 57), (255, 255, 255))
small = fit(icon, 49, 49)
hd.paste(small, (150 - small.width - 6, 4), small)
hd.save(f"{OUT}/wizHeader.bmp")
hd.transpose(Image.FLIP_LEFT_RIGHT).save(f"{OUT}/wizHeaderRTL.bmp")

# Start-menu tiles (transparent, the manifest gives the colour).
for name, base, size in (("VisualElements_150", icon, 150), ("VisualElements_70", icon, 70),
                         ("PrivateBrowsing_150", icon_mono, 270),
                         ("PrivateBrowsing_70", icon_mono, 126)):
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    paste_center(canvas, fit(base, int(size * 0.62), int(size * 0.62)))
    canvas.save(f"{OUT}/{name}.png", optimize=True)

# Jump-list and file icons.
icon16 = load("ovizatri-icon-tiny-16")
icon32 = load("ovizatri-icon-small-32")
for name in ("newtab", "newwindow"):
    icon32.save(f"{OUT}/{name}.ico", sizes=[(16, 16), (32, 32)], append_images=[icon16])
fit(icon_mono, 32, 32).save(f"{OUT}/pbmode.ico", sizes=[(16, 16), (32, 32)])

# Document icon: the app icon on a white page with a folded corner.
def document(size):
    page = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(page)
    m = size // 8
    fold = size // 4
    pts = [(m, 0), (size - m - fold, 0), (size - m, fold), (size - m, size - 1), (m, size - 1)]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(150, 150, 150, 255))
    d.polygon([(size - m - fold, 0), (size - m - fold, fold), (size - m, fold)],
              fill=SILVER + (255,), outline=(150, 150, 150, 255))
    paste_center(page, fit(icon, int(size * 0.55), int(size * 0.55)), cy=int(size * 0.6))
    return page


doc = document(256)
doc.save(f"{OUT}/document.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
doc.save(f"{OUT}/document_pdf.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

for name, logo in (("firefox", "VisualElements"), ("private_browsing", "PrivateBrowsing")):
    with open(f"{OUT}/{name}.VisualElementsManifest.xml", "w") as f:
        f.write(f"""<!-- This Source Code Form is subject to the terms of the Mozilla Public
   - License, v. 2.0. If a copy of the MPL was not distributed with this
   - file, You can obtain one at http://mozilla.org/MPL/2.0/. -->
<Application xmlns:xsi='http://www.w3.org/2001/XMLSchema-instance'>
  <VisualElements
      ShowNameOnSquare150x150Logo='on'
      Square150x150Logo='browser\\VisualElements\\{logo}_150.png'
      Square70x70Logo='browser\\VisualElements\\{logo}_70.png'
      ForegroundText='light'
      BackgroundColor='#006a4e'/>
</Application>
""")
print("windows assets written")
