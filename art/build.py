"""Builds the profile README and every picture in it.

    pip install fonttools && python art/build.py

One line runs down the whole page and becomes a diagram for each project. To
change words, edit HERO, LINK, PROJECTS or STACK. To add a project, add a row to
PROJECTS with a function that draws it. Every strip comes out wide (desktop) and
narrow (phones), in light and dark.
"""
import glob
import math
import os

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
WIDE, NARROW = 848, 424
SPINE = {True: 404, False: 12}     # x of the line between diagrams
SCALE = {True: 1, False: .92}      # diagrams are drawn 440 x ROW, then scaled
ROW = 196
LIGHT = dict(name="light", bg="#ffffff", ink="#16233a", soft="#4d5c74", hair="#c3cedb", fill="#eaf0f6",
             line=["#2563d9", "#0c8791", "#288a54", "#b07408", "#d44d2b"])
DARK = dict(name="dark", bg="#0d1117", ink="#f0f4fa", soft="#a9b6c9", hair="#3a4860", fill="#192334",
            line=["#5c96ff", "#2fc0c7", "#58c98a", "#f0b541", "#ff7d5c"])

GH = "https://github.com/essewell/"
HERO = ("Emmett Sewell", ["Full-stack developer at MAKE Projects", "Systems Engineering student at Simon Fraser University", "Vancouver, BC"])
LINK = ("Connect on LinkedIn", "https://www.linkedin.com/in/emmett-sewell-776373264")
STACK = ["TypeScript", "React", "Vite", "Supabase", "Python", "Kotlin"]


# ---------------------------------------------------------------- type

def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") or "0"


class Pen(BasePen):
    """Always writes the same commands for the same glyph, so two weights can morph."""

    def __init__(self, glyphs, k, x, y):
        super().__init__(glyphs)
        self.d, self.k, self.x, self.y = "", k, x, y

    def put(self, cmd, *pts):
        self.d += cmd + " ".join(f"{n(self.x + px * self.k)} {n(self.y - py * self.k)}" for px, py in pts)

    def _moveTo(self, p):
        self.put("M", p)

    def _lineTo(self, p):
        self.put("L", p)

    def _curveToOne(self, a, b, p):
        self.put("C", a, b, p)

    def _qCurveToOne(self, a, p):
        self.put("Q", a, p)

    def _closePath(self):
        self.d += "Z"


class Font:
    def __init__(self):
        self.tt = TTFont(os.path.join(HERE, "fonts", "MonaSans.ttf"))
        self.cmap, self.upm, self.sets = self.tt.getBestCmap(), self.tt["head"].unitsPerEm, {}

    def glyphs(self, wght, wdth):
        key = (round(wght), round(wdth))
        if key not in self.sets:
            self.sets[key] = self.tt.getGlyphSet(location=dict(wght=key[0], wdth=key[1]))
        return self.sets[key]

    def width(self, s, size, wght=420, wdth=100):
        g = self.glyphs(wght, wdth)
        return sum(g[self.cmap[ord(c)]].width for c in s) * size / self.upm

    def path(self, s, x, y, size, wght=420, wdth=100):
        """Outlines, so no viewer needs the font. wght and wdth may be functions of the letter index."""
        d, k = "", size / self.upm
        for i, c in enumerate(s):
            g = self.glyphs(wght(i) if callable(wght) else wght, wdth(i) if callable(wdth) else wdth)
            pen = Pen(g, k, x, y)
            glyph = g[self.cmap[ord(c)]]
            glyph.draw(pen)
            d += pen.d
            x += glyph.width * k
        return d

    def wrap(self, s, size, max_w):
        lines = [""]
        for word in s.split():
            t = f"{lines[-1]} {word}".strip()
            if self.width(t, size) > max_w:
                lines.append(word)
            else:
                lines[-1] = t
        return lines


FONT = Font()


# ---------------------------------------------------------------- the line

class Path:
    """An SVG path that knows its own length."""

    def __init__(self, segs):
        self.segs = segs                       # [(p0, c1, c2, p1)] cubic pieces
        self.pts, self.at = [segs[0][0]], [0]
        for a, b, c, d in segs:
            for i in range(1, 17):
                t = i / 16
                u = 1 - t
                p = tuple(u**3 * a[j] + 3 * u * u * t * b[j] + 3 * u * t * t * c[j] + t**3 * d[j] for j in (0, 1))
                self.at.append(self.at[-1] + math.dist(p, self.pts[-1]))
                self.pts.append(p)
        self.len = self.at[-1]

    @staticmethod
    def poly(pts, r=12):
        """Straight runs with rounded corners."""
        segs, cur = [], pts[0]
        mv = lambda a, b, d: (a[0] + (b[0] - a[0]) * d / (math.dist(a, b) or 1), a[1] + (b[1] - a[1]) * d / (math.dist(a, b) or 1))
        for a, p, b in zip(pts, pts[1:], pts[2:]):
            q = min(r, math.dist(a, p) / 2, math.dist(p, b) / 2)
            s, e = mv(p, a, q), mv(p, b, q)
            segs += [(cur, cur, s, s), (s, mv(s, p, q * .55), mv(e, p, q * .55), e)]
            cur = e
        return Path(segs + [(cur, cur, pts[-1], pts[-1])])

    @staticmethod
    def smooth(pts):
        """A curve through every point."""
        q = [pts[0], *pts, pts[-1]]
        return Path([(b, (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6), (c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6), c)
                     for a, b, c, d in zip(q, q[1:], q[2:], q[3:])])

    def __add__(self, o):
        a, b = self.segs[-1][3], o.segs[0][0]
        return Path(self.segs + ([(a, a, b, b)] if math.dist(a, b) > .01 else []) + o.segs)

    def map(self, k, dx):
        return Path([tuple((x * k + dx, y * k) for x, y in seg) for seg in self.segs])

    @property
    def d(self):
        out = "M" + " ".join(map(n, self.segs[0][0]))
        for a, b, c, e in self.segs:
            if math.dist(a, e) > .01:
                out += "L" + " ".join(map(n, e)) if a == b and c == e else "C" + " ".join(map(n, (*b, *c, *e)))
        return out

    def near(self, x, y, after=0):
        """Fraction of the way along where the path passes (x, y)."""
        return min((math.dist(p, (x, y)), a / self.len) for p, a in zip(self.pts, self.at) if a / self.len >= after)[1]

    def point(self, f):
        t = f * self.len
        for i in range(1, len(self.at)):
            if self.at[i] >= t and self.at[i] > self.at[i - 1]:
                k = (t - self.at[i - 1]) / (self.at[i] - self.at[i - 1])
                a, b = self.pts[i - 1], self.pts[i]
                return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        return (*self.pts[-1], 0)


def blend(cols, t):
    t = max(0, min(1, t)) * (len(cols) - 1)
    i = min(int(t), len(cols) - 2)
    a, b = ([int(c[j:j + 2], 16) for j in (1, 3, 5)] for c in cols[i:i + 2])
    return "#" + "".join(f"{round(x + (y - x) * (t - i)):02x}" for x, y in zip(a, b))


class Strip:
    def __init__(self, c, wide, h, pos):
        """pos: (from, to) of this strip down the page, 0 to 1, which sets the line's colour."""
        self.c, self.wide, self.w, self.h = c, wide, WIDE if wide else NARROW, h
        self.top, self.end = blend(c["line"], pos[0]), blend(c["line"], pos[1])
        self.acc = blend(c["line"], sum(pos) / 2)
        self.css, self.under, self.over, self.words, self.lines, self.k = [], [], [], [], [], 0

    def anim(self, frames, dur, ease="linear", delay=0, once=False, base=""):
        """frames: [(percent, css)]. base is the resting style, seen when motion is off."""
        self.k += 1
        name = f"a{self.k}"
        kf = "".join(f"{n(p)}%{{{css}}}" for p, css in frames)
        self.css.append(f"@keyframes {name}{{{kf}}}.{name}{{{base + ';' if base else ''}animation:{name} {dur}s {ease} {delay}s {'both' if once else 'infinite'}}}")
        return name

    def follow(self, path, stops, dur, turn=False, rest=0):
        """Move along path. stops: [(percent of the loop, fraction of the path)]."""
        fr, last = [], None
        for (p0, f0), (p1, f1) in zip(stops, stops[1:]):
            steps = max(1, round(abs(f1 - f0) * path.len / 14))
            fr += [(p0 + (p1 - p0) * i / steps, f0 + (f1 - f0) * i / steps) for i in range(steps)]
        out = []
        for p, f in fr + [stops[-1]]:
            x, y, a = path.point(f)
            if last is not None:
                a = last + (a - last + 180) % 360 - 180
            last = a
            out.append((p, f"transform:translate({n(x)}px,{n(y)}px)" + (f" rotate({n(a)}deg)" if turn else "")))
        x, y, a = path.point(rest)
        return self.anim(out, dur, base=f"transform:translate({n(x)}px,{n(y)}px)" + (f" rotate({n(a)}deg)" if turn else ""))

    def line(self, path, draw=False):
        """The page's line, with lights running down it. Lights enter and leave in phase, so strips join up."""
        k = max(1, round(path.len / 230))
        run = self.anim([(0, "stroke-dashoffset:100"), (100, "stroke-dashoffset:0")], 3)
        d = path.d
        if draw:
            cls = self.anim([(0, "stroke-dasharray:0 1"), (100, "stroke-dasharray:1 1")], 2.2, "cubic-bezier(.5,0,.2,1)", .2, once=True)
            self.lines.append(f'<path class="{cls}" pathLength="1" stroke="url(#g)" stroke-width="3" d="{d}"/>')
        else:
            self.lines.append(f'<path stroke="url(#g)" stroke-width="3" d="{d}"/>')
        wait = self.anim([(0, "opacity:0"), (100, "opacity:1")], .6, delay=2.3, once=True) if draw else ""
        self.lines.append(f'<g class="{wait}"><path class="{run} light" pathLength="{k * 100}" stroke="{self.c["ink"]}" stroke-width="3" stroke-dasharray="9 91" d="{d}"/></g>')

    def text(self, s, x, y, size, fill, **axes):
        self.words.append(f'<path fill="{fill}" d="{FONT.path(s, x, y, size, **axes)}"/>')

    def svg(self):
        off = "*{animation:none!important}.light{display:none}"
        css = "".join(self.css) + f"@media (prefers-reduced-motion:reduce){{{off}}}svg:target {off.replace('.light', 'svg:target .light')}"
        ox, k = (SPINE[self.wide], SCALE[self.wide])
        grp = lambda items: f'<g transform="translate({ox} 0) scale({k})">{"".join(items)}</g>' if items else ""
        return (f'<svg id="still" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}"><style>{css}</style>'
                f'<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{self.h}"><stop stop-color="{self.top}"/><stop offset="1" stop-color="{self.end}"/></linearGradient>'
                f'{grp(self.under)}<g fill="none" stroke-linejoin="round">{"".join(self.lines)}</g>{grp(self.over)}{"".join(self.words)}</svg>\n')


# ---------------------------------------------------------------- diagrams
# Each draws in a 440 x ROW box and returns the line's path from (0, 0) to (0, ROW).

def art_navis(s):
    """A schedule: the line is the critical path, and today moves along it."""
    c, rows = s.c, []
    crit = [(36, 116), (116, 196), (196, 286), (286, 352), (352, 424)]
    ys = [24, 66, 87, 129, 150]
    for i in range(7):
        x = 36 + i * 64.6
        s.under.append(f'<path stroke="{c["hair"]}" stroke-width="1" d="M{n(x)} 10V164"/>')
    dur, t0, t1 = 11, 6, 78
    at = lambda x: t0 + (x - 36) / 388 * (t1 - t0)
    for a, b, y, col in [(*bar, y, s.acc) for bar, y in zip(crit, ys)] + [(74, 166, 45, c["soft"]), (222, 330, 108, c["soft"])]:
        s.under.append(f'<rect x="{a}" y="{y - 7}" width="{b - a}" height="14" rx="4" fill="{c["fill"]}" stroke="{col}" stroke-opacity=".45"/>')
        k = s.anim([(0, "transform:scaleX(0)"), (at(a), "transform:scaleX(0)"), (at(b), "transform:scaleX(1)"), (94, "transform:scaleX(1);opacity:1"), (98, "transform:scaleX(1);opacity:0"), (100, "transform:scaleX(0);opacity:0")],
                   dur, base=f"transform-origin:{a}px 0;transform:scaleX({1 if b < 230 else 0})")
        s.under.append(f'<rect class="{k}" x="{a}" y="{y - 7}" width="{b - a}" height="14" rx="4" fill="{col}" fill-opacity=".34"/>')
    k = s.anim([(0, "transform:translateX(36px);opacity:0"), (t0, "transform:translateX(36px);opacity:1"), (t1, "transform:translateX(424px);opacity:1"), (t1 + 8, "transform:translateX(424px);opacity:0"), (100, "transform:translateX(424px);opacity:0")],
               dur, base="transform:translateX(230px)")
    s.over.append(f'<g class="{k}"><path stroke="{c["ink"]}" stroke-width="1.5" d="M0 8V164"/><circle cy="8" r="4" fill="{c["ink"]}"/></g>')
    k = s.anim([(0, "transform:scale(1)"), (t1, "transform:scale(1)"), (t1 + 3, "transform:scale(1.6)"), (t1 + 8, "transform:scale(1)"), (100, "transform:scale(1)")], dur, "ease-out", base="transform-origin:424px 150px")
    s.over.append(f'<path class="{k}" fill="{s.acc}" stroke="{c["bg"]}" stroke-width="2" d="M424 141l9 9-9 9-9-9z"/>')
    pts = [(0, 0), (0, ys[0])]
    for (a, b), y in zip(crit, ys):
        pts += [(a, y), (b, y)]
    pts = [p for i, p in enumerate(pts) if not i or p != pts[i - 1]]
    return Path.poly(pts + [(424, 180), (0, 180), (0, ROW)], 7)


def art_broadway(s):
    """A day's route over the street grid, with the vaults filling up at the end of it."""
    c = s.c
    for d in ("M20 34H440", "M20 78H440", "M20 122H440", "M20 164H440", "M58 8V188", "M128 8V188", "M206 8V188", "M282 8V188", "M352 8V188", "M20 8L440 176"):
        s.under.append(f'<path fill="none" stroke="{c["hair"]}" stroke-width="{1.2 if "L" not in d else 2.4}" d="{d}"/>')
    p = Path.poly([(0, 0), (0, 34), (128, 34), (128, 122), (206, 122), (206, 34), (352, 34), (352, 122), (282, 122), (282, 180), (0, 180), (0, ROW)], 10)
    s.under.append(f'<path fill="none" stroke="{c["bg"]}" stroke-width="9" d="{p.d}"/>')
    dur = 13
    stops, f = [], 0
    for x, y in ((128, 78), (206, 78), (300, 34), (352, 100)):
        f = p.near(x, y, f)
        stops.append((x, y, f))
    a, times, t = p.near(20, 34), [], 3
    sched = [(0, a), (3, a)]
    prev = a
    for x, y, f in stops:
        t += (f - prev) / (stops[-1][2] - a) * 62
        sched += [(t, f), (t + 4, f)]
        times.append(t)
        t += 4
        prev = f
    sched += [(100, stops[-1][2])]
    for (x, y, f), t in zip(stops, times):
        s.over.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{c["bg"]}" stroke="{s.acc}" stroke-width="2.5"/>')
        k = s.anim([(0, "transform:scale(0)"), (t, "transform:scale(0)"), (t + 2, "transform:scale(1)"), (95, "transform:scale(1)"), (98, "transform:scale(0)"), (100, "transform:scale(0)")], dur, base=f"transform-origin:{x}px {y}px")
        s.over.append(f'<circle class="{k}" cx="{x}" cy="{y}" r="7" fill="{s.acc}"/>')
    for i in range(12):
        x, y = 372 + i % 3 * 21, 52 + i // 3 * 21
        s.over.append(f'<rect x="{x}" y="{y}" width="17" height="17" rx="3" fill="{c["bg"]}" stroke="{c["soft"]}" stroke-width="1.2"/>')
        if i < 7:
            k = "" if i < 4 else s.anim([(0, "opacity:0"), (times[-1] + 3 + (i - 4) * 3, "opacity:0"), (times[-1] + 5 + (i - 4) * 3, "opacity:1"), (95, "opacity:1"), (99, "opacity:0"), (100, "opacity:0")], dur)
            s.over.append(f'<rect class="{k}" x="{x + 3}" y="{y + 3}" width="11" height="11" rx="1.5" fill="{s.acc}"/>')
    for (x0, y0, x1, y1), d in (((30, 78, 430, 78), 17), ((282, 184, 282, 12), 11), ((40, 164, 270, 164), 14)):
        k = s.anim([(0, f"transform:translate({x0}px,{y0}px);opacity:0"), (6, "opacity:1"), (94, "opacity:1"), (100, f"transform:translate({x1}px,{y1}px);opacity:0")], d, base=f"transform:translate({(x0 + x1) // 2}px,{(y0 + y1) // 2}px)")
        s.under.append(f'<circle class="{k}" r="4" fill="{c["soft"]}"/>')
    k = s.follow(p, sched, dur, True, rest=p.near(165, 122))
    s.over.append(f'<g class="{k}"><rect x="-15" y="-7.5" width="19" height="15" rx="2.5" fill="{c["ink"]}"/><rect x="5.5" y="-6.5" width="9.5" height="13" rx="3.5" fill="{c["ink"]}"/></g>')
    return p


def art_blarkov(s):
    """A raid seen from above: in through the door, loot, and out to the extract."""
    c = s.c
    p = Path.poly([(0, 0), (0, 146), (120, 146), (120, 84), (176, 84), (176, 44), (222, 44), (222, 84), (262, 84), (262, 128), (382, 128), (382, 180), (0, 180), (0, ROW)], 14)
    s.under.append(f'<path fill="{c["fill"]}" d="M70 14H318V112H70z"/>')
    s.under.append(f'<path fill="none" stroke="{c["ink"]}" stroke-width="3.5" stroke-linecap="round" d="M104 112H70V14H318V112H282M242 112H136M150 14V62M150 98V112M250 14V62M250 100V112"/>')
    s.under.append(f'<path stroke="{c["hair"]}" stroke-width="1.5" d="M20 160H440M20 128H60M300 128H330"/>')
    for x, y, r in ((40, 42, 13), (40, 88, 9), (350, 44, 16), (404, 62, 11), (346, 88, 8), (424, 154, 9)):
        s.under.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c["hair"]}" stroke-width="1.5"/><circle cx="{x}" cy="{y}" r="{r * .45:.1f}" fill="{c["hair"]}"/>')
    dur = 13
    crate, ext = p.near(199, 44), p.near(382, 128)
    run = [(0, p.near(20, 146)), (4, p.near(20, 146)), (30, crate), (42, crate), (70, ext), (100, ext)]
    s.over.append(f'<rect x="186" y="24" width="26" height="13" rx="2" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="2"/>')
    k = s.anim([(0, "transform:scaleX(0)"), (31, "transform:scaleX(0)"), (41, "transform:scaleX(1)"), (96, "transform:scaleX(1);opacity:1"), (99, "transform:scaleX(1);opacity:0"), (100, "transform:scaleX(0);opacity:0")], dur, base="transform-origin:189px 0")
    s.over.append(f'<rect class="{k}" x="189" y="27" width="20" height="7" fill="{s.acc}"/>')
    ring = 2 * math.pi * 21
    s.over.append(f'<circle cx="382" cy="128" r="21" fill="{s.acc}" fill-opacity=".14" stroke="{s.acc}" stroke-opacity=".45" stroke-width="2" stroke-dasharray="4 4"/>')
    k = s.anim([(0, f"stroke-dashoffset:{n(ring)}"), (71, f"stroke-dashoffset:{n(ring)}"), (92, "stroke-dashoffset:0"), (97, "stroke-dashoffset:0;opacity:1"), (99, "stroke-dashoffset:0;opacity:0"), (100, f"stroke-dashoffset:{n(ring)};opacity:0")], dur, base=f"stroke-dashoffset:{n(ring * .4)}")
    s.over.append(f'<circle class="{k}" cx="382" cy="128" r="21" fill="none" stroke="{s.acc}" stroke-width="3.5" stroke-dasharray="{n(ring)}"/>')
    for (x, y), a, b, d in (((100, 52), 20, 100, 5), ((284, 40), 60, 150, 6), ((320, 158), 150, 215, 5.5)):
        k = s.anim([(0, f"transform:translate({x}px,{y}px) rotate({a}deg)"), (45, f"transform:translate({x}px,{y}px) rotate({b}deg)"), (55, f"transform:translate({x}px,{y}px) rotate({b}deg)"), (100, f"transform:translate({x}px,{y}px) rotate({a}deg)")], d, "ease-in-out", base=f"transform:translate({x}px,{y}px) rotate({a}deg)")
        s.over.append(f'<g class="{k}"><path fill="{c["soft"]}" fill-opacity=".2" d="M0 0L38 -17A42 42 0 0 1 38 17z"/><circle r="6" fill="{c["bg"]}" stroke="{c["soft"]}" stroke-width="2.5"/></g>')
    k = s.follow(p, run, dur, True, rest=p.near(120, 100))
    s.over.append(f'<g class="{k}"><path fill="{s.acc}" fill-opacity=".28" d="M0 0L46 -22A51 51 0 0 1 46 22z"/><path stroke="{c["ink"]}" stroke-width="3" stroke-linecap="round" d="M4 3H15"/><circle r="7.5" fill="{c["ink"]}"/></g>')
    return p


FACES = [  # eyes and mouth of each agent
    '<circle cx="-7" cy="-2" r="3"/><circle cx="7" cy="-2" r="3"/><path d="M-6 10Q0 5 6 10" {s}/>',
    '<circle r="6" cy="-2"/><path d="M-5 11H5" {s}/>',
    '<path d="M-11 -4Q-7 1 -3 -4M3 -4Q7 1 11 -4M-6 7Q0 13 6 7" {s}/>',
    '<path d="M-11 -6L-4 -2L-11 2M11 -6L4 -2L11 2M-4 10H4" {s}/>',
    '<rect x="-12" y="-6" width="24" height="7" rx="3.5"/><path d="M-5 9H5" {s}/>',
]


def art_local(s):
    """A hand of agents. Playing one fills that much of the card's 12 GB."""
    c, dur, slot = s.c, 15, 20
    cost = [6, 4, 7, 5, 8]
    on = lambda i: [(0, "opacity:0")] + [f for m, q in enumerate(cost) for f in ([(m * slot, "opacity:0"), (m * slot + 2 + i * .45, "opacity:0"), (m * slot + 2.8 + i * .45, "opacity:1"), (m * slot + 17.5, "opacity:1"), (m * slot + 19, "opacity:0")] if i < q else [])] + [(100, "opacity:0")]
    for i in range(12):
        x = 28 + i * 33.6
        s.over.append(f'<rect x="{n(x)}" y="6" width="28" height="13" rx="3" fill="{c["fill"]}" stroke="{c["hair"]}"/>')
        if i < max(cost):
            k = s.anim(on(i), dur, base=f"opacity:{int(i < cost[2])}")
            s.over.append(f'<rect class="{k}" x="{n(x)}" y="6" width="28" height="13" rx="3" fill="{s.acc}"/>')
    for m in range(5):
        x, a = 32 + m * 80, m * slot
        fr = ([(0, "transform:translateY(0)")] if m else []) + [(a, "transform:translateY(0)"), (a + 3, "transform:translateY(-10px)"), (a + 17, "transform:translateY(-10px)"), (a + 20, "transform:translateY(0)")] + ([(100, "transform:translateY(0)")] if m < 4 else [])
        k = s.anim(fr, dur, "ease-in-out", base=f"transform:translateY({-10 if m == 2 else 0}px)")
        lit = s.anim([(0, "opacity:0")] + ([(a, "opacity:0")] if m else []) + [(a + 3, "opacity:1"), (a + 17, "opacity:1"), (a + 19.9, "opacity:0"), (100, "opacity:0")], dur, base=f"opacity:{int(m == 2)}")
        face = FACES[m].replace("{s}", f'fill="none" stroke="{c["ink"]}" stroke-width="2.6" stroke-linecap="round"')
        out = f'<g class="{k}"><rect x="{x}" y="52" width="66" height="98" rx="8" fill="{c["bg"]}" stroke="{c["soft"]}" stroke-width="1.5"/>'
        out += f'<rect class="{lit}" x="{x}" y="52" width="66" height="98" rx="8" fill="{s.acc}" fill-opacity=".16" stroke="{s.acc}" stroke-width="2.5"/>'
        out += f'<g transform="translate({x + 33} 84)"><circle r="21" fill="{c["fill"]}" stroke="{c["ink"]}" stroke-width="2"/><g fill="{c["ink"]}">{face}</g></g>'
        for j, w in enumerate((46, 40, 26)):       # its reply, streaming in
            y = 119 + j * 9
            t = a + 4 + j * 4
            kw = s.anim([(0, "transform:scaleX(0)"), (t, "transform:scaleX(0)"), (t + 4, "transform:scaleX(1)"), (a + 18, "transform:scaleX(1)"), (min(100, a + 19.9), "transform:scaleX(0)"), (100, "transform:scaleX(0)")], dur, base=f"transform-origin:{x + 10}px 0;transform:scaleX({int(m == 2)})")
            out += f'<path stroke="{c["hair"]}" stroke-width="3" d="M{x + 10} {y}h{w}"/><path class="{kw}" stroke="{c["ink"]}" stroke-width="3" d="M{x + 10} {y}h{w}"/>'
        s.over.append(out + "</g>")
    return Path.poly([(0, 0), (0, 30), (438, 30), (438, 170), (0, 170), (0, ROW)], 12)


def art_uav(s):
    """The person walks a loop and the drone follows, a fixed distance behind."""
    c, steps, gap = s.c, 60, 92
    loop = Path.smooth([(238 + 164 * math.cos(a) - 9 * math.cos(3 * a), 92 - 66 * math.sin(a) + 9 * math.sin(2 * a)) for a in (math.pi + i / 24 * 2 * math.pi for i in range(25))])
    x0, y0 = loop.pts[0]
    dur, pc, rest = 15, 100 / steps, 17
    trail = [loop.point(i / steps)[:2] for i in range(steps + 1)]
    walk = [loop.point((i / steps + gap / loop.len) % 1)[:2] for i in range(steps + 1)]
    go = lambda pts: s.anim([(i * pc, f"transform:translate({n(a)}px,{n(b)}px)") for i, (a, b) in enumerate(pts)], dur, base=f"transform:translate({n(pts[rest][0])}px,{n(pts[rest][1])}px)")
    aim, last = [], 0
    for (a, b), (p, q) in zip(trail, walk):
        r = math.degrees(math.atan2(q - b, p - a))
        last += (r - last + 180) % 360 - 180
        aim.append(last)
    turn = s.anim([(i * pc, f"transform:rotate({n(r)}deg)") for i, r in enumerate(aim)], dur, base=f"transform:rotate({n(aim[rest])}deg)")
    scan = s.anim([(0, "opacity:.9"), (70, "opacity:.15"), (100, "opacity:.9")], 1.4)
    spin = s.anim([(0, "transform:rotate(0)"), (100, "transform:rotate(360deg)")], .5)
    lock = s.anim([(0, "transform:scale(1)"), (50, "transform:scale(1.12)"), (100, "transform:scale(1)")], 1.4, "ease-in-out")
    rotors = "".join(f'<g transform="translate({a} {b})"><circle r="8" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="1.8"/><path class="{spin}" stroke="{c["ink"]}" stroke-width="2" d="M-6 0H6"/></g>' for a in (-12, 12) for b in (-12, 12))
    rays = "".join(f"M{n(27 * math.cos(a))} {n(27 * math.sin(a))}L{n(37 * math.cos(a))} {n(37 * math.sin(a))}" for a in (i * math.pi / 6 for i in range(2, 11)))
    s.over.append(f'<g class="{go(trail)}"><g class="{turn}"><path fill="{s.acc}" fill-opacity=".16" d="M14 0L{gap + 14} -26V26z"/><path stroke="{s.acc}" stroke-width="1.6" stroke-dasharray="4 4" d="M22 0H{gap - 16}"/>'
                  f'<path class="{scan}" stroke="{c["soft"]}" stroke-width="2.4" stroke-linecap="round" d="{rays}"/><path stroke="{c["ink"]}" stroke-width="3" d="M-12 -12L12 12M-12 12L12 -12"/>{rotors}<rect x="-6" y="-5" width="14" height="10" rx="3" fill="{c["ink"]}"/></g></g>')
    s.over.append(f'<g class="{go(walk)}"><ellipse rx="6" ry="10" fill="{c["ink"]}"/><circle r="5.5" fill="{s.acc}" stroke="{c["bg"]}" stroke-width="1.5"/>'
                  f'<path class="{lock}" fill="none" stroke="{s.acc}" stroke-width="2.4" d="M-17 -9V-17H-9M9 -17H17V-9M17 9V17H9M-9 17H-17V9"/></g>')
    lead = Path([((0, 0), (0, 16), (x0, y0 - 60), (x0, y0))])
    tail = Path([((x0, y0), (x0, y0 + 60), (0, ROW - 30), (0, ROW))])
    return lead + loop + tail


def art_powerplay(s):
    """Five on four. The line is the puck's route, one pass at a time, into the net."""
    c = s.c
    s.under.append(f'<path fill="{c["fill"]}" d="M36 10H390A46 46 0 0 1 436 56V134A46 46 0 0 1 390 180H36z"/>')
    s.under.append(f'<path fill="none" stroke="{c["soft"]}" stroke-width="2" d="M36 10H390A46 46 0 0 1 436 56V134"/>')
    s.under.append(f'<path stroke="{c["hair"]}" stroke-width="5" d="M72 11V180"/><path stroke="{c["hair"]}" stroke-width="2" d="M398 12V178"/>')
    for y in (52, 138):
        s.under.append(f'<circle cx="318" cy="{y}" r="30" fill="none" stroke="{c["hair"]}" stroke-width="1.6"/><circle cx="318" cy="{y}" r="3" fill="{c["hair"]}"/>')
    s.under.append(f'<path fill="{c["bg"]}" stroke="{c["hair"]}" stroke-width="1.6" d="M398 78A20 20 0 0 0 398 112z"/>')
    route = [(110, 95), (214, 34), (110, 95), (214, 156), (300, 95), (214, 34), (412, 100)]
    p = Path.poly([(0, 0), (0, 95), route[0]], 14) + Path.poly(route, 0) + Path([((412, 100), (446, 112), (452, 180), (390, 180))]) + Path.poly([(390, 180), (0, 180), (0, ROW)], 12)
    dur, f, t = 11, 0, 5
    sched = []
    for i, (x, y) in enumerate(route):
        f = p.near(x, y, f + (.002 if i else 0))
        sched += [(t, f), (t + (6 if i < 5 else 9), f)]
        t += 12 if i < 4 else 15 if i == 4 else 0
    goal = sched[-2][0]
    sched = [(0, sched[0][1])] + sched[:-1] + [(100, sched[-2][1])]
    for i, (x, y) in enumerate([(100, 95), (206, 30), (206, 160), (300, 95), (376, 112)]):
        k = s.anim([(0, "transform:translate(0,0)"), (50, f"transform:translate({(-1) ** i * 4}px,{(i % 3 - 1) * 4}px)"), (100, "transform:translate(0,0)")], 3 + i * .4, "ease-in-out")
        s.over.append(f'<circle class="{k}" cx="{x}" cy="{y}" r="10" fill="{s.acc}" stroke="{c["bg"]}" stroke-width="2"/>')
    for i, (x, y) in enumerate([(166, 76), (166, 114), (340, 66), (340, 124)]):
        dx, dy = 8, 14
        k = s.anim([(0, "transform:translate(0,0)"), (18, f"transform:translate({dx}px,{-dy}px)"), (34, "transform:translate(0,0)"), (46, f"transform:translate({dx}px,{dy}px)"), (62, "transform:translate(0,4px)"), (74, f"transform:translate({dx}px,{-dy}px)"), (100, "transform:translate(0,0)")], dur, "ease-in-out")
        s.over.append(f'<circle class="{k}" cx="{x}" cy="{y}" r="9" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="2.6"/>')
    s.over.append(f'<path fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="2.4" stroke-linejoin="round" d="M398 82H408Q416 82 416 90V100Q416 108 408 108H398z"/>')
    k = s.anim([(0, "opacity:0"), (goal, "opacity:0"), (goal + .5, "opacity:1"), (goal + 12, "opacity:0"), (100, "opacity:0")], dur, base="opacity:0")
    s.over.append(f'<path class="{k}" fill="{s.acc}" d="M398 82H408Q416 82 416 90V100Q416 108 408 108H398z"/>')
    for q in (0, 5):
        k = s.anim([(0, "transform:scale(.3);opacity:0"), (goal + q, "transform:scale(.3);opacity:0"), (goal + q + .4, "transform:scale(.4);opacity:.9"), (goal + q + 11, "transform:scale(1);opacity:0"), (100, "transform:scale(1);opacity:0")], dur, "ease-out", base="transform-origin:408px 96px;opacity:0")
        s.over.append(f'<circle class="{k}" cx="408" cy="96" r="54" fill="none" stroke="{s.acc}" stroke-width="3"/>')
    k = s.follow(p, sched, dur, rest=p.near(170, 60))
    s.over.append(f'<circle class="{k}" r="5.5" fill="{c["ink"]}" stroke="{c["bg"]}" stroke-width="1.6"/>')
    return p


def art_home(s):
    """A voice on the way out, and the day's numbers on the way back."""
    c = s.c
    for i in range(38):
        x = 30 + i * 10.4
        h = 5 + 34 * abs(math.sin(i * .52) * math.sin(i * .19 + .5)) * (.6 + .4 * math.sin(i * 1.9))
        lo, dur = .25 + .3 * abs(math.sin(i * 2.1)), 1.5 + .25 * (i % 4)
        k = s.anim([(0, f"transform:scaleY({n(lo)})"), (30, "transform:scaleY(1)"), (55, f"transform:scaleY({lo * .8 + .2:.2f})"), (78, "transform:scaleY(.85)"), (100, f"transform:scaleY({n(lo)})")], dur, "ease-in-out", round(-i * .11, 2), base="transform-origin:0 44px")
        s.over.append(f'<path class="{k}" stroke="{s.acc}" stroke-width="4" stroke-linecap="round" d="M{n(x)} {n(44 - h)}V{n(44 + h)}"/>')
    ring, dur = 2 * math.pi * 24, 9
    for i, (x, share) in enumerate(((62, .82), (134, .58), (206, .36))):
        s.over.append(f'<circle cx="{x}" cy="140" r="24" fill="{c["bg"]}" stroke="{c["hair"]}" stroke-width="7"/>')
        full, done = n(ring), n(ring * (1 - share))
        k = s.anim([(0, f"stroke-dashoffset:{full}"), (6 + i * 6, f"stroke-dashoffset:{full}"), (28 + i * 6, f"stroke-dashoffset:{done}"), (92, f"stroke-dashoffset:{done}"), (100, f"stroke-dashoffset:{full}")], dur, "ease-in-out", base=f"stroke-dashoffset:{done}")
        s.over.append(f'<circle class="{k}" cx="{x}" cy="140" r="24" fill="none" stroke="{(s.acc, c["ink"], c["soft"])[i]}" stroke-width="7" stroke-dasharray="{full}" transform-origin="{x} 140"/>')
    for i, h in enumerate((22, 34, 28, 44, 38, 52, 30)):
        x = 262 + i * 23
        s.over.append(f'<rect x="{x}" y="{138 - h}" width="15" height="{h}" rx="3" fill="{c["fill"]}" stroke="{c["hair"]}"/>')
        k = s.anim([(0, "transform:scaleY(0)"), (20 + i * 5, "transform:scaleY(0)"), (34 + i * 5, "transform:scaleY(1)"), (92, "transform:scaleY(1)"), (100, "transform:scaleY(0)")], dur, "ease-in-out", base="transform-origin:0 138px")
        s.over.append(f'<rect class="{k}" x="{x}" y="{138 - h * .72:.1f}" width="15" height="{h * .72:.1f}" rx="3" fill="{s.acc}"/>')
    return Path.poly([(0, 0), (0, 44), (436, 44), (436, 140), (0, 140), (0, ROW)], 14)


PROJECTS = [  # file name, title, words, link (None for a private repo), diagram
    ("navis", "NAVIS", "The internal project management platform at MAKE Projects. I'm the sole developer and own the stack.", None, art_navis),
    ("broadway-vision", "Broadway Vision", "An operations app I'm building for a moving and storage company. It covers jobs, crews, live truck locations and storage vaults.", None, art_broadway),
    ("blarkov", "Blarkov", "A top-down extraction shooter for Android. Loot the map and reach an extract, or lose what you carried in.", GH + "blarkov", art_blarkov),
    ("local-ai", "local-ai", "A lab for AI agents on one 12 GB graphics card. Each agent is a card, and playing it costs memory.", GH + "local-ai", art_local),
    ("uav", "Autonomous UAV", "A drone that finds a person on camera and keeps its distance, dodging walls with LIDAR. Built by five of us at SFU.", GH + "Autonomous-UAV-project", art_uav),
    ("powerplay", "PowerPlay", "A game where you coach an NHL power play. In progress, in TypeScript with a Python data pipeline.", GH + "nhlpowerplay", art_powerplay),
    ("home", "Your-life and Personal AI", "One tracks my budget, and my meals from photos. The other is a local-first assistant for voice, tasks and code.", None, art_home),
]
COUNT = len(PROJECTS) + 3


# ---------------------------------------------------------------- strips

def span(i):
    return i / COUNT, (i + 1) / COUNT


def hero(c, wide):
    name, lines = HERO
    size, y, body, lead = (92, 84, 20, 29) if wide else (57, 56, 20, 27)
    rows = [(i, r) for i, ln in enumerate(lines) for r in ([ln] if wide else FONT.wrap(ln, body, 408))]
    text_end = y + 14 + len(rows) * lead
    H = text_end + (192 if wide else 138)
    s = Strip(c, wide, H, span(0))
    w, base, k = s.w, H - 44, 1 if wide else .62
    # The two sharp summits are the Lions, over the North Shore
    shape = [(0, 14), (60, 40), (92, 32), (150, 66), (182, 50), (214, 62), (262, 96), (284, 84), (322, 138), (340, 104), (352, 100), (374, 128), (398, 82), (440, 62), (474, 74),
             (522, 50), (560, 68), (606, 92), (640, 70), (676, 78), (724, 46), (764, 58), (806, 30), (832, 24)]
    ridge = [(x * w / WIDE, base - h * k) for x, h in shape]
    edge = w - 2
    p = Path.poly([*ridge, (edge, base - 14 * k), (edge, H - 24), (SPINE[wide], H - 24), (SPINE[wide], H)], 5 if wide else 3)
    d = " ".join(f"L{n(x)} {n(yy)}" for x, yy in ridge)
    s.lines.append(f'<linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{s.acc}" stop-opacity=".3"/><stop offset="1" stop-color="{s.acc}" stop-opacity="0"/></linearGradient>')
    s.lines.append(f'<path fill="url(#m)" d="M0 {H - 24}{d}L{edge} {n(base - 14 * k)}V{H - 24}z"/>')
    for j, (shift, drop) in enumerate(((46, .68), (-70, .46), (30, .27))):       # nearer ridges, drifting slowly
        pts = [((x + shift) * w / WIDE, base - (h * drop + 5 * math.sin(x / 31 + j)) * k + 7) for x, h in [(-150, 30), (-70, 44), *shape, (900, 40), (990, 20)]]
        cls = s.anim([(0, "transform:translateX(0)"), (50, f"transform:translateX({(-1) ** j * (7 + 4 * j)}px)"), (100, "transform:translateX(0)")], 16 + 4 * j, "ease-in-out")
        s.lines.append(f'<g class="{cls}"><path stroke="{s.acc}" stroke-opacity="{.5 - j * .12:.2f}" stroke-width="1.3" d="{Path.poly(pts, 4).d}"/></g>')
    s.line(p, draw=True)
    # A swell of weight rolls through the name
    grow = lambda at: (lambda i: 560 + 340 * math.exp(-((i - at) / 1.7) ** 2))
    wide_ = lambda at: (lambda i: 100 + 14 * math.exp(-((i - at) / 1.7) ** 2))
    still = FONT.path(name, -3 if wide else -1, y, size, 560, 100)
    frames, m = [(0, still)], 15
    for q in range(m + 1):
        at = -4 + q * (len(name) + 7) / m
        frames.append((4 + q * 46 / m, FONT.path(name, -3 if wide else -1, y, size, grow(at), wide_(at))))
    cls = s.anim([(t, f'd:path("{d}")') for t, d in frames + [(54, still), (100, still)]], 9, delay=1)
    s.words.append(f'<path class="{cls}" fill="{c["ink"]}" d="{still}"/>')
    for j, (i, row) in enumerate(rows):
        s.text(row, 1, y + 14 + (j + 1) * lead - 4, body, c["ink"] if not i else c["soft"], wght=560 if not i else 420)
    return s


def link(c, wide):
    H = 92 if wide else 96
    s = Strip(c, wide, H, span(1))
    x, w, h, size = (0, 246, 50, 20) if wide else (40, 262, 54, 22)
    y, sp = (H - h) / 2, SPINE[wide]
    s.line(Path.poly([(sp, 0), (sp, H)]))
    s.line(Path.poly([(sp, 0), (sp, H / 2), (x + w if wide else x, H / 2)], 14))
    s.words.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{c["ink"]}"/>')
    s.text(LINK[0], x + (w - FONT.width(LINK[0], size, 600)) / 2, H / 2 + size * .35, size, c["bg"], wght=600)
    return s


def project(i, c, wide):
    _, title, words, _, art = PROJECTS[i]
    big, size, lead, tw, tx = (31, 17.5, 26, 350, 0) if wide else (33, 20.5, 29, 376, 38)
    big *= min(1, tw / FONT.width(title, big, 680, 106))
    rows = FONT.wrap(words, size, tw)
    block = 34 + len(rows) * lead
    k, pad = SCALE[wide], 22
    H = ROW + pad if wide else round(ROW * k) + block + 40
    s = Strip(c, wide, H, span(i + 2))
    sp = SPINE[wide]
    p = art(s).map(k, sp)
    assert p.segs[0][0] == (sp, 0) and p.segs[-1][3] == (sp, ROW * k), f"{title}: the line must run from (0, 0) to (0, ROW)"
    s.line(p + Path.poly([(sp, ROW * k), (sp, H)]))
    y = (ROW - block) / 2 + 26 if wide else ROW * k + 34
    s.text(title, tx - 1, y, big, c["ink"], wght=680, wdth=106)
    for j, row in enumerate(rows):
        s.text(row, tx, y + 34 + j * lead, size, c["soft"])
    return s


def stack(c, wide):
    H = 160 if wide else 30 + 40 * len(STACK)
    s = Strip(c, wide, H, span(COUNT - 1))
    sp, size = SPINE[wide], 19 if wide else 22
    for i, name in enumerate(STACK):
        if wide:
            x, y = 58 + i * 146, 108
            s.line(Path([((sp, 0), (sp, 62), (x, 40), (x, y))]))
            s.text(name, x - FONT.width(name, size, 560) / 2, y + 36, size, c["ink"], wght=560)
        else:
            x, y = 52, 34 + i * 40
            s.line(Path.poly([(sp, 0), (sp, y), (x, y)], 12))
            s.text(name, x + 18, y + 8, size, c["ink"], wght=560)
        s.words.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{c["bg"]}" stroke="{s.end if not wide else blend(c["line"], .98)}" stroke-width="3"/>')
    return s


# ---------------------------------------------------------------- README

SMALL = ["(max-width: 600px)", "(min-width: 768px) and (max-width: 920px)"]


def picture(name, alt, href=None):
    """GitHub swaps the sources by theme. #still asks for the motionless version."""
    out = ["<picture>"]
    for motion in ("(prefers-reduced-motion: reduce)", None):
        for narrow in (True, False):
            for theme in ("dark", "light"):
                rest = [q for q in (motion, "(prefers-color-scheme: dark)" if theme == "dark" else None) if q]
                media = ", ".join(" and ".join([m, *rest]) for m in SMALL) if narrow else " and ".join(rest)
                if media:
                    out.append(f'<source media="{media}" srcset="assets/{name}-{theme}{"-narrow" if narrow else ""}.svg{"#still" if motion else ""}">')
    out += [f'<img align="top" width="100%" src="assets/{name}-light.svg" alt="{alt}">', "</picture>"]
    pic = "\n".join(out)
    return f'<a href="{href}">{pic}</a>' if href else pic


def main():
    strips = [("intro", hero, f"{HERO[0]}. {'. '.join(HERO[1])}.", None), ("linkedin", link, LINK[0], LINK[1])]
    strips += [(p[0], lambda c, w, i=i: project(i, c, w), f"{p[1]}: {p[2]}", p[3]) for i, p in enumerate(PROJECTS)]
    strips += [("stack", stack, f"Built with {', '.join(STACK[:-1])} and {STACK[-1]}.", None)]
    out = os.path.join(ROOT, "assets")
    os.makedirs(out, exist_ok=True)
    for old in glob.glob(os.path.join(out, "*.svg")):
        os.remove(old)
    for name, draw, _, _ in strips:
        for c in (LIGHT, DARK):
            for wide in (True, False):
                with open(os.path.join(out, f"{name}-{c['name']}{'' if wide else '-narrow'}.svg"), "w") as f:
                    f.write(draw(c, wide).svg())
    readme = os.path.join(ROOT, "README.md")
    with open(readme) as f:
        rest = f.read()
    rest = rest[rest.index("## Contributions"):]       # everything from here down is edited by hand
    with open(readme, "w") as f:
        f.write("<!-- Generated down to Contributions. Edit art/build.py, then run: python art/build.py -->\n<p>"
                + "".join(picture(name, alt, href) for name, _, alt, href in strips) + "</p>\n\n" + rest)


if __name__ == "__main__":
    main()
