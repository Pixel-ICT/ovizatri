#!/usr/bin/env python3
# Ovizatri's own mouse pointers: draws the five pointer sets (arrow, link
# hand, text) as SVG and renders the PNGs that scripts/ovizatri-ui.py builds
# into the browser. Run it after changing a design; needs cairosvg.
#
# usage: ui/cursors/gen.py   (writes ui/cursors/<set>/*.svg and *.png)
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
import os
import cairosvg
OUT=os.path.dirname(os.path.abspath(__file__))
G="#006A4E"; R="#F42A41"; W="#FFFFFF"; K="#1B1B1D"; CREAM="#F7F2E8"; SD="#0B3D2E"
ARROW="M3,2 L3,24.5 L8.6,19.3 L12.3,27.8 L16,26.2 L12.4,17.9 L19.8,17.9 Z"
HAND=[ # (x,y,w,h,rx) union shapes, index finger up
 (9.5,2,4.6,17,2.3),(14,10.5,4,9,2),(17.8,11.5,4,9,2),(21.5,13,3.8,8.5,1.9),
 (9.5,14.5,15.8,14,3.5)]
THUMB='<path d="M10.5,23 L5.6,17.6 Q4.2,15.8 5.9,14.8 Q7.4,14 8.7,15.6 L11.5,18.5 Z"/>'
def svg(body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><defs>{defs}</defs>{body}</svg>'
def hand_shapes():
    s="".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>' for x,y,w,h,r in HAND)
    return s+THUMB
def hand(fill, outline, extra="", seam=None, defs=""):
    sh=hand_shapes()
    body=(f'<g fill="{outline}" stroke="{outline}" stroke-width="3" stroke-linejoin="round">{sh}</g>'
          f'<g fill="{fill}">{sh}</g>')
    if seam:
        body+=f'<g stroke="{seam}" stroke-width="0.8" stroke-linecap="round"><path d="M14.1,12 V18.5 M17.9,13 V19 M21.6,14.5 V19.5"/></g>'
    return svg(body+extra, defs)
def arrow(fill, outline, extra="", defs="", sw=1.6):
    return svg(f'<path d="{ARROW}" fill="{fill}" stroke="{outline}" stroke-width="{sw}" stroke-linejoin="round"/>'+extra, defs)
def ibeam(color, outline, extra="", path="M12.5,4.5 Q16,4.5 16,7 V25 Q16,27.5 12.5,27.5 M19.5,4.5 Q16,4.5 16,7 M19.5,27.5 Q16,27.5 16,25"):
    return svg(f'<path d="{path}" fill="none" stroke="{outline}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
               f'<path d="{path}" fill="none" stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'+extra)
silver='<linearGradient id="s" x1="0" y1="0" x2="0.6" y2="1"><stop offset="0" stop-color="#F4F5F7"/><stop offset="0.55" stop-color="#C9CDD3"/><stop offset="1" stop-color="#9EA4AC"/></linearGradient>'
# flag pennant pointer (hotspot = top of pole 3,2)
FLAGPTR=('<path d="M3.2,2.5 V29" stroke="{o}" stroke-width="4.2" stroke-linecap="round"/>'
 '<path d="M4,3.5 Q10,1.6 15,4 T26,4.6 V16.4 Q21,14.6 15,16.4 T4,16.2 Z" fill="{g}" stroke="{o}" stroke-width="1.6" stroke-linejoin="round"/>'
 '<circle cx="13.2" cy="10" r="3.6" fill="{r}"/>'
 '<path d="M3.2,2.5 V29" stroke="{p}" stroke-width="1.8" stroke-linecap="round"/>')
concepts=[
 ("1-lal-sobuj","Lal-Sobuj (Joy Bangla flag)",{
   "arrow":arrow(G,W,f'<circle cx="7.6" cy="14.6" r="2.8" fill="{R}"/>'),
   "hand":hand(G,W,f'<circle cx="17.4" cy="22.6" r="3.3" fill="{R}"/>'),
   "text":ibeam(G,W,f'<circle cx="16" cy="16" r="2.3" fill="{R}" stroke="{W}" stroke-width="0.8"/>')}),
 ("2-shaheed-minar","Shaheed Minar (1952)",{
   "arrow":arrow(K,W,f'<circle cx="7.9" cy="15" r="3.7" fill="{R}"/><g stroke="{K}" stroke-width="0.9"><path d="M6.3,12.4 V19 M7.9,11.8 V19 M9.5,12.4 V19"/></g>'),
   "hand":hand(K,W,f'<circle cx="17.4" cy="22.4" r="3.8" fill="{R}"/><g stroke="{K}" stroke-width="1"><path d="M15.6,20 V26.5 M17.4,19.2 V26.5 M19.2,20 V26.5"/></g>'),
   "text":ibeam(K,W,f'<circle cx="16" cy="9" r="0" />',path="M16,27.5 V9.5 L20.5,5 M12.5,27.5 H19.5")
     .replace('</svg>',f'<circle cx="19.6" cy="16.5" r="2.6" fill="{R}" stroke="{W}" stroke-width="0.8"/></svg>')}),
 ("3-matra","Matra (Bengali letters, 1952)",{
   "arrow":arrow(R,W,f'<path d="M3,2 L3,24.5 L8.6,19.3 L12.3,27.8 L16,26.2 L12.4,17.9 L19.8,17.9 Z" fill="none" stroke="{K}" stroke-width="0.6" stroke-linejoin="round"/>',sw=2),
   "hand":hand(R,W,f'<g fill="none" stroke="{K}" stroke-width="0.5"></g>',seam="#B5162A"),
   "text":ibeam(R,W,path="M8,5 H24 M16,5 V27.5 M13,27.5 H19")}),
 ("4-pataka","Pataka (flag bearer / 7 March)",{
   "arrow":svg(FLAGPTR.format(o=W,g=G,r=R,p=K)),
   "hand":hand(CREAM,K,f'<rect x="9.2" y="25.6" width="16.4" height="4.4" rx="1" fill="{G}" stroke="{K}" stroke-width="1"/><circle cx="17.4" cy="27.8" r="1.4" fill="{R}"/>',seam="#8A7F6C"),
   "text":ibeam(K,W,f'<path d="M16.8,5.2 L23.5,7.6 L16.8,10 Z" fill="{G}" stroke="{W}" stroke-width="0.8" stroke-linejoin="round"/><circle cx="19" cy="7.6" r="1.1" fill="{R}"/>',
                path="M16,5 V27.5 M12.5,27.5 H19.5")}),
 ("5-rupali","Rupali (silver, everyday default)",{
   "arrow":arrow("url(#s)",SD,f'<circle cx="6.2" cy="10.2" r="1.9" fill="{R}"/>',defs=silver,sw=1.4),
   "hand":hand("url(#s)",SD,f'<circle cx="11.8" cy="5.2" r="1.5" fill="{R}"/>',seam="#7B828B",defs=silver),
   "text":ibeam(SD,W,f'<circle cx="16" cy="16" r="1.9" fill="{R}" stroke="{W}" stroke-width="0.7"/>')}),
]
# Click point of each pointer on the 32x32 grid (scripts/ovizatri-ui.py
# reads it back from data-hotspot).
HOT={"arrow":"3,2","hand":"11,2","text":"16,16"}
for d,name,files in concepts:
    d=d.split("-",1)[1]  # folder = set name used by the ovizatri.cursor.theme pref
    os.makedirs(f"{OUT}/{d}",exist_ok=True)
    for k,v in files.items():
        hs=HOT[k]
        v=v.replace('<svg ',f'<svg data-hotspot="{hs}" ',1)
        open(f"{OUT}/{d}/{k}.svg","w").write(v)
        # 48 px for normal screens, 128 px for big pointers / HiDPI.
        for px in (48,128):
            cairosvg.svg2png(bytestring=v.encode(),write_to=f"{OUT}/{d}/{k}-{px}.png",output_width=px,output_height=px)
