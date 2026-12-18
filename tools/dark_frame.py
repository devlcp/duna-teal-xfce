"""Render the charcoal Xfwm4 frame as RGBA PNGs using only the standard library."""
from math import hypot
from struct import pack
import zlib

COLORS = {"close": "#d98769", "hide": "#d5b168", "maximize": "#93b3a1"}
BORDER = "#292723"
HIGHLIGHT = "#56514a"


def png(rows):
    """Encode unfiltered 8-bit RGBA scanlines."""
    def chunk(kind, data):
        return pack(">I", len(data)) + kind + data + pack(">I", zlib.crc32(kind + data))

    header = pack(">IIBBBBB", len(rows[0]), len(rows), 8, 6, 0, 0, 0)
    data = b"".join(b"\0" + b"".join(row) for row in rows)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(data)) + chunk(b"IEND", b""))


def solid(color):
    return bytes.fromhex(color[1:]) + b"\xff"


def blend(base, ink, coverage):
    return bytes(round(a + (b - a) * coverage) for a, b in zip(base, ink))


def coverage(distance):
    """One pixel of transition centered on the geometric boundary."""
    return max(0, min(1, 0.5 - distance))


def glyph(key, x, y):
    """Signed distance to the centered strokes, in pixels."""
    u, v = abs(x), abs(y)
    if key == "close":
        return hypot(max(0, (u + v - 4) / 2**0.5), (u - v) / 2**0.5) - 0.75
    if key == "hide":
        return hypot(max(0, u - 2.6), v) - 0.75
    if key == "maximize":
        return hypot(max(0, max(u, v) - 2.6), min(u, v)) - 0.75
    if key in ("menu", "shade"):
        return max(-1.5 - y, (u + y - 2) / 2**0.5)
    if key == "stick":
        return min(hypot(x, y + 1.3) - 1.9, max(u - 0.7, v - 3))
    raise ValueError(key)


def button(part, state, background):
    key = part.removesuffix("-toggled")
    color = COLORS.get(key, "#91b5be")
    if state == "inactive":
        color = "#706a63"
    elif state == "pressed":
        color = "#d7d2ca"
    face, symbol = solid(color), solid("#302c27")
    show = state in ("prelight", "pressed") or key == "menu" or part.endswith("-toggled")

    def pixel(x, y):
        # Blend against the title bar so the circle survives binary window masks.
        result = blend(background, face, coverage(hypot(x, y) - 7))
        if show:
            if part == "shade":
                y = -y
            result = blend(result, symbol, coverage(glyph(key, x, y)))
        return result

    return [[pixel(x - 7.5, y - 7.5) for x in range(16)] for y in range(16)]


def corner(part, background):
    top = part.startswith("top-")
    width, height, radius = (6, 30, 5) if top else (3, 3, 2.5)
    border, highlight = solid(BORDER), solid(HIGHLIGHT)

    def pixel(x, y):
        dx, dy = max(0, radius - x), max(0, radius - y)
        distance = hypot(dx, dy) - radius
        if top and y > height - 1:
            return border
        if top:
            rim = blend(border, highlight, dy / (dx + dy) if dx + dy else 0)
            color = blend(background, rim, coverage(-distance - 1))
        else:
            color = border
        return color[:3] + bytes([round(255 * coverage(distance))])

    rows = [[pixel(x + 0.5, y + 0.5) for x in range(width)] for y in range(height)]
    if part.endswith("right"):
        rows = [row[::-1] for row in rows]
    return rows if top else rows[::-1]


def tile(stem):
    part, state = stem.rsplit("-", 1)
    background = solid("#3b3834" if state == "inactive" else "#45403a")
    border = solid(BORDER)
    if part.startswith("title-"):
        rows = [[solid(HIGHLIGHT)] * 9] + [[background] * 9] * 28 + [[border] * 9]
    elif part.startswith(("top-", "bottom-")):
        rows = corner(part, background)
    elif part == "bottom":
        rows = [[border] * 3] * 3
    elif part in ("left", "right"):
        rows = [[border]] * 10
    else:
        rows = button(part, state, background)
    return png(rows)
