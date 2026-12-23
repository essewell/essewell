"""Tiny pixel-art toolkit: draw on a cell grid, get a compact animated SVG back."""
import os
import random

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

CELL = 4  # SVG units per pixel-art cell
HERE = os.path.dirname(os.path.abspath(__file__))


class Font:
    def __init__(self, file, **axes):
        self.tt = TTFont(os.path.join(HERE, "fonts", file))
        self.glyphs = self.tt.getGlyphSet(location=axes or None)
        self.cmap = self.tt.getBestCmap()
        self.upm = self.tt["head"].unitsPerEm

    def width(self, s, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in s) * size / self.upm

    def path(self, s, x, y, size):
        """Outline `s`. Text ships as paths, so no viewer needs the font."""
        k, d = size / self.upm, ""
        for c in s:
            if ord(c) not in self.cmap:
                raise ValueError(f"{c!r} is not in the font")
            g = self.glyphs[self.cmap[ord(c)]]
            pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            d += pen.getCommands()
            x += g.width * k
        return d


DISPLAY = Font("Jersey15-Regular.ttf")
BODY = Font("AtkinsonHyperlegibleNext.ttf", wght=500)


def wrap(s, size, max_w, font=BODY):
    lines, cur = [], ""
    for word in s.split():
        t = f"{cur} {word}".strip()
        if cur and font.width(t, size) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + [cur]


class Layer:
    """One grid of coloured cells, optionally animated as a unit."""

    def __init__(self, ox=0, oy=0):
        self.px, self.ox, self.oy = {}, ox, oy

    def r(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.p(i, j, c)

    def p(self, x, y, c):
        k = (x + self.ox, y + self.oy)
        if c is None:
            self.px.pop(k, None)
        else:
            self.px[k] = c

    def spr(self, x, y, art, pal):
        for j, row in enumerate(art.strip("\n").split("\n")):
            for i, ch in enumerate(row):
                if ch in pal:
                    self.p(x + i, y + j, pal[ch])

    def disc(self, cx, cy, rad, c):
        n = int(rad) + 1
        for j in range(-n, n + 1):
            for i in range(-n, n + 1):
                if i * i + j * j <= rad * rad:
                    self.p(cx + i, cy + j, c)

    def line(self, x0, y0, x1, y1, c, dash=0):
        n = max(abs(x1 - x0), abs(y1 - y0)) or 1
        for t in range(n + 1):
            if not dash or t % (2 * dash) < dash:
                self.p(round(x0 + (x1 - x0) * t / n), round(y0 + (y1 - y0) * t / n), c)

    def svg(self):
        runs = {}
        for (x, y), c in self.px.items():
            runs.setdefault((c, y), []).append(x)
        rects = {}
        for (c, y), xs in runs.items():
            xs.sort()
            s = prev = xs[0]
            for x in xs[1:] + [None]:
                if x is None or x != prev + 1:
                    rects.setdefault(c, {}).setdefault((s, prev - s + 1), []).append(y)
                    s = x
                prev = x
        out = ""
        for c, cols in rects.items():
            d = ""
            for (x, w), ys in cols.items():
                ys.sort()
                s = prev = ys[0]
                for y in ys[1:] + [None]:
                    if y is None or y != prev + 1:
                        d += f"M{x} {s}h{w}v{prev - s + 1}h-{w}z"
                        s = y
                    prev = y
            out += f'<path fill="{c}" d="{d}"/>'
        return out


class Scene:
    def __init__(self, w, h, seed=1):
        self.w, self.h = w, h
        self.body, self.css, self.n = [], [], 0
        self.rnd = random.Random(seed)

    def add(self, layer, cls=""):
        self.body.append(f'<g class="{cls}">{layer.svg()}</g>' if cls else layer.svg())

    def raw(self, s):
        self.body.append(s)

    def dither(self, y, c, x=0, w=None):
        """A half-tone row, drawn as a dashed line so it costs almost nothing."""
        self.raw(f'<path d="M{x + y % 2} {y + .5}H{x + (w or self.w)}" stroke="{c}" stroke-dasharray="1 1"/>')

    def anim(self, frames, dur, ease="linear", delay=0, once=False):
        """frames: [(percent, css)]. Returns a class name."""
        self.n += 1
        k = f"a{self.n}"
        kf = "".join(f"{p:g}%{{{css}}}" for p, css in frames)
        tail = "1 backwards" if once else "infinite"
        self.css.append(f"@keyframes {k}{{{kf}}}.{k}{{animation:{k} {dur}s {ease} {delay}s {tail}}}")
        return k

    def move(self, pts, dur, steps=None, delay=0):
        """pts: [(percent, dx, dy)] in cells, snapped to `steps` per leg."""
        fr = [(p, f"transform:translate({x}px,{y}px)") for p, x, y in pts]
        return self.anim(fr, dur, f"steps({steps})" if steps else "linear", delay)

    def show(self, a, b, dur, delay=0):
        """Visible only from a% to b% of the loop. Hidden when motion is off if a > 0."""
        fr = [(0, f"opacity:{int(a == 0)}"), (a, "opacity:1"), (b, "opacity:0"), (100, f"opacity:{int(a == 0)}")]
        fr = [f for i, f in enumerate(fr) if not (i == 0 and a == 0)]
        k = self.anim(fr, dur, "step-end", delay)
        self.css.append(f".{k}{{opacity:{int(a == 0)}}}")
        return k

    def text(self, s, x, y, size, fill, font=BODY, cls=""):
        """x, y, size are in SVG units, not cells."""
        p = f'<path transform="scale({1 / CELL})" fill="{fill}" shape-rendering="auto" d="{font.path(s, x, y, size)}"/>'
        self.raw(f'<g class="{cls}">{p}</g>' if cls else p)

    def svg(self):
        # Pages ask for the motionless version with file.svg#still
        off = "*{animation:none!important}"
        css = "".join(self.css) + f"@media (prefers-reduced-motion:reduce){{{off}}}svg:target {off}"
        return (
            f'<svg id="still" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w * CELL} {self.h * CELL}" '
            f'width="{self.w * CELL}" height="{self.h * CELL}"><style>{css}</style>'
            f'<g transform="scale({CELL})" shape-rendering="crispEdges">{"".join(self.body)}</g></svg>\n'
        )


def mix(a, b, t):
    pa, pb = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))
