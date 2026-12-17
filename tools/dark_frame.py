"""Native XFWM XPM tiles for the warm charcoal variant."""

GLYPHS = {
    "close": ("x...x", ".x.x.", "..x..", ".x.x.", "x...x"),
    "hide": (".....", ".....", "xxxxx", ".....", "....."),
    "maximize": ("..x..", "..x..", "xxxxx", "..x..", "..x.."),
    "menu": (".....", "xxxxx", ".xxx.", "..x..", "....."),
    "shade": ("..x..", ".x.x.", "x...x", ".....", "....."),
    "stick": (".xxx.", "..x..", ".xxx.", "..x..", "..x.."),
}
COLORS = {"close": "#d98769", "hide": "#d5b168", "maximize": "#93b3a1"}


def tile(stem):
    part, state = stem.rsplit("-", 1)
    idle = state == "inactive"
    background = "#3b3834" if idle else "#45403a"
    palette = {"-": "None", ".": background, "b": "#292723", "h": "#56514a"}
    if part.startswith("title-"):
        rows = ["h" * 9] + ["." * 9] * 28 + ["b" * 9]
    elif part.startswith("top-"):
        rows = ["---hhh", "-h....", "-b...."] + ["b....."] * 26 + ["bbbbbb"]
        if part.endswith("right"):
            rows = [row[::-1] for row in rows]
    elif part.startswith("bottom"):
        rows = ["bbb"] * 3
    elif part in ("left", "right"):
        rows = ["b"] * 10
    else:
        key = part.removesuffix("-toggled")
        glyph = GLYPHS[key]
        if part == "shade-toggled":
            glyph = glyph[::-1]
        palette["o"] = "#706a63" if idle else COLORS.get(key, "#91b5be")
        if state == "pressed":
            palette["o"] = "#d7d2ca"
        palette["x"] = "#302c27"
        widths = [0, 6, 8, 10, 12, 12, 14, 14, 14, 14, 12, 12, 10, 8, 6, 0]
        rows = [("o" * n).center(16, "-") for n in widths]
        if state in ("prelight", "pressed") or key == "menu" or part.endswith("-toggled"):
            for y, line in enumerate(glyph, 5):
                rows[y] = rows[y][:6] + line.replace(".", "o") + rows[y][11:]
    lines = [f"{len(rows[0])} {len(rows)} {len(palette)} 1"]
    lines.extend(f"{char} c {color}" for char, color in palette.items())
    body = ",\n".join(f'"{line}"' for line in lines + rows)
    return ('/* XPM */\nstatic char *frame[] = {\n' + body + '\n};\n').encode()
