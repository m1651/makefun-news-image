#!/usr/bin/env python3
"""World news of Saturday 5 December 2026, drawn as a newspaper front page.

Standard library only: no network, no Pillow. The image is rasterised by hand
into an RGB buffer and written out as a PNG with zlib. Every run produces
byte-identical output, because the drawing is fully deterministic.

Run:  python3 main.py        (writes /output/entry.png, or $MAKEFUN_OUTPUT_DIR)
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- colours
PAPER = (247, 243, 234)
INK = (18, 18, 20)
NAVY = (16, 32, 61)
NAVY_LT = (30, 52, 92)
RED = (178, 34, 34)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
PANEL = (255, 255, 255)
PANEL_LINE = (190, 184, 170)
GREY = (96, 94, 88)
ORANGE = (247, 147, 26)
TEAL = (0, 122, 110)
GREEN = (46, 125, 50)
BLUE = (31, 92, 168)
LIGHT_GREY = (228, 224, 214)

# ------------------------------------------------- 5x7 bitmap font (hand drawn)
# Each glyph is 7 rows of 5 bits, "1" = ink.  Written out by hand for this
# entry; lowercase letters sit on the same 7-row grid with descenders.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    'q': ("00000", "00000", "01101", "10011", "01111", "00001", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    '^': ("00100", "01010", "00000", "00000", "00000", "00000", "00000"),
}


def text_width(text, scale):
    """Pixel width of text drawn at the given scale (6 px per char cell)."""
    return len(text) * 6 * scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width px."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def _set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        """Bresenham line with a square brush of thickness t."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = t // 2
        while True:
            self.rect(x0 - half, y0 - half, t, t, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self._set(xx, yy, color)
                else:
                    if abs(d2 - r * r) <= r:
                        self._set(xx, yy, color)

    def disc(self, cx, cy, r, color):
        self.circle(cx, cy, r, color, fill=True)

    def ring(self, cx, cy, r, color, t=2):
        for k in range(t):
            self.circle(cx, cy, r - k, color, fill=False)

    def triangle(self, pts, color):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                for xx in range(int(min(xs)), int(max(xs)) + 1):
                    self._set(xx, yy, color)

    def text(self, x, y, s, scale, color, bold=False):
        """Draw text; returns the x just past the last character."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
                        if bold:
                            self.rect(cx + col * scale + 1, y + row * scale,
                                      scale, scale, color)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, s, scale, color, bold=False):
        w = text_width(s, scale)
        self.text(cx - w // 2, y, s, scale, color, bold)


# ---------------------------------------------------------------- PNG output
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ------------------------------------------------------------- drawn icons
def draw_globe(c, cx, cy, r, color, bg):
    """A simple wireframe globe: disc, meridians, parallels."""
    c.disc(cx, cy, r, color)
    c.disc(cx, cy, r - 3, bg)
    c.ring(cx, cy, r, color, 3)
    c.line(cx - r, cy, cx + r, cy, color, 2)
    for k in (-1, 1):
        c.line(cx + k * r // 2, cy - r + 3, cx + k * r // 2, cy + r - 3,
               color, 2)
    # meridian ellipse approximated with two arcs of straight segments
    import math
    for sgn in (-1, 1):
        prev = None
        for a in range(-90, 91, 6):
            rad = math.radians(a)
            x = cx + int(sgn * r * 0.55 * math.cos(rad))
            y = cy + int(r * math.sin(rad))
            if prev is not None:
                c.line(prev[0], prev[1], x, y, color, 2)
            prev = (x, y)


def draw_scales(c, x, y, s, color):
    """Scales of justice, s = overall height in px."""
    top = y
    beam_y = top + int(s * 0.28)
    c.line(x + s // 2, top, x + s // 2, top + s, color, 3)
    c.line(x, beam_y, x + s, beam_y, color, 3)
    c.disc(x + s // 2, top, 4, color)
    for side in (0, s):
        cx = x + side
        c.line(cx, beam_y, cx, beam_y + int(s * 0.30), color, 2)
        c.line(cx - int(s * 0.16), beam_y + int(s * 0.30),
               cx + int(s * 0.16), beam_y + int(s * 0.30), color, 3)
        c.line(cx - int(s * 0.16), beam_y + int(s * 0.30),
               cx, beam_y + int(s * 0.55), color, 2)
        c.line(cx + int(s * 0.16), beam_y + int(s * 0.30),
               cx, beam_y + int(s * 0.55), color, 2)
    c.rect(x, top + s - 4, s, 5, color)


def draw_chart_down(c, x, y, w, h, color):
    """A falling line chart with axes and arrowhead."""
    c.line(x, y + h, x + w, y + h, color, 3)
    c.line(x, y, x, y + h, color, 3)
    pts = [(x + 8, y + 14), (x + w // 3, y + 30), (x + 2 * w // 3, y + 48),
           (x + w - 26, y + h - 18), (x + w - 8, y + h - 8)]
    for a, b in zip(pts, pts[1:]):
        c.line(a[0], a[1], b[0], b[1], RED, 5)
    ex, ey = pts[-1]
    c.line(ex, ey, ex - 14, ey - 2, RED, 5)
    c.line(ex, ey, ex - 2, ey - 14, RED, 5)
    for (px, py) in pts:
        c.disc(px, py, 5, RED)


def draw_burst(c, cx, cy, r, color):
    """Explosion / blast starburst."""
    import math
    for k in range(12):
        a = math.radians(k * 30)
        x2 = cx + int(r * math.cos(a))
        y2 = cy + int(r * math.sin(a))
        c.line(cx, cy, x2, y2, color, 4)
    c.disc(cx, cy, r // 3, color)


def draw_chessboard(c, x, y, cell, color_a, color_b):
    """An 8x8 board with one piece on it."""
    size = cell * 8
    c.rect(x - 3, y - 3, size + 6, size + 6, color_a)
    for row in range(8):
        for col in range(8):
            if (row + col) % 2 == 0:
                c.rect(x + col * cell, y + row * cell, cell, cell, color_b)
    # one piece: a disc on a dark square, with a white centre dot
    px, py = x + 4 * cell + cell // 2, y + 3 * cell + cell // 2
    c.disc(px, py, cell // 2 + 2, color_b)
    c.disc(px, py, 2, color_a)


def draw_dome(c, x, y, w, h, color):
    """A parliament dome: semicircle roof, columns, base."""
    import math
    cx = x + w // 2
    r = w // 2
    for a in range(0, 181, 4):
        rad = math.radians(a)
        px = cx + int(r * math.cos(rad))
        py = y + int(h * 0.45) - int(r * 0.9 * math.sin(rad))
        c.disc(px, py, 3, color)
    c.rect(x, y + int(h * 0.45), w, 4, color)
    for k in range(5):
        colx = x + 6 + k * (w - 12) // 4
        c.rect(colx, y + int(h * 0.45) + 6, 5, int(h * 0.4), color)
    c.rect(x, y + h - 6, w, 6, color)


def draw_pin(c, cx, cy, r, color):
    """Map pin with a dot."""
    c.disc(cx, cy - r // 3, r, color)
    c.triangle([(cx - r, cy - r // 3), (cx + r, cy - r // 3),
                (cx, cy + r)], color)
    c.disc(cx, cy - r // 3, r // 3, WHITE)


# ------------------------------------------------------------ panel helpers
def panel(c, x, y, w, h, accent):
    c.rect(x, y, w, h, PANEL)
    c.rect(x, y, w, 6, accent)
    c.rect(x, y, w, 2, PANEL_LINE)
    c.rect(x, y + h - 2, w, 2, PANEL_LINE)
    c.rect(x, y, 2, h, PANEL_LINE)
    c.rect(x + w - 2, y, 2, h, PANEL_LINE)


def kicker(c, x, y, label, color):
    c.text(x, y, label, 2, color, bold=True)


def body_lines(c, x, y, text, scale, max_w, color, leading=None):
    if leading is None:
        leading = 7 * scale + 7
    lines = wrap_text(text, scale, max_w)
    yy = y
    for line in lines:
        c.text(x, yy, line, scale, color)
        yy += leading
    return yy


# ------------------------------------------------------------------- layout
def build():
    c = Canvas(W, H, PAPER)

    # ---- masthead ------------------------------------------------------
    c.rect(0, 0, W, 140, NAVY)
    c.hline(0, 140, W, GOLD, 4)
    draw_globe(c, 72, 70, 46, GOLD, NAVY)
    c.text(140, 18, "THE WORLD TODAY", 7, WHITE, bold=True)
    c.text(140, 80, "SATURDAY 5 DECEMBER 2026", 4, GOLD, bold=True)
    c.text(140, 114, "One day. One page. The world in brief.", 2, (200, 205, 220))
    c.text(830, 24, "WORLD", 3, WHITE, bold=True)
    c.text(830, 52, "NEWS", 3, WHITE, bold=True)
    c.text(830, 88, "5 DEC 2026", 2, GOLD, bold=True)

    # ---- lead story: Fort Hood execution --------------------------------
    lx, ly, lw, lh = 24, 152, 976, 204
    panel(c, lx, ly, lw, lh, RED)
    kicker(c, lx + 20, ly + 16, "LEAD  -  UNITED STATES", RED)
    c.text(lx + 20, ly + 42, "SUPREME COURT CLEARS", 5, INK, bold=True)
    c.text(lx + 20, ly + 78, "FIRING-SQUAD EXECUTION", 5, INK, bold=True)
    draw_scales(c, lx + 812, ly + 38, 130, NAVY)
    body_lines(c, lx + 20, ly + 116,
               "Nidal Hasan, who killed 13 at Fort Hood in 2009, is to be "
               "executed today - the military's first execution since 1961.",
               3, 760, INK, leading=26)

    # ---- row 2: Bitcoin | Lebanon ---------------------------------------
    ry, rh = 368, 256
    # Bitcoin: text column left, chart in the right-hand icon column
    bx, bw = 24, 482
    panel(c, bx, ry, bw, rh, ORANGE)
    kicker(c, bx + 18, ry + 18, "MARKETS", ORANGE)
    c.text(bx + 18, ry + 44, "BITCOIN SLIDES", 4, INK, bold=True)
    c.text(bx + 18, ry + 74, "BELOW $50,000", 4, INK, bold=True)
    draw_chart_down(c, bx + 370, ry + 36, 96, 76, INK)
    body_lines(c, bx + 18, ry + 118,
               "Bitcoin hit a two-year low as fears grew that AI could break "
               "the encryption securing it.",
               3, 446, INK)
    # Lebanon
    lx2, lw2 = 518, 482
    panel(c, lx2, ry, lw2, rh, TEAL)
    kicker(c, lx2 + 18, ry + 18, "MIDDLE EAST  -  LEBANON", TEAL)
    c.text(lx2 + 18, ry + 44, "GRENADE ATTACK", 4, INK, bold=True)
    c.text(lx2 + 18, ry + 74, "IN BEIRUT", 4, INK, bold=True)
    draw_burst(c, lx2 + 415, ry + 72, 38, RED)
    draw_pin(c, lx2 + 380, ry + 88, 13, TEAL)
    body_lines(c, lx2 + 18, ry + 118,
               "A grenade and gunfire hit an army patrol near Beirut airport "
               "amid Hezbollah protests.",
               3, 446, INK)

    # ---- row 3: Chess | India -------------------------------------------
    ry3, rh3 = 636, 256
    # Chess
    cx3, cw3 = 24, 482
    panel(c, cx3, ry3, cw3, rh3, BLUE)
    kicker(c, cx3 + 18, ry3 + 18, "SPORT  -  CHESS", BLUE)
    c.text(cx3 + 18, ry3 + 44, "GUKESH HELD AS", 4, INK, bold=True)
    c.text(cx3 + 18, ry3 + 74, "SINDAROV LEADS", 4, INK, bold=True)
    draw_chessboard(c, cx3 + 368, ry3 + 36, 9, INK, WHITE)
    body_lines(c, cx3 + 18, ry3 + 118,
               "Game 9 ended in a 41-move draw. Sindarov still leads Gukesh "
               "by two points.",
               3, 446, INK)
    # India
    ix3, iw3 = 518, 482
    panel(c, ix3, ry3, iw3, rh3, GREEN)
    kicker(c, ix3 + 18, ry3 + 18, "ASIA  -  INDIA", GREEN)
    c.text(ix3 + 18, ry3 + 44, "INDIA PASSES", 4, INK, bold=True)
    c.text(ix3 + 18, ry3 + 74, "WOMEN'S QUOTA", 4, INK, bold=True)
    draw_dome(c, ix3 + 360, ry3 + 40, 100, 68, GREEN)
    body_lines(c, ix3 + 18, ry3 + 118,
               "Parliament approved 33% of seats for women and a bigger Lok "
               "Sabha, up to 850 seats.",
               3, 446, INK)

    # ---- also today strip ------------------------------------------------
    sy, sh = 904, 72
    c.rect(24, sy, 976, sh, NAVY)
    c.text(44, sy + 10, "ALSO TODAY", 2, GOLD, bold=True)
    body_lines(c, 44, sy + 30,
               "Cricket: Andhra and Baroda reach the Syed Mushtaq Ali Trophy "
               "final. Trump backs Nvidia chief Jensen Huang. World Soil Day "
               "and Volunteer Day today.",
               2, 936, (225, 228, 235), leading=18)

    # ---- footer ----------------------------------------------------------
    c.text_centred(W // 2, 990, "World news of Saturday 5 December 2026, "
                   "drawn from the day's reporting.", 2, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    canvas = build()
    write_png(canvas, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
