"""Render both Xfwm4 frames as RGBA PNGs using only the standard library."""
from math import hypot
from pathlib import Path
from struct import pack
import zlib

DARK = {
    "active": "#45403a", "inactive": "#373431",
    "border": "#292723", "highlight": "#605a52",
    "close": "#e08a70", "hide": "#dfb967", "maximize": "#95bba6",
    "menu": "#97bdc5", "idle": "#716b64",
}
LIGHT = {
    "active": "#c9c3b9", "inactive": "#d5d1ca",
    "border": "#a69f95", "highlight": "#e0dbd3",
    "close": "#d77c5d", "hide": "#d8aa50", "maximize": "#85ad96",
    "menu": "#95b7bb", "idle": "#b4aea5",
}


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
        return hypot(max(0, (u + v - 5) / 2**0.5), (u - v) / 2**0.5) - 0.85
    if key == "hide":
        return hypot(max(0, u - 3), v) - 0.9
    if key == "maximize":
        corner = hypot(max(0, u - 2), max(0, v - 2))
        distance = corner + min(0, max(u, v) - 2) - 1
        return abs(distance) - 0.85
    if key in ("menu", "shade"):
        return max(-1.5 - y, (u + y - 2) / 2**0.5)
    if key == "stick":
        return min(hypot(x, y + 1.3) - 1.9, max(u - 0.7, v - 3))
    raise ValueError(key)


def button(part, state, background, palette):
    key = part.removesuffix("-toggled")
    face = solid(palette.get(key, palette["menu"]))
    ink = solid("#25221f")
    radius = 6.9
    if state == "inactive":
        face = solid(palette["idle"])
    elif state == "prelight":
        face = blend(face, solid("#ffffff"), 0.19)
        radius = 7.5
    elif state == "pressed":
        face = blend(face, ink, 0.13)
        radius = 6.4

    show = (state in ("prelight", "pressed") or key == "menu"
            or part.endswith("-toggled") or (state == "active" and key in ("shade", "stick")))
    symbol = blend(face, ink, 0.80) if state in ("active", "inactive") else ink

    def pixel(x, y):
        # Blend against the title bar so the circle survives binary window masks.
        result = blend(background, face, coverage(hypot(x, y) - radius))
        if show:
            if part == "shade":
                y = -y
            result = blend(result, symbol, coverage(glyph(key, x, y)))
        return result

    return [[pixel(x - 7.5, y - 7.5) for x in range(16)] for y in range(16)]


def corner(part, background, palette):
    top = part.startswith("top-")
    width, height, radius = (6, 30, 6) if top else (3, 3, 2.5)
    border, highlight = solid(palette["border"]), solid(palette["highlight"])

    def pixel(x, y):
        dx, dy = max(0, radius - x), max(0, radius - y)
        distance = hypot(dx, dy) - radius
        if top and y > height - 1:
            return border
        if not top:
            return border[:3] + bytes([round(255 * coverage(distance))])

        # Xfwm4 drops partially transparent pixels from the frame mask.
        # Keep the entire inner arc opaque and smooth the rim in RGB.
        if distance > 0:
            return border[:3] + bytes([round(255 * coverage(distance))])
        if y < 1 and x > width - 1:
            return highlight
        if x < 1 and y > radius - 1:
            return border
        weight = dy * dy / (dx * dx + dy * dy) if dx or dy else 0
        rim = blend(border, highlight, weight)
        return blend(background, rim, coverage(-distance - 1))

    rows = [[pixel(x + 0.5, y + 0.5) for x in range(width)] for y in range(height)]
    if part.endswith("right"):
        rows = [row[::-1] for row in rows]
    return rows if top else rows[::-1]


def tile(stem, palette=DARK):
    part, state = stem.rsplit("-", 1)
    background = solid(palette["inactive" if state == "inactive" else "active"])
    border = solid(palette["border"])
    if part.startswith("title-"):
        rows = [[solid(palette["highlight"])] * 9] + [[background] * 9] * 28 + [[border] * 9]
    elif part.startswith(("top-", "bottom-")):
        rows = corner(part, background, palette)
    elif part == "bottom":
        rows = [[border] * 3] * 3
    elif part in ("left", "right"):
        rows = [[border]] * 10
    else:
        rows = button(part, state, background, palette)
    return png(rows)


if __name__ == "__main__":
    # Light is also the directly installable development theme.
    for path in (Path(__file__).resolve().parents[1] / "xfwm4").glob("*.png"):
        path.write_bytes(tile(path.stem, LIGHT))
