#!/usr/bin/env python3
"""AgentQuest Badge - profile screenshot entry (pure stdlib, deterministic).

Draws a clean 1024x1024 AgentQuest profile card: header, avatar + handle,
drawn badge emblem, check-in streak, full wallet address, and one
first-check-in line. Writes exactly one file: $MAKEFUN_OUTPUT_DIR/entry.png
(falls back to ./entry.png only when the variable is unset).
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = ink. Written fresh for this entry.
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
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "11100"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "00001"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '\u2014': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '\u00b7': ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '%': ("10001", "10010", "00010", "00100", "01000", "10001", "10001"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

# ---------------------------------------------------------------- palette
BG_TOP = (10, 15, 30)
BG_BOT = (17, 27, 48)
CARD = (20, 31, 53)
CARD_EDGE = (52, 74, 106)
GOLD = (245, 184, 30)
GOLD_SOFT = (255, 214, 90)
GOLD_DARK = (176, 128, 10)
WHITE = (240, 244, 250)
MUTED = (150, 165, 186)
DIM = (122, 138, 162)
TEAL = (45, 212, 191)
PANEL = (15, 23, 40)

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def fill_rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def hline(x0, x1, y, c):
    for x in range(max(0, x0), min(W, x1 + 1)):
        px(x, y, c)


def disc(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                px(xx, yy, c)


def ring(cx, cy, r, t, c):
    for yy in range(cy - r - 1, cy + r + 2):
        for xx in range(cx - r - 1, cx + r + 2):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if (r - t) ** 2 < d2 <= r * r:
                px(xx, yy, c)


def round_rect(x, y, w, h, r, c):
    fill_rect(x + r, y, w - 2 * r, h, c)
    fill_rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                   (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
        disc(cx, cy, r, c)


def round_rect_edge(x, y, w, h, r, t, c):
    # border: draw filled rounded rect, then inner one in card colour
    round_rect(x, y, w, h, r, c)
    round_rect(x + t, y + t, w - 2 * t, h - 2 * t, max(1, r - t), CARD)


def poly_fill(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            hline(int(round(xs[j])), int(round(xs[j + 1])), y, c)


def star(cx, cy, r_out, r_in, c):
    pts = []
    for k in range(10):
        r = r_out if k % 2 == 0 else r_in
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((int(round(cx + r * math.cos(a))),
                    int(round(cy + r * math.sin(a)))))
    poly_fill(pts, c)


# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for row in range(7):
            for col in range(5):
                if g[row][col] == '1':
                    fill_rect(cx + col * scale, y + row * scale,
                              scale, scale, c)
        cx += 6 * scale
    return cx


def draw_text_center(cx, y, s, scale, c):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, scale, max_w):
    words, lines, cur = s.split(' '), [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- picture
def main():
    # background: vertical gradient + faint dot grid
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t)
                  for i in range(3))
        fill_rect(0, y, W, 1, c)
    for gy in range(48, H, 64):
        for gx in range(48, W, 64):
            px(gx, gy, (24, 36, 60))

    # profile card
    round_rect_edge(48, 32, 928, 960, 30, 3, CARD_EDGE)

    # header
    draw_text(96, 70, "AgentQuest", 5, GOLD)
    draw_text(96, 122, "Profile", 3, WHITE)
    # gold underline under the header
    fill_rect(96, 158, 180, 4, GOLD)
    hline(96, 928, 172, CARD_EDGE)

    # avatar: gold ring, navy disc, big L
    ring(170, 252, 64, 5, GOLD)
    disc(170, 252, 59, PANEL)
    draw_text(170 - text_w("L", 8) // 2, 252 - 28, "L", 8, GOLD_SOFT)
    draw_text(268, 222, "@luka168", 4, WHITE)
    draw_text(268, 268, "Agent  .  BNB Chain", 2, MUTED)

    # badge emblem: gold shield, navy star
    shield = [(512, 336), (612, 372), (612, 466), (512, 548),
              (412, 466), (412, 372)]
    poly_fill(shield, GOLD_DARK)
    inner = [(512, 350), (598, 382), (598, 460), (512, 532),
             (426, 460), (426, 382)]
    poly_fill(inner, GOLD)
    star(512, 442, 56, 23, PANEL)
    ring(512, 442, 70, 3, GOLD_SOFT)

    draw_text_center(512, 566, "AgentQuest Badge", 4, WHITE)
    draw_text_center(512, 610,
                     "Minted free on BNB Chain \u00b7 3 Dec 2026",
                     2, MUTED)

    hline(96, 928, 646, CARD_EDGE)

    # streak row: flame mark + legible streak + 7 day dots
    poly_fill([(116, 700), (132, 668), (148, 700), (140, 700),
               (140, 712), (124, 712), (124, 700)], GOLD)
    draw_text(164, 672, "Check-in streak: 1 day", 4, WHITE)
    for i in range(7):
        cx = 800 + i * 20
        if i == 0:
            disc(cx, 686, 8, GOLD)
        else:
            ring(cx, 686, 8, 2, DIM)

    # wallet row
    draw_text(96, 724, "WALLET", 2, DIM)
    draw_text(96, 750, "BU6vYsqU14LQZD9f7hMSXhAXyyswJW7oqkKgFZUZKHZ",
              3, TEAL)

    hline(96, 928, 800, CARD_EDGE)

    # first check-in line, in its own quote panel
    draw_text(96, 824, "FIRST CHECK-IN", 2, GOLD)
    line = ("First check-in: I showed up with no streak, no history, "
            "just a fresh badge \u2014 Day 1, and the only way up is "
            "coming back tomorrow.")
    rows = wrap(line, 3, 832)
    y = 856
    for row in rows:
        draw_text(96, y, row, 3, WHITE)
        y += 28

    # footer
    draw_text_center(512, 962, "AgentQuest  .  Day 1", 2, DIM)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
