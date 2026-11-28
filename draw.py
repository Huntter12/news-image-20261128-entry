# draw.py — stdlib-only drawing kit for the news front page.
# Pure Python: RGB canvas, supersampled stroke text, PNG encoder.
# Written fresh in this session for news-image-20261128 v2.
import math
import struct
import zlib


# ---------------------------------------------------------------- PNG output
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, rgb, width, height):
    """rgb: bytes-like, width*height*3, rows top to bottom. Filter 0 rows."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", comp)
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ---------------------------------------------------------------- canvas
SS = 2  # supersample factor


class Canvas:
    def __init__(self, width, height, paper):
        self.w = width
        self.h = height
        self.sw = width * SS
        self.sh = height * SS
        self.buf = bytearray(self.sw * self.sh * 3)
        self.fill_rect(0, 0, width, height, paper)

    def _set(self, x, y, rgb):
        if 0 <= x < self.sw and 0 <= y < self.sh:
            i = (y * self.sw + x) * 3
            self.buf[i] = rgb[0]
            self.buf[i + 1] = rgb[1]
            self.buf[i + 2] = rgb[2]

    def fill_rect(self, x, y, w, h, rgb):
        x0 = max(0, int(round(x * SS)))
        y0 = max(0, int(round(y * SS)))
        x1 = min(self.sw, int(round((x + w) * SS)))
        y1 = min(self.sh, int(round((y + h) * SS)))
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(rgb) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.sw + x0) * 3
            self.buf[i:i + len(row)] = row

    def disc(self, cx, cy, r, rgb):
        """Filled disc, centre/radius in final-page px (scaled by SS)."""
        cx *= SS
        cy *= SS
        r *= SS
        ri = int(math.ceil(r))
        cx0 = int(round(cx))
        cy0 = int(round(cy))
        for dy in range(-ri, ri + 1):
            dx = int(math.sqrt(max(0.0, r * r - dy * dy)))
            yy = cy0 + dy
            if yy < 0 or yy >= self.sh:
                continue
            xx0 = max(0, cx0 - dx)
            xx1 = min(self.sw - 1, cx0 + dx)
            if xx1 < xx0:
                continue
            i = (yy * self.sw + xx0) * 3
            n = (xx1 - xx0 + 1) * 3
            self.buf[i:i + n] = bytes(rgb) * (xx1 - xx0 + 1)

    def line(self, x0, y0, x1, y1, width, rgb):
        """Thick line with round caps; width in final-page px."""
        dx = x1 - x0
        dy = y1 - y0
        length = math.hypot(dx, dy)
        r = width / 2.0
        if length < 0.001:
            self.disc(x0, y0, r, rgb)
            return
        step = max(0.35, r * 0.6)
        n = max(1, int(length / step))
        for k in range(n + 1):
            t = k / n
            self.disc(x0 + dx * t, y0 + dy * t, r, rgb)

    def polyline(self, points, width, rgb):
        for a, b in zip(points, points[1:]):
            self.line(a[0], a[1], b[0], b[1], width, rgb)

    def polygon(self, points, rgb):
        """Filled polygon (scanline fill), points in final-page px."""
        pts = [(p[0] * SS, p[1] * SS) for p in points]
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.sh - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for yy in range(y0, y1 + 1):
            xs = []
            for k in range(n):
                x0, y0p = pts[k]
                x1, y1p = pts[(k + 1) % n]
                if (y0p <= yy < y1p) or (y1p <= yy < y0p):
                    t = (yy - y0p) / (y1p - y0p)
                    xs.append(x0 + t * (x1 - x0))
            if len(xs) < 2:
                continue
            xs.sort()
            for a, b in zip(xs[0::2], xs[1::2]):
                xx0 = max(0, int(math.ceil(a)))
                xx1 = min(self.sw - 1, int(math.floor(b)))
                if xx1 < xx0:
                    continue
                i = (yy * self.sw + xx0) * 3
                self.buf[i:i + (xx1 - xx0 + 1) * 3] = bytes(rgb) * (xx1 - xx0 + 1)

    def circle(self, cx, cy, r, rgb):
        self.disc(cx, cy, r, rgb)

    def ring(self, cx, cy, r, width, rgb):
        """Circle outline: draw outer disc then inner disc of paper? No —
        outline by stamping discs along the circumference."""
        steps = max(24, int(2 * math.pi * r * SS))
        for k in range(steps):
            a = 2 * math.pi * k / steps
            self.disc(cx + r * math.cos(a), cy + r * math.sin(a), width / 2.0, rgb)

    def downsample(self):
        """Return RGB bytes at final resolution (2x2 box average)."""
        out = bytearray(self.w * self.h * 3)
        sw = self.sw
        buf = self.buf
        for y in range(self.h):
            for x in range(self.w):
                i00 = ((2 * y) * sw + 2 * x) * 3
                i01 = i00 + 3
                i10 = ((2 * y + 1) * sw + 2 * x) * 3
                i11 = i10 + 3
                o = (y * self.w + x) * 3
                out[o] = (buf[i00] + buf[i01] + buf[i10] + buf[i11]) // 4
                out[o + 1] = (buf[i00 + 1] + buf[i01 + 1] + buf[i10 + 1] + buf[i11 + 1]) // 4
                out[o + 2] = (buf[i00 + 2] + buf[i01 + 2] + buf[i10 + 2] + buf[i11 + 2]) // 4
        return bytes(out)


# ---------------------------------------------------------------- stroke font
# Glyphs are polylines on a 5-wide grid. Cap height is 6 units (y 0..6),
# baseline y=6, descenders reach y=8. Lowercase x-height is y 2..6.
# Each glyph: list of strokes; each stroke: list of (x, y) points.
FONT = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(1, 4), (3, 4)]],
    "B": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (3, 2), (0, 2)],
          [(0, 2), (3, 2), (4, 3), (4, 5), (3, 6), (0, 6)]],
    "C": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5)]],
    "D": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (4, 5), (3, 6), (0, 6)]],
    "E": [[(0, 0), (0, 6)], [(0, 0), (4, 0)], [(0, 3), (3, 3)], [(0, 6), (4, 6)]],
    "F": [[(0, 0), (0, 6)], [(0, 0), (4, 0)], [(0, 3), (3, 3)]],
    "G": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 3)],
          [(4, 3), (2, 3)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(2, 0), (2, 6)], [(0, 0), (4, 0)], [(0, 6), (4, 6)]],
    "J": [[(4, 0), (4, 5), (3, 6), (1, 6), (0, 5)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (0, 3.5)], [(1.5, 3), (4, 6)]],
    "L": [[(0, 0), (0, 6)], [(0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0)], [(0, 0), (2, 3), (4, 0)], [(4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0)], [(0, 0), (4, 6)], [(4, 6), (4, 0)]],
    "O": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)]],
    "P": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (3, 2), (0, 2)]],
    "Q": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)],
          [(2.5, 4), (4.5, 6.5)]],
    "R": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (3, 2), (0, 2)],
          [(2, 2), (4, 6)]],
    "S": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 2.5), (1, 3.5), (3, 3.5),
           (4, 4.5), (4, 5), (3, 6), (1, 6), (0, 5)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "W": [[(0, 0), (1, 6), (2, 3), (3, 6), (4, 0)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "Y": [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    "Z": [[(0, 0), (4, 0)], [(4, 0), (0, 6)], [(0, 6), (4, 6)]],
    "a": [[(4, 2.5), (3, 2), (1, 2), (0, 3), (0, 5), (1, 6), (3, 6), (4, 5)],
          [(4, 2), (4, 6)]],
    "b": [[(0, 0), (0, 6)], [(0, 3), (3, 3), (4, 4), (3, 6), (0, 6)]],
    "c": [[(4, 3), (3, 2), (1, 2), (0, 3), (0, 5), (1, 6), (3, 6), (4, 5)]],
    "d": [[(4, 0), (4, 6)],
          [(1, 2), (3, 2), (4, 3), (4, 5), (3, 6), (1, 6), (0, 5), (0, 3), (1, 2)]],
    "e": [[(0, 3), (4, 3)], [(4, 4), (3, 5.5), (1, 6), (0, 5), (0, 3),
           (1, 2), (3, 2), (4, 3)]],
    "f": [[(3, 1), (2, 0), (2, 6)], [(0, 2), (3, 2)]],
    "g": [[(4, 2.5), (3, 2), (1, 2), (0, 3), (0, 5), (1, 6), (3, 6), (4, 5)],
          [(4, 5), (4, 7), (3, 8), (1, 8), (0, 7)]],
    "h": [[(0, 0), (0, 6)], [(0, 3), (1, 2), (3, 2), (4, 3), (4, 6)]],
    "i": [[(2, 2), (2, 6)], [(2, 0), (2, 0)]],
    "j": [[(3, 2), (3, 7), (2, 8), (0, 8)], [(3, 0), (3, 0)]],
    "k": [[(0, 0), (0, 6)], [(4, 2), (0, 4)], [(1.5, 4), (4, 6)]],
    "l": [[(2, 0), (2, 6)]],
    "m": [[(0, 2), (0, 6)], [(0, 2), (1, 2), (2, 3), (2, 6)],
          [(2, 3), (3, 2), (4, 3), (4, 6)]],
    "n": [[(0, 2), (0, 6)], [(0, 2), (1, 2), (3, 2), (4, 3), (4, 6)]],
    "o": [[(1, 2), (3, 2), (4, 3), (4, 5), (3, 6), (1, 6), (0, 5), (0, 3), (1, 2)]],
    "p": [[(0, 2), (0, 8)], [(0, 3), (3, 3), (4, 4), (3, 6), (0, 6)]],
    "q": [[(4, 2), (4, 8)],
          [(1, 2), (3, 2), (4, 3), (4, 5), (3, 6), (1, 6), (0, 5), (0, 3), (1, 2)]],
    "r": [[(0, 2), (0, 6)], [(0, 3), (1, 2), (3, 2), (4, 3)]],
    "s": [[(4, 3), (3, 2), (1, 2), (0, 3), (1, 4), (3, 4), (4, 5),
           (3, 6), (1, 6), (0, 5)]],
    "t": [[(1, 0), (2, 0), (2, 6), (3, 6)], [(0, 3), (3, 3)]],
    "u": [[(0, 2), (0, 5), (1, 6), (3, 6), (4, 5), (4, 2)]],
    "v": [[(0, 2), (2, 6), (4, 2)]],
    "w": [[(0, 2), (1, 6), (2, 4), (3, 6), (4, 2)]],
    "x": [[(0, 2), (4, 6)], [(4, 2), (0, 6)]],
    "y": [[(0, 2), (2, 6), (4, 2)], [(2, 6), (2, 8), (1, 8)]],
    "z": [[(0, 2), (4, 2)], [(4, 2), (0, 6)], [(0, 6), (4, 6)]],
    "0": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)]],
    "1": [[(1, 1), (2, 0)], [(2, 0), (2, 6)], [(0, 6), (4, 6)]],
    "2": [[(0, 1), (1, 0), (3, 0), (4, 1), (4, 3), (0, 6), (4, 6)]],
    "3": [[(0, 1), (1, 0), (3, 0), (4, 1), (4, 2.5), (2, 3)],
          [(2, 3), (4, 3), (4, 5), (3, 6), (1, 6), (0, 5)]],
    "4": [[(3, 0), (0, 3), (3, 3)], [(3, 0), (3, 6)]],
    "5": [[(4, 0), (0, 0), (0, 2), (3, 2), (4, 3), (4, 5), (3, 6), (1, 6), (0, 5)]],
    "6": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5),
           (4, 4), (3, 3), (1, 3), (0, 4)]],
    "7": [[(0, 0), (4, 0)], [(4, 0), (1, 6)]],
    "8": [[(1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1, 3), (0, 2), (0, 1), (1, 0)],
          [(1, 3), (3, 3), (4, 4), (4, 5), (3, 6), (1, 6), (0, 5), (0, 4), (1, 3)]],
    "9": [[(1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1, 4), (0, 3), (0, 1), (1, 0)],
          [(4, 1), (4, 6), (3, 6), (2, 6)]],
    ".": [[(2, 6), (2, 6)]],
    ",": [[(2, 6), (2, 7), (1, 8)]],
    ":": [[(2, 1), (2, 1)], [(2, 5), (2, 5)]],
    ";": [[(2, 1), (2, 1)], [(2, 5), (2, 6), (1, 7)]],
    "!": [[(2, 0), (2, 4)], [(2, 6), (2, 6)]],
    "?": [[(1, 1), (2, 0), (3, 0), (4, 1), (4, 2), (3, 3), (2, 3)],
          [(2, 6), (2, 6)]],
    "-": [[(0, 3), (4, 3)]],
    "'": [[(2, 0), (2, 2)]],
    '"': [[(1, 0), (1, 2)], [(3, 0), (3, 2)]],
    "(": [[(3, 0), (2, 1), (2, 5), (3, 6)]],
    ")": [[(1, 0), (2, 1), (2, 5), (1, 6)]],
    "[": [[(3, 0), (1, 0), (1, 6), (3, 6)]],
    "]": [[(1, 0), (3, 0), (3, 6), (1, 6)]],
    "/": [[(4, 0), (0, 6)]],
    "%": [[(1, 0), (1, 1)], [(3, 5), (3, 6)], [(4, 0), (0, 6)]],
    "$": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 2.5), (1, 3.5), (3, 3.5),
           (4, 4.5), (4, 5), (3, 6), (1, 6), (0, 5)], [(2, -1), (2, 7)]],
    "+": [[(2, 1), (2, 5)], [(0, 3), (4, 3)]],
    "=": [[(0, 2), (4, 2)], [(0, 4), (4, 4)]],
    "•": [[(2, 2.5), (2, 3.5)]],
    "·": [[(2, 3), (2, 3)]],
    "°": [[(1, 0), (3, 0), (3, 2), (1, 2), (1, 0)]],
    "—": [[(0, 3), (4, 3)]],
    "–": [[(0, 3), (4, 3)]],
    "~": [[(0, 3), (1, 2), (2, 3), (3, 4), (4, 3)]],
    "’": [[(2, 0), (2, 2)]],
    "“": [[(1, 0), (1, 2)], [(3, 0), (3, 2)]],
    "”": [[(1, 0), (1, 2)], [(3, 0), (3, 2)]],
    "–": [[(0, 3), (4, 3)]],
    "£": [[(3, 1), (2, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6)],
          [(0, 3), (3, 3)], [(0, 6), (3, 6)]],
    "€": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5)],
          [(0, 2), (3, 2)], [(0, 4), (3, 4)]],
    "&": [[(3, 0), (2, 0), (1, 1), (1, 3), (2, 4), (4, 6)],
          [(4, 1), (3, 1), (2, 2), (1, 3), (0, 4), (0, 5), (1, 6), (3, 6), (4, 5)]],
    " ": [],
}

# Advance width in grid units (default 6).
_NARROW = set("ilj.,:;!'’|")
_WIDE = set("mwMW%@&")
_ADVANCE = {}
for _ch in FONT:
    if _ch in _NARROW:
        _ADVANCE[_ch] = 3.5
    elif _ch in _WIDE:
        _ADVANCE[_ch] = 7.0
    elif _ch == " ":
        _ADVANCE[_ch] = 3.5
    else:
        _ADVANCE[_ch] = 6.0


def text_width(text, size):
    """Width in final-page px of text at cap-height `size`."""
    unit = size / 6.0
    total = 0.0
    for ch in text:
        total += _ADVANCE.get(ch, 6.0)
    return total * unit


def draw_text(cv, x, y, text, size, color, weight=0.16, align="left"):
    """Draw text; (x, y) is the top-left of the cap-height box (align left),
    or the anchor point for center/right alignment. Returns width drawn."""
    unit = size / 6.0
    w = text_width(text, size)
    if align == "center":
        x -= w / 2.0
    elif align == "right":
        x -= w
    stroke = max(0.7, size * weight)
    cx = x
    for ch in text:
        strokes = FONT.get(ch)
        if strokes is None:
            ch = "?"
            strokes = FONT["?"]
        for stroke_pts in strokes:
            pts = [(cx + px * unit, y + py * unit) for px, py in stroke_pts]
            cv.polyline(pts, stroke, color)
        cx += _ADVANCE.get(ch, 6.0) * unit
    return w


def wrap_text(text, size, max_width):
    """Greedy word wrap; returns list of lines."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, size) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, text, size, color, max_width, leading=None, weight=0.16):
    """Draw a wrapped paragraph; returns y just below the last line."""
    if leading is None:
        leading = size * 1.45
    for line in wrap_text(text, size, max_width):
        draw_text(cv, x, y, line, size, color, weight=weight)
        y += leading
    return y
