"""Builds every SVG the profile README uses.

    pip install fonttools && python art/build.py

Edit the words in COPY, or a scene function, then re-run. Each strip comes out
wide (desktop) and narrow (phones); the two above ground also come in day and night.
"""
import math
import os

from pix import BODY, CELL, DISPLAY, Layer, Scene, mix, wrap

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
WIDE, NARROW = 212, 106
CREAM = "#fff1d0"

NAME = "Emmett Sewell"
LINES = [
    "Full-stack developer at MAKE Projects",
    "Systems Engineering student at Simon Fraser University",
    "Vancouver, BC",
]
COPY = {
    "navis": ("NAVIS", "The internal project management platform at MAKE Projects. I'm the sole developer and own the stack."),
    "blarkov": ("Blarkov", "A top-down extraction shooter for Android. Loot the map and reach an extract, or lose what you carried in."),
    "local-ai": ("local-ai", "A lab for AI agents on one 12 GB graphics card. Agents are cards, VRAM is mana, 12 GB is the hand limit."),
    "uav": ("Autonomous UAV", "A drone that finds a person on camera and keeps its distance, dodging walls with LIDAR. Built by five of us at SFU."),
    "powerplay": ("PowerPlay", "A game where you coach an NHL power play. In progress, in TypeScript with a Python data pipeline."),
    "home": ("Your-life + Personal AI", "One tracks my budget, and my meals from photos. The other is a local-first assistant for voice, tasks and code."),
}
EARTH = ["#6b4038", "#5c3638", "#4e2f3a", "#42293c", "#37243d", "#2d203c", "#241b38", "#1b1631"]
PIPE, PIPE_HI, PULSE = "#8fa3ad", "#c9d8dc", "#ffcf4a"


# ---------------------------------------------------------------- above ground

SKIES = {
    "night": dict(
        sky=["#141238", "#1d1a4f", "#2b2368", "#44307e", "#6b3f8c", "#a0528d", "#d9728a"],
        ink=CREAM, soft="#d3c9f2", far="#4b3b86", near="#2c2562", snow="#c3bdf0",
        tree="#17193d", water="#231f57", glint="#d9728a", road="#23213f", kerb="#4d4870",
        bldg=["#1b1a45", "#232055", "#171638"], win=["#ffd166", "#ff9f68", "#8be0ee"], lit=.42,
        metal="#8d86c9", steel="#ff8a4c", white="#e9e4ff"),
    "day": dict(
        sky=["#7cc8ee", "#90d2f0", "#a5dcf1", "#bce6f1", "#d2eeee", "#e6f4e6", "#f8f3d6"],
        ink="#14284f", soft="#1f3d68", far="#8fb4d6", near="#4f7fae", snow="#ffffff",
        tree="#2f6b57", water="#3f8fb8", glint="#d9f4f5", road="#56607a", kerb="#c9cfd4",
        bldg=["#6d93b5", "#8fb0c6", "#557ea4"], win=["#dff3f7", "#bfe3ee", "#3f6990"], lit=.6,
        metal="#5d6f8c", steel="#ee6a2c", white="#ffffff"),
}
TRUCK = """
.....wwwwwwwwwwwwwwwwww.....
.....wwwwwwwwwwwwwwwwww.....
.....wwwwwwwwwwwwwwwwwwccc..
.....wwoooooooooooowwwwcggc.
.....wwwwwwwwwwwwwwwwwwcgggc
.....wwoooooooowwwwwwwwccccc
.....wwwwwwwwwwwwwwwwwwccccl
.....wwwwwwwwwwwwwwwwwwccccc
.....ddkkkddddddddddddddkkkd
......kkhkk...........kkhkk.
.......kkk.............kkk..
"""
PLANE = """
.r................
.rr......wwwwwww..
.rrr......k..k....
.rrrrrrrrrrggrr..k
wwwwrrrrrrrrrrrrrk
.....rrrrrrrrrrr.k
.......k.....k...k
....wwwwwwwwwwwww.
.....wwwwwwwwwww..
"""


def ridge(rnd, w, peaks, rough):
    """Mountain heights per column from (x, height) peaks, plus a little jitter."""
    out, j = [], 0
    for x in range(w):
        h = max(ph - abs(x - px) * s for px, ph, s in peaks)
        j = max(-rough, min(rough, j + rnd.choice([-1, 0, 0, 1])))
        out.append(max(4, round(h + j)))
    return out


def hero(theme, wide):
    c = SKIES[theme]
    night = theme == "night"
    W, H = (WIDE, 116) if wide else (NARROW, 124)
    s = Scene(W, H, seed=8)
    rnd = s.rnd
    road = H - 15          # top of the road
    shore = road - 5       # waterline and foot of the city
    horizon = shore - 6

    # Sky: flat bands joined with half-tone rows
    n, band = len(c["sky"]), horizon / len(c["sky"])
    for i, col in enumerate(c["sky"]):
        y0 = round(i * band)
        s.raw(f'<path fill="{col}" d="M0 {y0}h{W}v{horizon + 2 - y0}H0z"/>')
        if i:
            for k in range(1, 4, 2):
                s.dither(y0 - k, col)
            s.dither(y0 + 1, c["sky"][i - 1])

    if night:
        for g in range(4):
            l = Layer()
            for _ in range(W // 9):
                sx, sy = rnd.randrange(W), rnd.randrange(round(horizon * .62))
                if sx > (148 if wide else W) or not 7 < sy < (48 if wide else 54):
                    l.p(sx, sy, rnd.choice([c["white"], c["snow"], "#9a8fe0"]))
            s.add(l, s.anim([(0, "opacity:1"), (50, "opacity:.25"), (100, "opacity:1")], 3 + g * 1.3, "steps(3)", -g) if g else "")
        moon = Layer()
        mx, my = (W - 26, 17) if wide else (69, 62)
        moon.disc(mx, my, 7.4 if wide else 5.4, "#ffe9b0")
        for dx, dy, r in ((-2, -2, 1.5), (3, 2, 1), (-1, 4, 1)):
            moon.disc(mx + dx, my + dy, r, "#ecc98c")
        s.add(moon)
        star = Layer()
        for i in range(9):
            star.p(i, i // 2, mix("#6b3f8c", "#ffffff", i / 8))
        k = s.anim([(0, "transform:translate(-20px,-12px);opacity:1"), (7, f"transform:translate({W}px,{W // 2 - 12}px);opacity:1"),
                    (7.1, "opacity:0"), (100, "opacity:0")], 13, "linear", 4)
        s.css.append(f".{k}{{opacity:0}}")
        s.add(star, k)
    else:
        sun = Layer()
        sx, sy = (W - 28, 18) if wide else (69, 62)
        sun.disc(sx, sy, 8.4 if wide else 5.4, "#ffd95e")
        sun.disc(sx - 1, sy - 1, 6 if wide else 3.5, "#ffe98f")
        s.add(sun)
        for y, x0, dur, big in ((5, .55, 95, 1), (30, .8, 70, 0), (40, .1, 120, 1)):
            cl = Layer()
            for bx, by, bw in ((3, 0, 8), (1, 1, 14), (0, 2, 20), (-3, 3, 25)) if big else ((2, 0, 6), (0, 1, 11), (-2, 2, 15)):
                cl.r(int(W * x0) + bx, y + by, bw, 1, "#ffffff")
            left, right = -int(W * x0) - 28, W - int(W * x0) + 5
            f = 100 * (right / (right - left))
            s.add(cl, s.anim([(0, "transform:translate(0px)"), (f, f"transform:translate({right}px)"),
                              (f + .001, f"transform:translate({left}px)"), (100, "transform:translate(0px)")], dur))

    # North Shore mountains, with the two Lions
    far = Layer()
    peaks = [(.08, 24, .5), (.27, 30, .55), (.45, 27, .5), (.66, 30, .6), (.88, 27, .5)]
    lions = [(.33, 39, 1.7), (.375, 36, 1.7)] if wide else [(.30, 36, 1.6), (.39, 33, 1.6)]
    hs = ridge(rnd, W, [(p * W, h, k * (1 if wide else 1.5)) for p, h, k in peaks] + [(p * W, h, k) for p, h, k in lions], 1)
    for x, h in enumerate(hs):
        far.r(x, horizon - h, 1, h, c["far"])
        cap = h - 21 + rnd.choice([0, 1, 2])
        if cap > 0:
            far.r(x, horizon - h, 1, min(cap, 13), c["snow"])
            if x % 3 == 0 and cap > 4:
                far.r(x, horizon - h + 3, 1, min(cap, 13) - 1, mix(c["snow"], c["far"], .45))
    s.add(far)
    near = Layer()
    hs = ridge(rnd, W, [(p * W, h, .33) for p, h in ((-.02, 17), (.2, 14), (.5, 17), (.78, 15), (1.02, 19))], 1)
    for x, h in enumerate(hs):
        near.r(x, horizon - h, 1, h, c["near"])
        if x % 2 and h > 9:
            near.r(x, horizon - h - 1, 1, 2, c["near"])
    s.add(near)

    # Floatplane, between the text and the peaks
    pl = Layer()
    pl.spr(0, 0, PLANE, dict(r="#e8503a", w=c["white"], g="#8be0ee", k=c["metal"]))
    py = 50 if wide else 58
    k = s.anim([(0, f"transform:translate(-20px,{py + 6}px)"), (38, f"transform:translate({W + 4}px,{py - 5}px)"),
                (100, f"transform:translate({W + 4}px,{py - 5}px)")], 34, f"steps({W})", 2)
    s.css.append(f".{k}{{transform:translate({W * .56:.0f}px,{py}px)}}")
    s.add(pl, k)

    # Burrard Inlet
    wat = Layer()
    wat.r(0, horizon, W, shore - horizon + 5, c["water"])
    s.add(wat)
    for g in range(3):
        gl = Layer()
        for _ in range(W // 7):
            gl.r(rnd.randrange(W), rnd.randrange(horizon + 1, shore + 4), rnd.randrange(2, 6), 1, c["glint"] if g else c["metal"])
        s.add(gl, s.move([(0, 0, 0), (50, 2 + g, 0), (100, 0, 0)], 4 + g, 3, -g))

    # Lions Gate Bridge
    br, deck = Layer(), horizon - 5
    t1, t2 = (17, 47) if wide else (6, 27)
    for x in range(0, t2 + (15 if wide else 8)):
        br.r(x, deck, 1, 2, c["metal"])
        if t1 <= x <= t2:
            m = (t1 + t2) / 2
            y = deck - 3 - round(14 * ((x - m) / (t2 - m)) ** 2)
        else:
            y = deck - 17 + round(abs(x - (t1 if x < t1 else t2)) * 1.15)
        if y < deck:
            br.p(x, y, c["metal"])
            if x % 3 == 0:
                br.r(x, y, 1, deck - y, mix(c["metal"], c["near"], .5))
    for t in (t1, t2):
        br.r(t - 1, deck - 19, 1, shore - deck + 19, "#3f8f78")
        br.r(t + 1, deck - 19, 1, shore - deck + 19, "#3f8f78")
        for yy in (deck - 18, deck - 11, deck - 5):
            br.p(t, yy, "#3f8f78")
    s.add(br)
    if night:
        lamps = Layer()
        for x in range(2, t2 + 8, 5):
            lamps.p(x, deck - 1, "#ffd166")
        s.add(lamps)

    # Downtown
    city, glow = Layer(), [Layer() for _ in range(4)]
    x = t2 + (15 if wide else 8)
    site = W - 58 if wide else W - 30       # leave room for the crane
    while x < site - 4:
        bw = rnd.randrange(7, 12)
        mid = (x - t2) / (site - t2)
        bh = round((16 + 20 * math.sin(math.pi * min(1, mid))) * rnd.uniform(.72, 1.1))
        bw = min(bw, site - 1 - x)
        col = rnd.choice(c["bldg"])
        city.r(x, shore - bh, bw, bh + 3, col)
        city.r(x + bw - 1, shore - bh, 1, bh + 3, mix(col, "#000000", .2))
        if rnd.random() < .4:
            city.r(x + bw // 2, shore - bh - 4, 1, 4, col)
        for wy in range(shore - bh + 2, shore - 1, 3):
            for wx in range(x + 1, x + bw - 2, 2):
                if rnd.random() < c["lit"]:
                    (rnd.choice(glow) if rnd.random() < .3 else city).p(wx, wy, rnd.choice(c["win"]))
        x += bw + rnd.choice([0, 0, 1])
    # Harbour Centre's lookout
    hx = t2 + (52 if wide else 24)
    city.r(hx - 3, shore - 33, 7, 36, c["bldg"][2])
    city.r(hx - 1, shore - 41, 3, 8, c["metal"])
    city.r(hx - 5, shore - 39, 11, 2, c["metal"])
    city.r(hx - 4, shore - 37, 9, 1, "#ffd166" if night else c["white"])
    city.r(hx, shore - 48, 1, 7, c["steel"])
    for wy in range(shore - 30, shore - 1, 2):
        city.r(hx - 2, wy, 5, 1, mix(c["bldg"][2], c["win"][2], .45))
    # Canada Place sails
    if wide:
        for i in range(5):
            for j in range(6):
                city.r(t2 + 17 + i * 6 + j // 2, shore - 1 - j, 6 - j, 1, c["white"] if j % 2 else mix(c["white"], c["metal"], .25))
    s.add(city)
    for g, l in enumerate(glow):
        s.add(l, s.anim([(0, "opacity:1"), (60, "opacity:0"), (75, "opacity:1")], 7 + 2.7 * g, "step-end", -3 * g))

    # Science World's dome
    if wide:
        dome, dl = Layer(), [Layer(), Layer()]
        dx, dy = W - 10, shore - 5
        for j in range(-8, 9):
            for i in range(-8, 9):
                if i * i + j * j <= 68:
                    dome.p(dx + i, dy + j, mix(c["metal"], c["white"], .35 if (i + j) % 4 and (i - j) % 4 else .85))
                    if (i + j) % 4 == 0 and (i - j) % 4 == 0:
                        dl[(i // 2 + j) % 2].p(dx + i, dy + j, "#ffd166" if night else "#ffffff")
        s.add(dome)
        s.add(dl[0], s.anim([(0, "opacity:1"), (50, "opacity:0")], 2, "step-end"))
        s.add(dl[1], s.anim([(0, "opacity:0"), (50, "opacity:1")], 2, "step-end"))

    crane(s, c, W - (34 if wide else 11), shore + 2, 36 if wide else 34, 20 if wide else 17)

    # Seawall, road and the first slice of earth
    gnd = Layer()
    for x in range(W):
        gnd.r(x, shore + 2, 1, 3, c["tree"])
        if rnd.random() < .3:
            gnd.r(x, shore, 2, 2, c["tree"])
    gnd.r(0, road, W, 1, c["kerb"])
    gnd.r(0, road + 1, W, 8, c["road"])
    for x in range(3, W, 12):
        gnd.r(x, road + 5, 5, 1, "#f2c14e")
    gnd.r(0, road + 9, W, 1, c["kerb"])
    s.add(gnd)

    # Moving truck
    tr = Layer()
    tr.spr(0, 0, TRUCK, dict(w="#f7ead0", o="#e8503a", c="#e8503a", g="#8be0ee", l="#ffe27a", d="#3a3550", k="#15132b", h="#9a93b8"))
    f = s.anim([(0, f"transform:translate(-42px,{road - 4}px)"), (100, f"transform:translate({W + 4}px,{road - 4}px)")], W / 11, f"steps({W + 46})")
    s.css.append(f".{f}{{transform:translate({W * .22:.0f}px,{road - 4}px)}}")
    beam = '<path fill="#ffe9a0" opacity=".28" d="M28 6h3v-1h4v-1h5v7h-5v-1h-4v-1h-3z"/>' if night else ""
    s.raw(f'<g class="{f}">{beam}{tr.svg()}</g>')

    e = Layer()
    for x in range(W):
        e.r(x, road + 10, 1, H - road - 10, EARTH[0])
        if rnd.random() < .5:
            e.r(x, road + 10, 1, rnd.randrange(1, 3), "#7f9a4e" if not night else "#3f5a4a")
    e.r(3, road + 9, 7, 2, c["kerb"])
    s.add(e)
    pipe(s, H, y0=road + 11)

    # The name lands like stacked blocks, once
    size = 100 if wide else 66
    x, y = (40, 98) if wide else (22, 96)
    for i, ch in enumerate(NAME):
        if ch != " ":
            k = s.anim([(0, "transform:translateY(-40px)"), (70, "transform:translateY(1px)"), (85, "transform:translateY(-1px)"), (100, "transform:translateY(0)")],
                       .55, "steps(8)", round(.1 + i * .07, 2), once=True)
            s.text(ch, x + 4, y + 4, size, mix(c["sky"][1], "#000000", .35) if night else c["white"], DISPLAY, k)
            s.text(ch, x, y, size, c["ink"], DISPLAY, k)
        x += DISPLAY.width(ch, size)
    if wide:
        for i, ln in enumerate(LINES):
            s.text(ln, 42, 132 + i * 27, 22 if not i else 19, c["ink"] if not i else c["soft"])
    else:
        yy = 126
        for i, ln in enumerate(LINES):
            for part in wrap(ln, 21, 375):
                s.text(part, 24, yy, 21, c["ink"] if not i else c["soft"])
                yy += 26
    return s


def crane(s, c, mast, base, tall, reach):
    """Tower crane that builds a five-storey block, floor by floor."""
    floors, fh, bw = 5, 4, 14 if reach > 18 else 12
    bx, top = mast - reach - bw // 2 + 2, base - tall
    dur = floors * 4
    # Structure first
    slab = Layer()
    slab.r(bx - 1, base - 1, bw + 2, 2, c["kerb"])
    s.add(slab)
    for i in range(floors):
        fl = Layer()
        y = base - 1 - (i + 1) * fh
        fl.r(bx, y, bw, fh, mix(c["steel"], c["white"], .12))
        fl.r(bx, y, bw, 1, mix(c["steel"], "#000000", .25))
        for wx in range(bx + 1, bx + bw - 1, 3):
            fl.r(wx, y + 2, 2, 1, "#ffe27a")
        at = (i + .62) / floors * 98
        k = s.anim([(0, "opacity:0"), (at, "opacity:1"), (98.5, "opacity:0")], dur, "step-end")
        s.add(fl, k)
    m = Layer()
    for y in range(top, base):
        m.p(mast - 1, y, c["steel"])
        m.p(mast + 1, y, c["steel"])
        m.p(mast + (y % 3 - 1), y, c["steel"])
    m.r(mast - reach - 5, top, reach + 14, 1, c["steel"])
    m.r(mast - reach - 3, top - 2, reach + 3, 1, c["steel"])
    for x in range(mast - reach - 4, mast, 2):
        m.p(x, top - 1, c["steel"])
    m.line(mast, top - 6, mast - reach + 3, top - 2, c["steel"])
    m.line(mast, top - 6, mast + 8, top, c["steel"])
    m.r(mast - 1, top - 6, 3, 6, c["steel"])
    m.r(mast + 5, top + 1, 4, 3, c["metal"])
    m.r(mast - 3, top + 1, 3, 3, c["white"])
    s.add(m)
    # Hook, cable and the floor it is carrying. The cable is long and clipped by its own mask of sky: stretch it instead.
    park, over = 0, (bx + bw // 2) - (mast - 6)
    trolley, cable, load = [], [], []
    for i in range(floors):
        a = lambda t: round((i + t) / floors * 98, 2)
        drop = base - 1 - (i + 1) * fh - (top + 1) - 2
        for t, x, d, on in ((0, park, 4, 1), (.3, over, 4, 1), (.6, over, drop, 1), (.63, over, drop, 0), (.8, over, 4, 0), (.97, park, 4, 0)):
            trolley.append((a(t), f"transform:translate({x}px)"))
            cable.append((a(t), f"transform:scaleY({d})"))
            load.append((a(t), f"transform:translateY({d}px);opacity:{on}"))
    for f, last in ((trolley, "transform:translate(0px)"), (cable, "transform:scaleY(4)"), (load, "transform:translateY(4px);opacity:0")):
        f.append((100, last))
    hx, hy = mast - 6, top + 1
    kt, kc, kl = (s.anim(f, dur, "steps(8)") for f in (trolley, cable, load))
    s.css.append(f".{kc}{{transform-origin:0 {hy}px;transform:scaleY(6)}}.{kl}{{transform:translateY(6px)}}")
    s.raw(f'<g class="{kt}"><path fill="{c["metal"]}" d="M{hx - 1} {hy}h3v1h-3z"/><path class="{kc}" fill="{c["metal"]}" d="M{hx} {hy}h1v1h-1z"/>'
          f'<g class="{kl}"><path fill="{c["steel"]}" d="M{hx - bw // 2} {hy + 2}h{bw}v3h-{bw}z"/><path fill="{c["metal"]}" d="M{hx - 3} {hy + 1}h7v1h-7zM{hx} {hy}h1v1h-1z"/></g></g>')


# ---------------------------------------------------------------- underground

def pipe(s, y1, y0=0, branch=None, right=14):
    """The line that feeds every room. Light runs down it for ever, so strips never need to sync."""
    l = Layer()
    l.r(5, y0, 1, y1 - y0, mix(PIPE, "#000000", .35))
    l.r(6, y0, 1, y1 - y0, PIPE)
    l.r(7, y0, 1, y1 - y0, PIPE_HI)
    for y in range(y0 + 6, y1 - 1, 22):
        l.r(4, y, 5, 2, PIPE)
    if branch:
        l.r(8, branch, right - 8, 1, PIPE_HI)
        l.r(8, branch + 1, right - 8, 1, PIPE)
        l.r(4, branch - 1, 5, 4, PIPE)
    s.add(l)
    k = s.anim([(0, "stroke-dashoffset:22"), (100, "stroke-dashoffset:0")], 2.2, "steps(22)")
    s.raw(f'<path class="{k}" d="M6.5 {y0}V{y1}" stroke="{PULSE}" stroke-dasharray="3 19"/>')
    if branch:
        s.raw(f'<path class="{k}" d="M8 {branch + .5}H{right}" stroke="{PULSE}" stroke-dasharray="3 19"/>')


def earth(s, depth):
    """Soil for strip number `depth`, fading into the next one."""
    a, b = EARTH[depth], EARTH[depth + 1]
    s.raw(f'<path fill="{a}" d="M0 0h{s.w}v{s.h}H0z"/>')
    h = s.h
    s.raw(f'<path fill="{b}" d="M0 {h - 2}h{s.w}v2H0z"/>')
    for y in (h - 3, h - 4, h - 6):
        s.dither(y, b)
    l, r = Layer(), s.rnd
    for _ in range(s.w * s.h // 160):
        x, y = r.randrange(s.w), r.randrange(1, h - 6)
        w = r.randrange(2, 6)
        l.r(x, y, w, 2, mix(a, r.choice(["#000000", "#ffb58a"]), .13))
        l.r(x + 1, y + 2, max(1, w - 2), 1, mix(a, "#000000", .13))
    s.add(l)


def room(key, depth, wide, wall, art, art_left=False):
    """A dug-out room: 92x38 cells of art on one side, the project on the other."""
    title, words = COPY[key]
    aw, ah = 92, 38
    tw = 346 if wide else 356
    size, lead = (19, 25) if wide else (20.5, 27)
    lines = wrap(words, size, tw)
    big = min(50, 50 * (tw - 12) / DISPLAY.width(title, 50))
    if wide:
        W, H = WIDE, 48
    else:
        W, H = NARROW, 64 + math.ceil((len(lines) * lead) / CELL)
    s = Scene(W, H, seed=depth * 7 + 3)
    earth(s, depth)
    x0, y0, x1, y1 = (12, 3, W - 4, H - 5) if wide else (10, 3, W - 2, H - 5)
    hole = Layer()
    edge = mix(EARTH[depth], "#000000", .45)
    for x in range(x0 - 1, x1 + 1):
        for y in range(y0 - 1, y1 + 1):
            corner = min(x - x0 + 1, x1 - x) + min(y - y0 + 1, y1 - y)
            if corner > 1:
                hole.p(x, y, edge if x in (x0 - 1, x1) or y in (y0 - 1, y1) or corner < 3 else wall)
    s.add(hole)
    pipe(s, H, branch=y0 + 8, right=x0)
    if wide:
        ax = x0 + 3 if art_left else x1 - aw - 3
        tx = (x0 + aw + 9 if art_left else x0 + 6) * CELL
        ty = (H * CELL - (44 + len(lines) * lead)) / 2 + 28
    else:
        ax, tx, ty = x0 + 1, (x0 + 4) * CELL, (y0 + ah + 13) * CELL
    art(s, ax, y0 + 1)
    s.text(title, tx + 3, ty + 3, big, mix(wall, "#000000", .5), DISPLAY)
    s.text(title, tx, ty, big, CREAM, DISPLAY)
    for i, ln in enumerate(lines):
        s.text(ln, tx + 2, ty + 32 + i * lead, size, CREAM)
    return s


HARDHAT = """
.yyy.
yyyyy
.fff.
.fff.
ooooo
fooof
.bbb.
.b.b.
"""
HARDHAT_UP = """
.yyy.
yyyyy
ffffff
.fff.f
.oooo.
.ooo..
.bbb..
.b.b..
"""
MAN = dict(y="#ffd43b", f="#e0a07a", o="#ff7a2f", b="#2a3555")


def art_navis(s, x, y):
    """A site crew running a project board with a gantry crane."""
    l = Layer(x, y)
    for gx in range(0, 92, 6):
        l.r(gx, 0, 1, 38, "#27508a")
    for gy in range(1, 38, 6):
        l.r(0, gy, 92, 1, "#27508a")
    l.r(0, 36, 92, 2, "#7d8fa8")
    for i in range(0, 92, 8):
        l.r(i, 36, 4, 1, "#ffd43b")
    l.r(1, 3, 90, 2, "#ff8a3d")
    for i in range(2, 90, 4):
        l.p(i, 4, "#b9531c")
    for px in (1, 89):
        l.r(px, 5, 2, 31, "#ff8a3d")
    for i, head in enumerate(("#8be0ee", "#ffd43b", "#7be08a")):
        cx = 5 + i * 29
        l.r(cx, 10, 22, 25, "#12294d")
        l.r(cx, 10, 22, 2, head)
    card(l, 6, 28, "#8be0ee")
    card(l, 35, 28, "#ffd43b")
    card(l, 64, 28, "#7be08a", True)
    card(l, 64, 21, "#7be08a", True)
    s.add(l)
    # Card A goes 1 to 2, card B goes 2 to 3, then the loop starts again
    dur = 14
    a, b = Layer(x, y), Layer(x, y)
    card(a, 6, 21, "#8be0ee")
    card(b, 35, 21, "#ffd43b")
    ka = s.move([(0, 0, 0), (12, 0, 0), (18, 0, -8), (30, 29, -8), (36, 29, 0), (100, 29, 0)], dur, 8)
    # B has to clear the column before A lands, so it moves first
    kb = s.move([(0, 0, 0), (2, 0, 0), (6, 0, -8), (10, 29, -7), (100, 29, -7)], dur, 6)
    s.add(b, kb)
    s.add(a, ka)
    done = Layer(x, y)
    card(done, 64, 14, "#7be08a", True)
    s.add(done, s.show(10.5, 99, dur))
    hook = Layer(x, y)
    hook.r(14, 2, 5, 3, "#e9e4ff")
    hook.r(16, 5, 1, 8, "#e9e4ff")
    hook.r(14, 12, 5, 1, "#e9e4ff")
    s.add(hook, s.move([(0, 29, 0), (6, 29, 0), (10, 58, 0), (13, 58, 0), (17, 0, 0), (18, 0, 0), (30, 29, 0), (100, 29, 0)], dur, 8))
    for mx, d in ((28, 0), (57, .4)):
        one, two = Layer(x, y), Layer(x, y)
        one.spr(mx, 28, HARDHAT, MAN)
        two.spr(mx, 28, HARDHAT_UP, MAN)
        s.add(one, s.show(0, 50, 1.2, -d))
        s.add(two, s.show(50, 100, 1.2, -d))


def card(l, x, y, c, tick=False):
    l.r(x, y, 20, 6, "#f3f6ff")
    l.r(x, y, 2, 6, c)
    l.r(x + 4, y + 1, 11, 1, "#7f8fb0")
    l.r(x + 4, y + 3, 7, 1, "#b7c2d8")
    if tick:
        for i, j in ((15, 3), (16, 4), (17, 3), (18, 2)):
            l.p(x + i, y + j, "#1f9d4d")


def soldier(l, x, y, body, vest):
    l.r(x + 1, y, 3, 5, body)
    l.r(x, y + 1, 5, 3, body)
    l.r(x + 1, y + 1, 3, 3, vest)
    l.p(x + 2, y + 2, "#f0c39c")
    l.r(x + 5, y + 3, 3, 1, "#15180f")


def art_blarkov(s, x, y):
    """A raid on a phone screen: loot the crate, dodge a patrol, make the extract."""
    l = Layer(x, y)
    l.r(1, 0, 90, 37, "#0d0f0c")
    l.r(0, 1, 92, 35, "#0d0f0c")
    l.r(4, 2, 84, 33, "#59603a")
    r = s.rnd
    for _ in range(60):
        l.r(r.randrange(4, 86), r.randrange(2, 34), 2, 1, r.choice(["#667044", "#4d5432"]))
    l.r(4, 25, 84, 5, "#8a7f5c")                      # dirt road
    for i in range(5, 86, 6):
        l.r(i, 27, 3, 1, "#786e4e")
    l.r(24, 2, 32, 19, "#3a3a34")                     # building
    l.r(26, 2, 28, 17, "#a59c84")
    for i in range(26, 54, 4):
        l.r(i, 2, 1, 17, "#978e77")
    l.r(37, 19, 6, 2, "#a59c84")                      # door
    l.r(40, 2, 2, 9, "#3a3a34")
    l.r(76, 2, 12, 33, "#2c6f8a")                     # river
    l.r(75, 2, 1, 33, "#b3a878")
    for i in range(4, 34, 5):
        l.r(79, i, 4, 1, "#4f96ad")
    l.r(79, 21, 7, 11, "#7a4a2b")                     # boat
    l.r(80, 22, 5, 9, "#b07a48")
    l.r(80, 26, 5, 1, "#7a4a2b")
    for tx, ty in ((9, 7), (16, 13), (62, 7), (68, 14), (12, 33), (47, 33)):
        l.disc(tx, ty, 3.3, "#2f4a26")
        l.disc(tx - 1, ty - 1, 1.6, "#47693a")
    l.r(47, 5, 6, 5, "#7c5a2e")
    l.r(47, 7, 6, 1, "#ffcf4a")
    s.add(l)
    dur = 13
    zone = Layer(x, y)
    for i in range(66, 76):
        for j in range(22, 33):
            if i in (66, 75) or j in (22, 32) or (i + j) % 3 == 0:
                zone.p(i, j, "#8dff6a")
    s.add(zone, s.anim([(0, "opacity:.35"), (50, "opacity:1")], 1, "step-end"))
    foe = Layer(x, y)
    for i in range(1, 14):
        for j in range(-i // 3, i // 3 + 1):
            if (i + j) % 2:
                foe.p(56 - i, 28 + j, "#ff7a5c")
    soldier(foe, 58, 26, "#2b1d1d", "#a8322a")
    s.add(foe, s.anim([(0, "transform:translate(0,0);opacity:1"), (30, "transform:translate(6px,-3px);opacity:1"), (62, "transform:translate(0,-1px);opacity:1"),
                       (66, "transform:translate(0,-1px);opacity:0"), (100, "opacity:0")], dur, "steps(6)"))
    me = Layer(x, y)
    soldier(me, 22, 25, "#26301c", "#d8c07a")
    s.add(me, s.move([(0, 0, 0), (14, 16, 0), (22, 16, -14), (28, 20, -18), (38, 20, -18), (43, 16, -14), (50, 16, -1), (68, 16, -1), (84, 46, 0), (100, 46, 0)], dur, 8))
    loot = Layer(x, y)
    for i in range(3):
        loot.r(46 + i * 3, 2 - i % 2, 2, 2, ("#ffcf4a", "#8be0ee", "#ff7a5c")[i])
    s.add(loot, s.show(29, 38, dur))
    for k in range(3):
        shot = Layer(x, y)
        shot.r(47, 27, 3, 2, "#fff3a8")
        shot.r(50, 28, 7, 1, "#ffcf4a")
        s.add(shot, s.show(54 + k * 3, 55.2 + k * 3, dur))
    ring = Layer(x, y)
    for i in range(8):
        ring.r(67 + i, 20, 1, 1, "#8dff6a")
    k = s.anim([(0, "transform:scaleX(0)"), (84, "transform:scaleX(0)"), (97, "transform:scaleX(1)"), (100, "transform:scaleX(1)")], dur, "steps(8)")
    s.css.append(f".{k}{{transform-origin:{x + 67}px 0}}")
    s.add(ring, k)
    ui = Layer(x, y)                                 # twin sticks
    for cx in (12, 80):
        for a in range(40):
            ui.p(cx + round(5 * math.cos(a / 6.3)), 28 + round(5 * math.sin(a / 6.3)), "#e8e6d0")
    s.raw('<g opacity=".55">')
    s.add(ui)
    s.raw("</g>")
    nub = Layer(x, y)
    nub.r(11, 27, 3, 3, "#ffffff")
    s.add(nub, s.move([(0, 3, 0), (14, 0, -3), (22, 2, -2), (28, 0, 0), (38, -2, 2), (43, 0, 3), (50, 0, 0), (68, 3, 0), (84, 0, 0), (100, 0, 0)], dur, 1))


MONSTERS = {
    "ghost": ("..aaaaa..\n.aaaaaaa.\n.awwawwa.\n.awkawka.\n.aaaaaaa.\n.aakkkaa.\n.aaaaaaa.\n.aaaaaaa.\n.a.aaa.a.", "#8fd8dc"),
    "imp": ("w.......w\nww.aaa.ww\n.waaaaaw.\n.aaaaaaa.\n.akaaaka.\n.aaaaaaa.\n.akwwwka.\n..akkka..\n...aaa...", "#e2705a"),
    "owl": ("a.......a\naaaaaaaaa\nawwwawwwa\nawkwawkwa\nawwwowwwa\naaaoooaaa\n.aabababa\n.ababaaa.\n..o...o..", "#d6a93a"),
    "eye": ("....t....\n...aaa...\n..aaaaa..\n.aawwwaa.\n.awwkwwa.\n.aawwwaa.\n..aaaaa..\n..akkka..\n...aaa...", "#5fae7a"),
    "bot": ("...a.....\n...aaaaa.\n.aaaaaaa.\n.aggaggaa\n.aggagga.\n.aaaaaaa.\n.akakaka.\n..aaaaa..\n..a...a..", "#cfc8b8"),
}


def art_local(s, x, y):
    """A hand of agent cards. Each one rises, spends its mana and casts."""
    l = Layer(x, y)
    l.r(0, 30, 92, 8, "#4a3018")
    l.r(0, 30, 92, 1, "#d6a93a")
    for i in range(0, 92, 7):
        l.r(i, 33 + i % 3, 5, 1, "#3b2512")
    for i in range(12):                              # 12 mana pips, 1 GB each
        l.disc(7 + i * 7, 3, 2.3, "#6e5a35")
        l.disc(7 + i * 7, 3, 1.5, "#1a130b")
    s.add(l)
    cost = [6, 4, 7, 5, 7]
    dur = 15
    slot = 100 / 5
    for i in range(1, 13):
        p = Layer(x, y)
        p.disc(7 + (i - 1) * 7, 3, 1.5, "#ffcf4a")
        fr = [(0, "opacity:0")]
        for n, c in enumerate(cost):
            if i <= c:
                fr += [(n * slot + 2 + i * .5, "opacity:1"), ((n + 1) * slot - 2, "opacity:0")]
        k = s.anim(fr, dur, "step-end")
        if i > 7:
            s.css.append(f".{k}{{opacity:0}}")
        s.add(p, k)
    for n, (name, (art, col)) in enumerate(MONSTERS.items()):
        c = Layer(x + 3 + n * 18, y + 13)
        c.r(0, 0, 15, 21, "#d6a93a")
        c.r(1, 1, 13, 19, "#231a10")
        c.r(2, 2, 11, 11, mix(col, "#231a10", .65))
        c.spr(3, 3, art, dict(a=col, w="#fff6de", k="#17110a", g="#4ad6e0", o="#ff8a3d", t="#8be0ee", b=mix(col, "#000000", .3)))
        c.r(2, 15, 9, 1, CREAM)
        c.r(2, 17, 6, 1, "#9b8759")
        a, b = n * slot, (n + 1) * slot
        pts = [(0, 0, 0), (a + 2, 0, -5), (b - 3, 0, -5), (b - .01, 0, 0), (100, 0, 0)]
        if n:
            pts.insert(1, (a, 0, 0))
        s.add(c, s.move(pts, dur, 3))
        for q in range(3):                           # sparks of output
            sp = Layer(x + 3 + n * 18, y + 7)
            for j in range(4):
                sp.r((q * 4 + j * 5) % 15, -((q + j) % 3), 1, 1, ("#4ad6e0", "#ffcf4a", CREAM)[(q + j) % 3])
            s.add(sp, s.show(max(.1, a + 4 + q * 3.2), a + 7 + q * 3.2, dur))


WALK1 = "..hhh.\n..fff.\n..fff.\n.rrrrr\n.rrrrr\nf.rrr.f\n..bbb.\n..b.b.\n.b...b\n.k...k"
WALK2 = "..hhh.\n..fff.\n..fff.\n..rrr.\n..rrr.\n..rfr.\n..bbb.\n..bb..\n..bb..\n..kk.."


def art_uav(s, x, y):
    """The drone holds a fixed distance from a walking person."""
    l = Layer(x, y)
    l.r(0, 34, 92, 4, "#c98f52")
    for i in range(0, 92, 12):
        l.r(i, 34, 1, 4, "#a87340")
    l.r(0, 34, 92, 1, "#e8b87a")
    for i in range(0, 92, 5):                        # flight net
        for j in range(10):
            for q in (i - j, i + j):
                if 0 <= q < 92 and j % 2:
                    l.p(q, j, "#2e8a93")
    l.r(0, 0, 92, 1, "#7fd0d0")
    l.r(0, 1, 2, 33, "#0f4650")
    l.r(90, 1, 2, 33, "#0f4650")
    s.add(l)
    dur = 12
    path = [(0, 0, 0), (6, 0, 0), (38, 32, 0), (50, 32, 0), (56, 32, 0), (90, 0, 0), (100, 0, 0)]
    s.raw(f'<g class="{s.move(path, dur, 16)}">')
    pal = dict(h="#3a2418", f="#e0a07a", r="#ffcf4a", b="#27324f", k="#15132b")
    for art, a, b in ((WALK1, 0, 50), (WALK2, 50, 100)):
        w = Layer(x, y)
        w.spr(41, 24, art, pal)
        s.add(w, s.show(a, b, .7))
    box = Layer(x, y)                                # detection box
    for bx, by, dx, dy in ((38, 21, 1, 1), (50, 21, -1, 1), (38, 35, 1, -1), (50, 35, -1, -1)):
        for i in range(4):
            box.p(bx + dx * i, by, "#8dff6a")
            box.p(bx, by + dy * i, "#8dff6a")
    s.add(box, s.anim([(0, "opacity:1"), (80, "opacity:.3")], 1, "step-end"))
    s.raw("</g>")
    late = [(p if p in (0, 100) else p + 4, dx, dy) for p, dx, dy in path]
    s.raw(f'<g class="{s.move(late, dur, 16)}"><g class="{s.move([(0, 0, 0), (50, 0, 2), (100, 0, 0)], 2.4, 2)}">')
    d = Layer(x, y)
    d.r(10, 14, 11, 3, "#e9f2f2")
    d.r(12, 17, 7, 2, "#93a9b0")
    d.r(5, 14, 5, 1, "#3b4a55")
    d.r(21, 14, 5, 1, "#3b4a55")
    d.r(5, 12, 1, 2, "#3b4a55")
    d.r(25, 12, 1, 2, "#3b4a55")
    d.r(18, 15, 3, 3, "#e8503a")
    d.p(20, 16, "#ffffff")
    d.r(11, 19, 1, 2, "#3b4a55")
    d.r(18, 19, 1, 2, "#3b4a55")
    s.add(d)
    for a, b, w in ((0, 50, 4), (50, 100, 2)):
        pr = Layer(x, y)
        for cx in (5, 25):
            pr.r(cx - w, 11, w * 2 + 1, 1, "#bfeef0")
        s.add(pr, s.show(a, b, .16))
    see = Layer(x, y)                                # camera cone
    for i in range(1, 15):
        for j in (round(i * .15), round(i * .95)):
            see.p(21 + i, 16 + j, "#8dff6a" if i % 2 else None)
    s.add(see)
    for q in range(3):                               # LIDAR pings to the wall behind
        pg = Layer(x, y)
        pg.r(1 - q * 3, 13 - q, 1, 5 + q * 2, "#ff8a6a")
        s.add(pg, s.show(max(.1, q * 25), q * 25 + 25, 1.1))
    s.raw("</g></g>")


def art_powerplay(s, x, y):
    """Five on four: the puck works round the umbrella, then in it goes."""
    l = Layer(x, y)
    for j in range(38):
        cut = max(0, 5 - j, j - 32)
        l.r(cut, j, 92 - cut * 2, 1, "#ffd23c")
        if 0 < j < 37:
            l.r(cut + 1, j, 90 - cut * 2, 1, "#d7382f" if j in (1, 36) else "#f6fbff")
    l.r(12, 2, 2, 34, "#2f62d9")
    l.r(82, 3, 1, 32, "#e2574c")
    for cy in (9, 28):
        for a in range(60):
            l.p(66 + round(6 * math.cos(a / 9.5)), cy + round(6 * math.sin(a / 9.5)), "#f0a29c")
        l.r(65, cy, 2, 1, "#d7382f")
    l.r(77, 14, 5, 9, "#a9d3f5")
    for j in range(15, 22):
        for i in range(83, 88):
            l.p(i, j, "#c7ccd6" if (i + j) % 2 else "#ffffff")
    l.r(82, 14, 6, 1, "#d7382f")
    l.r(82, 22, 6, 1, "#d7382f")
    l.r(87, 14, 1, 9, "#d7382f")
    s.add(l)
    ours = [(20, 18), (42, 6), (42, 30), (60, 18), (73, 24)]
    theirs = [(34, 14), (34, 23), (58, 11), (58, 26)]
    for team, col in ((ours, "#ffb000"), (theirs, "#23408f")):
        for n, (px, py) in enumerate(team):
            m = Layer(x, y)
            m.disc(px, py, 2.9, "#14203f")
            m.disc(px, py, 2.1, col)
            m.p(px, py, "#ffffff")
            m.r(px + 3, py + 1, 3, 1, "#7a4a2b")
            s.add(m, s.move([(0, 0, 0), (25, (-1) ** n, 1), (50, 1, -1), (75, -1, (-1) ** n), (100, 0, 0)], 4 + n * .7, 2))
    goalie = Layer(x, y)
    goalie.r(78, 16, 3, 5, "#23408f")
    goalie.r(77, 17, 1, 3, "#ffffff")
    dur = 9
    s.add(goalie, s.move([(0, 0, 0), (22, 0, -1), (44, 0, 2), (60, 0, 2), (66, 0, -1), (85, 0, -1), (100, 0, 0)], dur, 2))
    puck = Layer(x, y)
    puck.r(0, 0, 2, 2, "#10131f")
    stops = [(0, 24, 18), (6, 24, 18), (11, 46, 6), (18, 46, 6), (23, 24, 18), (29, 24, 18), (34, 46, 30), (41, 46, 30), (46, 64, 18), (50, 64, 18),
             (55, 46, 6), (61, 46, 6), (65, 84, 20), (99.9, 84, 20), (100, 24, 18)]
    kp = s.move(stops, dur)
    s.css.append(f".{kp}{{transform:translate({24}px,{18}px)}}")
    s.add(puck, kp)
    lamp = Layer(x, y)
    lamp.r(87, 9, 3, 4, "#ff2a1f")
    for i, j in ((85, 8), (84, 11), (91, 7), (88, 6)):
        lamp.p(i, j, "#ff7a5c")
    on = [(0, "opacity:0")] + [(65 + i * 3, f"opacity:{(i + 1) % 2}") for i in range(11)]
    k = s.anim(on, dur, "step-end")
    s.css.append(f".{k}{{opacity:0}}")
    s.add(lamp, k)
    word = Layer(x, y)
    glyph = {"G": "xxx\nx..\nx.x\nx.x\nxxx", "O": "xxx\nx.x\nx.x\nx.x\nxxx", "A": "xxx\nx.x\nxxx\nx.x\nx.x", "L": "x..\nx..\nx..\nx..\nxxx"}
    word.r(24, 13, 38, 13, "#d7382f")
    for i, ch in enumerate("GOAL"):
        for j, row in enumerate(glyph[ch].split("\n")):
            for q, v in enumerate(row):
                if v == "x":
                    word.r(26 + i * 9 + q * 2, 15 + j * 2 - (j > 4), 2, 2, "#ffffff")
    s.add(word, s.show(67, 92, dur))


def art_home(s, x, y):
    """Dinner gets photographed and counted while the house robot listens."""
    l = Layer(x, y)
    for i in range(0, 92, 8):
        for j in range(0, 30, 8):
            l.r(i, j, min(7, 92 - i), min(7, 30 - j), "#9b4770")
    l.r(0, 30, 92, 2, "#f0b070")
    l.r(0, 32, 92, 6, "#a8623c")
    l.r(5, 27, 22, 1, "#d9e2ea")                      # plate of salmon, greens and rice
    l.r(8, 28, 16, 2, "#ffffff")
    l.r(8, 23, 9, 4, "#ff8a6a")
    l.r(9, 24, 7, 1, "#ffc0a5")
    l.r(17, 24, 5, 3, "#fff6de")
    l.r(18, 23, 3, 1, "#fff6de")
    for i in range(3):
        l.r(20 + i * 2, 23 + i, 2, 3, "#58b368")
    l.r(12, 3, 8, 13, "#1a1530")                      # phone
    l.r(13, 4, 6, 10, "#ff8a6a")
    l.r(13, 9, 6, 5, "#fff6de")
    l.p(15, 15, "#ffffff")
    l.r(34, 6, 25, 20, "#2a1836")                     # macro readout
    l.r(34, 6, 25, 1, CREAM)
    for i in range(3):
        l.r(37, 10 + i * 5, 19, 2, "#4c2f58")
    s.add(l)
    dur = 8
    fl = Layer(x, y)
    for i in range(-9, 10):
        for j in range(18, 30):
            if abs(i) < j - 14 and (i + j) % 2:
                fl.p(16 + i, j, "#ffffff")
    s.add(fl, s.show(8, 11, dur))
    for i, (w, col) in enumerate(((16, "#ff8a6a"), (11, "#ffd23c"), (7, "#7be08a"))):
        b = Layer(x, y)
        b.r(37, 10 + i * 5, w, 2, col)
        k = s.anim([(0, "transform:scaleX(0)"), (13 + i * 6, "transform:scaleX(0)"), (26 + i * 6, "transform:scaleX(1)"), (94, "transform:scaleX(1)"), (100, "transform:scaleX(0)")], dur, f"steps({w})")
        s.css.append(f".{k}{{transform-origin:{x + 37}px 0}}")
        s.add(b, k)
    bot = Layer(x, y)                                # robot
    bot.r(74, 5, 1, 4, "#c9d8dc")
    bot.r(73, 3, 3, 2, "#ff8a3d")
    bot.r(65, 9, 19, 13, "#e9f2f2")
    bot.r(67, 11, 15, 8, "#1a1530")
    bot.r(63, 12, 2, 6, "#93a9b0")
    bot.r(84, 12, 2, 6, "#93a9b0")
    bot.r(69, 22, 11, 8, "#c9d8dc")
    bot.r(66, 24, 3, 5, "#93a9b0")
    bot.r(80, 24, 3, 5, "#93a9b0")
    s.add(bot)
    eyes = Layer(x, y)
    eyes.r(70, 12, 2, 3, "#4ad6e0")
    eyes.r(77, 12, 2, 3, "#4ad6e0")
    k = s.anim([(0, "transform:scaleY(1)"), (92, "transform:scaleY(.34)"), (96, "transform:scaleY(1)")], 4, "step-end")
    s.css.append(f".{k}{{transform-origin:0 {y + 14}px}}")
    s.add(eyes, k)
    for i in range(6):                               # voice
        v = Layer(x, y)
        v.r(71 + i + i // 3, 24, 1, 4, "#ff8a3d")
        h = [(.25, 1, .5), (1, .25, .75), (.5, 1, .25)][i % 3]
        k = s.anim([(0, f"transform:scaleY({h[0]})"), (33, f"transform:scaleY({h[1]})"), (66, f"transform:scaleY({h[2]})")], .6 + i * .07, "step-end")
        s.css.append(f".{k}{{transform-origin:0 {y + 28}px}}")
        s.add(v, k)


def station(wide):
    """LinkedIn, as a SkyTrain stop."""
    W, H = (WIDE, 38) if wide else (NARROW, 40)
    s = Scene(W, H, seed=5)
    earth(s, 0)
    x0 = 12 if wide else 10
    x1 = W - (4 if wide else 2)
    l = Layer()
    l.r(x0 - 1, 1, x1 - x0 + 2, 33 if wide else 35, "#24151b")
    base = H - 6
    l.r(x0, 2, x1 - x0, base - 2, "#dfe8e2")
    for y in range(2, base - 6, 3):
        for x in range(x0 + (y % 2) * 3, x1, 6):
            l.r(x, y, 1, 3, "#c4d3cc")
        l.r(x0, y + 2, x1 - x0, 1, "#c4d3cc")
    l.r(x0, 2, x1 - x0, 1, "#1c5fb0")
    l.r(x0, base - 7, x1 - x0, 7, "#2b2740")
    l.r(x0, base - 2, x1 - x0, 1, "#8f8aa8")
    for x in range(x0, x1, 4):
        l.r(x, base - 1, 2, 1, "#5a5472")
    s.add(l)
    # Sign
    sg = Layer()
    sx, sw = (x0 + 6, 90) if wide else (x0 + 4, 86)
    sg.r(sx, 5, sw, 13, "#0f2f63")
    sg.r(sx + 1, 6, sw - 2, 11, "#1558b0")
    sg.r(sx + 6, 3, 1, 2, "#8f8aa8")
    sg.r(sx + sw - 7, 3, 1, 2, "#8f8aa8")
    for i in range(5):
        sg.r(sx + sw - 9 + i, 11 - (4 - i), 1, 1 + 2 * (4 - i), "#ffffff")
    s.add(sg)
    s.text("Find me on LinkedIn", (sx + 4) * CELL, 14.6 * CELL, 41, "#ffffff", DISPLAY)
    # Train: slides in, waits, leaves. The hole edges are redrawn on top so it comes out of a tunnel.
    tr, ty = Layer(), base - 13
    for car in range(2):
        cx = car * 41
        tr.r(cx, ty, 40, 11, "#f4f4f0")
        tr.r(cx, ty + 7, 40, 2, "#ffcf4a")
        tr.r(cx, ty + 9, 40, 2, "#1c5fb0")
        for i in range(4):
            tr.r(cx + 3 + i * 9, ty + 2, 6, 4, "#2a3a5c")
            tr.r(cx + 4 + i * 9, ty + 4, 2, 2, ("#e0a07a", "#8a5a3c", "#f0c39c", "#5c3a28")[(i + car) % 4])
        tr.r(cx + 40, ty + 3, 1, 6, "#2b2740")
    tr.r(78, ty + 1, 3, 5, "#8be0ee")
    tr.r(81, ty + 2, 1, 9, "#f4f4f0")
    tr.p(81, ty + 8, "#fff3a8")
    stop = x1 - 88 if wide else x0 + 8
    k = s.anim([(0, f"transform:translate({x0 - 90}px)"), (18, f"transform:translate({stop}px)"), (55, f"transform:translate({stop}px)"),
                (74, f"transform:translate({W + 4}px)"), (100, f"transform:translate({W + 4}px)")], 11, "cubic-bezier(.4,0,.3,1)")
    s.css.append(f".{k}{{transform:translate({stop}px)}}")
    s.add(tr, k)
    m = Layer()
    for side in (range(0, x0), range(x1, W)):
        for x in side:
            m.r(x, 0, 1, H - 6, EARTH[0])
    m.r(x0 - 1, 1, 1, base - 1, "#24151b")
    m.r(x1, 1, 1, base - 1, "#24151b")
    s.add(m)
    pipe(s, H)
    return s


ORES = [("TypeScript", "#3f8cff"), ("React", "#5fe3f5"), ("Vite", "#b26bff"), ("Supabase", "#46e08f"), ("Python", "#ffd23c"), ("Kotlin", "#ff6fae")]
MINER = "..yyy..\n.yyyyyl\n..fff..\n..fff..\n.ooooo.\n.oooof.\n..bbb..\n..b.b.."


def bedrock(wide):
    """The stack, as ore at the bottom of the world."""
    W, H = (WIDE, 56) if wide else (NARROW, 92)
    s = Scene(W, H, seed=12)
    r = s.rnd
    a = EARTH[7]
    l = Layer()
    for x in range(W):                               # ragged bottom edge, open to the page
        for y in range(H - r.choice([0, 1, 2, 2, 4])):
            l.p(x, y, a)
    s.add(l)
    k = Layer()
    for _ in range(W * H // 110):
        x, y = r.randrange(W - 5), r.randrange(1, H - 7)
        k.r(x, y, r.randrange(2, 7), 2, mix(a, r.choice(["#000000", "#8f7bff"]), .16))
    s.add(k)
    cols = 6 if wide else 3
    gap = (W - 40 if wide else W - 12) / cols
    for i, (name, col) in enumerate(ORES):
        cx = round((20 if wide else 12) + gap * (i % cols + .5))
        cy = 26 if wide else 31 + 27 * (i // cols)
        g = Layer()
        pts = [(-6, 2, 4, 5), (-2, -4, 5, 10), (3, 0, 4, 6), (-9, 5, 3, 3), (7, 4, 3, 3)]
        for dx, dy, w, h in pts:
            g.r(cx + dx - 1, cy + dy + 1, w + 2, h, mix(col, "#000000", .72))
            g.r(cx + dx, cy + dy, w, h, col)
            g.r(cx + dx, cy + dy, 1, h, mix(col, "#ffffff", .55))
            g.r(cx + dx + w - 1, cy + dy + 1, 1, h - 1, mix(col, "#000000", .3))
            g.p(cx + dx, cy + dy, a)
            g.p(cx + dx + w - 1, cy + dy, a)
        s.add(g)
        sp = Layer()
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            sp.p(cx - 1 + dx, cy - 1 + dy, "#ffffff")
        s.add(sp, s.show(20, 26, 5, -i * .8))
        size = 20 if wide else 21
        s.text(name, cx * CELL - BODY.width(name, size) / 2, (cy + 14.5) * CELL, size, CREAM)
    s.text("What I dig with", (14 if wide else 12) * CELL, 13 * CELL, 46, CREAM, DISPLAY)
    # Miner on a ledge, end of the pipe
    mx, my = (W - 17, 8) if wide else (W - 17, 4)
    lg = Layer()
    lg.r(mx - 6, my + 8, 21 if wide else 20, 2, mix(a, "#8f7bff", .35))
    lg.spr(mx, my, MINER, dict(MAN, l="#fff3a8"))
    s.add(lg)
    up, dn = Layer(), Layer()
    up.line(mx, my + 5, mx - 3, my + 1, "#a8623c")
    for i, j in ((-5, 2), (-4, 1), (-3, 0), (-2, 0), (-1, 1)):
        up.p(mx + i, my + j, "#e9f2f2")
    dn.line(mx, my + 5, mx - 4, my + 6, "#a8623c")
    for i, j in ((-5, 3), (-6, 4), (-6, 5), (-6, 6), (-5, 7)):
        dn.p(mx + i, my + j, "#e9f2f2")
    for i, j in ((-8, 3), (-9, 6), (-7, 1)):
        dn.p(mx + i, my + j, PULSE)
    s.add(up, s.show(0, 60, 1))
    s.add(dn, s.show(60, 100, 1))
    pipe(s, 17 if wide else 17)
    end = Layer()
    end.r(4, 17, 5, 3, PIPE)
    end.r(5, 20, 3, 2, PULSE)
    s.add(end)
    return s


ROOMS = [
    ("navis", "#17407a", art_navis),
    ("blarkov", "#2f3d2a", art_blarkov),
    ("local-ai", "#2b1c10", art_local),
    ("uav", "#17626d", art_uav),
    ("powerplay", "#2346b8", art_powerplay),
    ("home", "#7d3259", art_home),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    scenes = {}
    for wide in (True, False):
        sz = "" if wide else "-narrow"
        for theme in SKIES:
            scenes[f"city-{theme}{sz}"] = hero(theme, wide)
        scenes[f"station{sz}"] = station(wide)
        for i, (key, wall, art) in enumerate(ROOMS):
            scenes[f"room-{key}{sz}"] = room(key, i + 1, wide, wall, art, art_left=i % 2 == 1)
        scenes[f"bedrock{sz}"] = bedrock(wide)
    for name, sc in scenes.items():
        with open(os.path.join(OUT, f"{name}.svg"), "w") as f:
            f.write(sc.svg())
        print(f"{os.path.getsize(f.name) / 1024:6.1f} KB  {name}.svg")


if __name__ == "__main__":
    main()
