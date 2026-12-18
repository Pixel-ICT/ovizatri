#!/usr/bin/env python3
"""Ovizatri daily illustrations: flat 1971 scenes in the logo's colours.

Original artwork for the Ovizatri project (MPL 2.0 like the rest of the code,
artwork may also be used under CC BY 4.0). Each scene is a 600x400 SVG.
usage: gen.py OUTDIR
"""
import math, os, random, sys

GREEN = "#006A4E"
DGREEN = "#0b4a37"
RED = "#F42A41"
INK = "#13251f"
CREAM = "#f6efe2"

W, H = 600, 400


def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'
            f'<defs>{defs}</defs>{body}</svg>\n')


def sky(id_, top, bottom, mid=None):
    stops = f'<stop offset="0" stop-color="{top}"/>'
    if mid:
        stops += f'<stop offset="0.6" stop-color="{mid}"/>'
    stops += f'<stop offset="1" stop-color="{bottom}"/>'
    return (f'<linearGradient id="{id_}" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>',
            f'<rect width="{W}" height="{H}" fill="url(#{id_})"/>')


def sun(cx, cy, r, color=RED):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'


def birds(pts, color=INK):
    out = []
    for x, y, s in pts:
        out.append(f'<path d="M{x} {y} q{4*s} {-4*s} {8*s} 0 q{4*s} {-4*s} {8*s} 0" '
                   f'fill="none" stroke="{color}" stroke-width="{1.2+s*0.6:.1f}" stroke-linecap="round"/>')
    return "".join(out)


def treeline(y, color, seed, amp=14, step=26):
    rnd = random.Random(seed)
    d = f"M0 {H} L0 {y}"
    x = 0
    while x < W:
        x2 = x + step + rnd.randint(-6, 8)
        top = y - rnd.randint(4, amp)
        d += f" Q{(x + x2) / 2:.0f} {top - 10} {x2} {y - rnd.randint(0, 6)}"
        x = x2
    d += f" L{W} {H} Z"
    return f'<path d="{d}" fill="{color}"/>'


def palm(x, y, h, color=DGREEN, lean=0):
    tx, ty = x + lean, y - h
    out = [f'<path d="M{x} {y} Q{x + lean * 0.3} {y - h / 2} {tx} {ty}" stroke="{color}" '
           f'stroke-width="{max(3, h / 22):.1f}" fill="none" stroke-linecap="round"/>']
    for ang, ln in ((200, 34), (225, 30), (160, 30), (330, 34), (305, 30), (20, 30), (270, 24)):
        a = math.radians(ang)
        ex, ey = tx + math.cos(a) * ln * h / 80, ty + math.sin(a) * ln * h / 80 + 10 * h / 80
        cx, cy = tx + math.cos(a) * ln * h / 160, ty - 8 * h / 80
        out.append(f'<path d="M{tx} {ty} Q{cx:.0f} {cy:.0f} {ex:.0f} {ey:.0f}" stroke="{color}" '
                   f'stroke-width="{max(2.5, h / 26):.1f}" fill="none" stroke-linecap="round"/>')
    return "".join(out)


def hut(x, y, w, color=INK, roof=DGREEN):
    h = w * 0.55
    return (f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{color}"/>'
            f'<path d="M{x - w * 0.18} {y - h + 2} L{x + w / 2} {y - h - w * 0.45} L{x + w * 1.18} {y - h + 2} Z" fill="{roof}"/>'
            f'<rect x="{x + w * 0.4}" y="{y - h * 0.62}" width="{w * 0.2}" height="{h * 0.62}" fill="#c98a3a" opacity="0.9"/>')


def person(x, y, s=1.0, rifle=False, flag=False, sari=False, walking=False, color=INK, arm_up=False):
    """Standing figure, feet at (x, y), about 60*s tall."""
    hr = 6 * s
    out = [f'<circle cx="{x}" cy="{y - 54 * s}" r="{hr}" fill="{color}"/>']
    if sari:
        out.append(f'<path d="M{x - 7 * s} {y - 46 * s} h{14 * s} l{6 * s} {46 * s} h{-26 * s} z" fill="{color}"/>')
        out.append(f'<path d="M{x - 7 * s} {y - 46 * s} q{-4 * s} {14 * s} {2 * s} {20 * s}" stroke="{RED}" stroke-width="{2.4 * s:.1f}" fill="none"/>')
    else:
        out.append(f'<path d="M{x - 7 * s} {y - 46 * s} h{14 * s} l{2 * s} {24 * s} h{-18 * s} z" fill="{color}"/>')
        if walking:
            out.append(f'<path d="M{x - 6 * s} {y - 23 * s} L{x - 13 * s} {y} M{x + 5 * s} {y - 23 * s} L{x + 12 * s} {y}" '
                       f'stroke="{color}" stroke-width="{5 * s:.1f}" stroke-linecap="round"/>')
        else:
            out.append(f'<path d="M{x - 4 * s} {y - 23 * s} L{x - 5 * s} {y} M{x + 4 * s} {y - 23 * s} L{x + 5 * s} {y}" '
                       f'stroke="{color}" stroke-width="{5 * s:.1f}" stroke-linecap="round"/>')
    if rifle:
        out.append(f'<path d="M{x + 3 * s} {y - 30 * s} L{x + 15 * s} {y - 68 * s}" stroke="{color}" stroke-width="{2.6 * s:.1f}" stroke-linecap="round"/>')
        out.append(f'<path d="M{x + 5 * s} {y - 42 * s} L{x + 9 * s} {y - 30 * s}" stroke="{color}" stroke-width="{3 * s:.1f}" stroke-linecap="round"/>')
    if flag:
        px = x + 10 * s
        out.append(f'<path d="M{x + 6 * s} {y - 44 * s} L{px} {y - 60 * s}" stroke="{color}" stroke-width="{3.2 * s:.1f}" stroke-linecap="round"/>')
        out.append(f'<path d="M{px} {y + 2 * s} L{px} {y - 118 * s}" stroke="{color}" stroke-width="{2.6 * s:.1f}" stroke-linecap="round"/>')
        out.append(flag_shape(px, y - 118 * s, 52 * s))
    if arm_up:
        out.append(f'<path d="M{x - 6 * s} {y - 44 * s} L{x - 14 * s} {y - 66 * s}" stroke="{color}" stroke-width="{3.6 * s:.1f}" stroke-linecap="round"/>'
                   f'<circle cx="{x - 14.5 * s}" cy="{y - 68 * s}" r="{3.4 * s:.1f}" fill="{color}"/>')
    return "".join(out)


def flag_shape(x, y, w):
    h = w * 0.6
    return (f'<path d="M{x} {y} C{x + w * 0.3} {y - h * 0.15} {x + w * 0.65} {y + h * 0.15} {x + w} {y} '
            f'L{x + w} {y + h} C{x + w * 0.65} {y + h * 1.15} {x + w * 0.3} {y + h * 0.85} {x} {y + h} Z" fill="{GREEN}"/>'
            f'<circle cx="{x + w * 0.45}" cy="{y + h * 0.5}" r="{h * 0.3}" fill="{RED}"/>')


def water(y, top="#c9d3d6", bottom="#9fb0b5", gid="w"):
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient>',
            f'<rect y="{y}" width="{W}" height="{H - y}" fill="url(#{gid})"/>')


def ripples(lines, color="#e8eef0"):
    return "".join(f'<path d="M{x} {y} h{w}" stroke="{color}" stroke-width="2" stroke-linecap="round" opacity="0.8"/>'
                   for x, y, w in lines)


def reflection(cx, y, color=RED, op=0.55):
    out = []
    for i, w in enumerate((120, 84, 56, 34)):
        out.append(f'<rect x="{cx - w / 2}" y="{y + i * 14}" width="{w}" height="{5 - i * 0.5}" rx="2" fill="{color}" opacity="{op}"/>')
    return "".join(out)


def paddy(y, color, rows=5, seed=1):
    rnd = random.Random(seed)
    out = []
    for r in range(rows):
        yy = y + r * (H - y) / rows + 8
        x = rnd.randint(0, 20)
        while x < W:
            out.append(f'<path d="M{x} {yy:.0f} q2 -10 -3 -16 M{x} {yy:.0f} q1 -12 5 -18 M{x} {yy:.0f} q0 -9 0 -14" '
                       f'stroke="{color}" stroke-width="1.6" fill="none" stroke-linecap="round"/>')
            x += 18 + rnd.randint(0, 10)
    return "".join(out)


# ---------------------------------------------------------------- scenes

def s_boat():
    d1, b1 = sky("sk", CREAM, "#f9c3ab", "#fbd9c4")
    d2, b2 = water(258)
    boat = f'''<g transform="translate(40 252)">
    <path d="M10 82 C 80 96, 200 96, 290 82" stroke="#5d7178" stroke-width="5" fill="none" opacity="0.35" stroke-linecap="round"/>
    <path d="M-10 52 C 30 82, 250 82, 300 48 L 292 46 C 240 66, 40 66, 0 48 Z" fill="#163a2e"/>
    <path d="M0 48 C 40 66, 240 66, 292 46 L 286 40 C 236 56, 46 56, 8 42 Z" fill="#1f4d3d"/>
    <path d="M150 48 C 156 20, 214 18, 222 46 Z" fill="#2b5c49"/>
    {person(248, 40, 0.75)}
    <path d="M232 14 L 278 86" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
    {person(120, 44, 0.62, rifle=True)}
    {person(40, 44, 0.85, flag=True)}
    </g>'''
    body = (b1 + sun(440, 238, 92) + birds([(150, 92, 2), (196, 70, 1.5), (120, 120, 1.2)])
            + treeline(214, DGREEN, 3) + f'<path d="M0 246 C 60 236, 120 244, 200 240 C 300 236, 400 246, 600 238 L 600 262 L 0 262 Z" fill="{GREEN}"/>'
            + palm(72, 242, 76, lean=-6) + palm(540, 244, 66, lean=8)
            + b2 + reflection(440, 270) + ripples([(40, 300, 60), (120, 340, 40), (500, 340, 60), (60, 372, 90), (470, 300, 40)])
            + boat)
    return svg(body, d1 + d2), "Freedom fighters crossing a river at dawn"


def s_paddy_flag():
    d1, b1 = sky("sk", "#fdf3e4", "#fbd1b9")
    body = (b1 + sun(300, 210, 120) + birds([(90, 80, 2), (130, 60, 1.4), (480, 90, 1.8)])
            + treeline(232, DGREEN, 7, amp=18) + palm(110, 236, 90, lean=-8) + palm(500, 236, 74, lean=6)
            + f'<rect y="236" width="{W}" height="{H - 236}" fill="#d9b44a"/>'
            + f'<path d="M0 300 Q 300 278 600 300 L600 400 L0 400 Z" fill="#c9a03a"/>'
            + paddy(250, "#a8822a", rows=6, seed=4)
            + f'<path d="M0 318 Q 300 296 600 318 L600 330 Q300 308 0 330 Z" fill="#7a5a22"/>'
            + person(300, 318, 1.25, flag=True, walking=True))
    return svg(body, d1), "A flag bearer walks the ridge of a ripe paddy field"


def s_bridge():
    d1, b1 = sky("sk", "#e8eef0", "#f4d6c2")
    d2, b2 = water(270, "#b9c7cb", "#8fa3a9")
    bridge = (f'<path d="M40 250 Q 300 232 560 250" stroke="#5b3d1e" stroke-width="5" fill="none"/>'
              f'<path d="M40 222 Q 300 204 560 222" stroke="#5b3d1e" stroke-width="2.5" fill="none"/>')
    posts = "".join(f'<path d="M{x} {256 - abs(300 - x) * 0.02} L{x - 6} 330" stroke="#5b3d1e" stroke-width="3.5"/>' for x in range(70, 560, 70))
    fighters = "".join(person(x, 250 - 36 * ((x - 40) / 520) * (1 - (x - 40) / 520) - 2, 0.85, rifle=True, walking=True) for x in (170, 240, 310, 380))
    body = (b1 + sun(470, 150, 46) + treeline(262, DGREEN, 11, amp=12) + b2 + posts + bridge + fighters
            + palm(30, 268, 96, lean=10) + ripples([(60, 330, 50), (300, 350, 70), (480, 320, 40), (200, 380, 90)]))
    return svg(body, d1 + d2), "Mukti Bahini fighters crossing a bamboo bridge"


def s_radio():
    # night, a family by lantern listening to the radio
    d1, b1 = sky("sk", "#132b33", "#2c4a4f")
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f6efe2" opacity="0.8"/>' for x, y, r in
                    ((60, 40, 1.4), (140, 80, 1.1), (220, 30, 1.6), (380, 60, 1.2), (470, 30, 1.5), (540, 90, 1.1), (300, 100, 1)))
    moon = f'<circle cx="500" cy="70" r="26" fill="#f6efe2"/><circle cx="511" cy="62" r="24" fill="#132b33"/>'
    house = (f'<path d="M90 330 L90 200 L300 200 L300 330 Z" fill="#1d3a33"/>'
             f'<path d="M60 206 L195 120 L330 206 Z" fill="{DGREEN}"/>'
             f'<rect x="150" y="235" width="90" height="95" fill="#f0b45a"/>'
             f'<rect x="150" y="235" width="90" height="95" fill="url(#glow)"/>')
    glow = ('<radialGradient id="glow" cx="0.5" cy="0.55" r="0.6"><stop offset="0" stop-color="#ffe2a0"/>'
            '<stop offset="1" stop-color="#d98b2b"/></radialGradient>')
    inside = (f'<rect x="183" y="290" width="26" height="16" rx="2" fill="{INK}"/><circle cx="191" cy="298" r="4" fill="#5b3d1e"/>'
              f'<path d="M205 290 L214 270" stroke="{INK}" stroke-width="1.5"/>'
              f'<circle cx="166" cy="276" r="7" fill="{INK}"/><path d="M158 284 h16 l4 46 h-24 z" fill="{INK}"/>'
              f'<circle cx="226" cy="280" r="6" fill="{INK}"/><path d="M219 288 h14 l3 42 h-20 z" fill="{INK}"/>')
    ground = f'<rect y="330" width="{W}" height="70" fill="#0e211c"/>'
    trees = treeline(300, "#0a1d18", 21, amp=26, step=34)
    waves = "".join(f'<path d="M{250 + i * 12} {240 - i * 10} q12 -12 24 0" stroke="#ffe2a0" stroke-width="2" fill="none" opacity="{0.7 - i * 0.15}"/>' for i in range(4))
    body = b1 + stars + moon + trees + ground + house + inside + waves + palm(400, 332, 120, color="#0a1d18", lean=6)
    return svg(body, d1 + glow), "Listening to Swadhin Bangla Betar Kendra by lantern light"


def s_minar():
    d1, b1 = sky("sk", "#fdf3e4", "#f7c9b0")
    # Shaheed Minar style silhouette: four columns bowing + centre frame, red sun behind
    m = INK
    minar = (f'<path d="M260 300 L260 170 L340 170 L340 300" stroke="{m}" stroke-width="10" fill="none"/>'
             f'<path d="M270 170 L270 150 Q300 130 330 150 L330 170" stroke="{m}" stroke-width="8" fill="none"/>'
             f'<path d="M268 186 h64 M268 210 h64 M268 234 h64" stroke="{m}" stroke-width="3"/>'
             f'<path d="M210 300 L210 200 L245 200 L245 300 M355 300 L355 200 L390 200 L390 300" stroke="{m}" stroke-width="7" fill="none"/>'
             f'<path d="M165 300 L165 225 L195 225 L195 300 M405 300 L405 225 L435 225 L435 300" stroke="{m}" stroke-width="6" fill="none"/>'
             f'<rect x="130" y="300" width="340" height="14" fill="{m}"/><rect x="110" y="314" width="380" height="10" fill="{m}"/>')
    flowers = "".join(f'<circle cx="{x}" cy="{332 + (x % 3) * 3}" r="{5 + (x % 4)}" fill="{RED if x % 2 else "#f7a541"}"/>' for x in range(150, 460, 14))
    body = (b1 + sun(300, 210, 70) + birds([(120, 90, 1.6), (470, 70, 1.8), (510, 100, 1.2)])
            + f'<rect y="324" width="{W}" height="76" fill="{GREEN}"/>' + minar + flowers
            + palm(60, 326, 110, lean=-8) + palm(545, 326, 92, lean=6))
    return svg(body, d1), "Flowers at the Shaheed Minar"


def s_victory():
    d1, b1 = sky("sk", "#e9f3ee", "#fbe2cf")
    crowd = []
    rnd = random.Random(16)
    for i, x in enumerate(range(20, 600, 34)):
        s = 0.9 + rnd.random() * 0.35
        crowd.append(person(x, 380, s, flag=(i % 4 == 1), arm_up=(i % 4 == 3), sari=(i % 5 == 2)))
    confetti = "".join(f'<rect x="{rnd.randint(0, 600)}" y="{rnd.randint(20, 220)}" width="6" height="3" rx="1" '
                       f'transform="rotate({rnd.randint(0, 90)} 0 0)" fill="{RED if k % 2 else GREEN}" opacity="0.7"/>' for k in range(40))
    body = (b1 + sun(300, 160, 80) + confetti + treeline(300, "#a7c6b5", 5, amp=20)
            + f'<rect y="320" width="{W}" height="80" fill="#cfe0d6"/>' + "".join(crowd))
    return svg(body, d1), "Victory: 16 December 1971"


def s_padma():
    d1, b1 = sky("sk", "#fef6ea", "#fbd3bd")
    d2, b2 = water(230, "#d9e1e2", "#a9bcc0")
    sail = (f'<g transform="translate(120 250)"><path d="M0 40 C 40 58, 120 58, 160 38 L150 34 C 110 48, 40 48, 8 34 Z" fill="#163a2e"/>'
            f'<path d="M70 36 L70 -90" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M72 -86 Q 128 -30 76 30 Z" fill="#c95b3c"/><path d="M68 -80 Q 20 -30 66 28 Z" fill="#e8c27a"/>'
            f'{person(130, 38, 0.55)}</g>')
    net = (f'<g transform="translate(400 300)"><path d="M0 30 C 30 42, 90 42, 120 28 L114 24 C 84 34, 30 34, 6 24 Z" fill="#163a2e"/>'
           f'{person(60, 26, 0.6, arm_up=True)}<path d="M46 -14 Q 10 -40 -30 10 M46 -14 Q 30 -50 -10 -30" stroke="{INK}" stroke-width="1" fill="none" opacity="0.6"/></g>')
    body = (b1 + sun(470, 170, 56) + birds([(260, 90, 1.4), (300, 70, 1.8), (330, 100, 1.2)])
            + f'<path d="M0 226 Q 150 214 300 222 T 600 220 L600 236 L0 236 Z" fill="{GREEN}"/>' + b2
            + reflection(470, 244, op=0.4) + sail + net + ripples([(30, 320, 60), (260, 350, 80), (500, 380, 60), (300, 280, 40)]))
    return svg(body, d1 + d2), "Boats on the Padma"


def s_mother():
    d1, b1 = sky("sk", "#fdf0e0", "#f4c6ad")
    hut1 = hut(330, 310, 150)
    body = (b1 + sun(150, 200, 64) + treeline(268, DGREEN, 9, amp=20) + f'<rect y="300" width="{W}" height="100" fill="#cdb38a"/>'
            + f'<path d="M0 330 Q 200 316 600 336 L600 400 L0 400 Z" fill="#b99a6c"/>'
            + hut1 + person(318, 312, 1.15, sari=True) + palm(520, 304, 120, lean=8)
            + f'<path d="M60 360 Q 200 340 300 318" stroke="#9a7c50" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.7"/>'
            + birds([(220, 100, 1.6), (260, 80, 1.2)]))
    return svg(body, d1), "A mother waits at the door for her son to come home"


def s_gull():
    d1, b1 = sky("sk", "#eef3f4", "#f8dcc8")
    body = (b1 + sun(420, 120, 40, color="#f7b267") + treeline(250, "#4f7f6a", 31, amp=10)
            + f'<rect y="250" width="{W}" height="150" fill="#e2c35a"/>' + paddy(256, "#b98f2c", rows=7, seed=9)
            + palm(90, 252, 70, color="#4f7f6a", lean=-5)
            + f'<g transform="translate(250 150)"><path d="M0 0 Q 40 -40 80 -6 Q 120 -40 160 0 Q 120 -22 80 6 Q 40 -22 0 0 Z" fill="#f6efe2" stroke="{INK}" stroke-width="2"/>'
              f'<circle cx="80" cy="2" r="7" fill="#f6efe2" stroke="{INK}" stroke-width="2"/><path d="M86 2 l10 3 l-10 2" fill="#f7a541"/></g>'
            + birds([(100, 90, 1.4), (140, 110, 1.1)]))
    return svg(body, d1), "A river gull over the golden paddy (after Jibanananda Das)"


def s_march():
    d1, b1 = sky("sk", "#fdf3e4", "#f6c0a6")
    rnd = random.Random(26)
    marchers = "".join(person(x, 330 + (i % 2) * 6, 0.95 + (i % 3) * 0.08, rifle=(i % 3 == 0), flag=(i == 3),
                              walking=True, arm_up=(i % 3 == 2)) for i, x in enumerate(range(70, 560, 62)))
    body = (b1 + sun(300, 330, 150) + f'<rect y="320" width="{W}" height="80" fill="{DGREEN}"/>'
            + f'<path d="M0 340 Q 300 326 600 340 L600 400 L0 400 Z" fill="{GREEN}"/>' + marchers
            + birds([(80, 80, 2), (120, 60, 1.5), (500, 70, 1.7)]))
    return svg(body, d1), "Marching towards the dawn"


SCENES = [s_boat, s_paddy_flag, s_bridge, s_radio, s_minar, s_padma, s_march, s_mother, s_gull, s_victory]


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    meta = []
    for i, fn in enumerate(SCENES, 1):
        s, caption = fn()
        name = f"{i:02d}-{fn.__name__[2:].replace('_', '-')}.svg"
        open(os.path.join(out, name), "w").write(s)
        meta.append({"file": name, "caption": caption, "credit": "Illustration: Ovizatri"})
    import json
    json.dump(meta, open(os.path.join(out, "pictures.json"), "w"), ensure_ascii=False, indent=1)
    print(len(meta), "scenes")


if __name__ == "__main__":
    main()
