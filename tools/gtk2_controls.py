"""Regenerate GTK 2 pixmap controls with Pycairo. The PNGs ship in the theme."""
from math import pi
from pathlib import Path

import cairo


ROOT = Path(__file__).resolve().parents[1] / "gtk-2.0"


def tile(path, fill, edge=None, *, focus=False, part="whole", rtl=False):
    # GTK stretches the middle of each tile. Keep corners within the fixed
    # four-pixel margins and leave room for the default button underlay.
    width, height = (10, 32) if edge else (1, 1)
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)
    if rtl:
        ctx.translate(width, 0)
        ctx.scale(-1, 1)

    def paint(color):
        ctx.set_source_rgb(*(c / 255 for c in bytes.fromhex(color)))

    if edge:
        # Extend the joined sides past the clip to avoid interior round corners.
        left = -4 if part in ("arrow", "up", "down") else 1
        right = width + 4 if part == "edit" else width - 1
        top = -4 if part == "down" else 1
        bottom = height + 4 if part == "up" else height - 1

        def rounded(inset, color):
            radius = 3 - inset
            for x, y, start in ((right - 3, top + 3, -1), (right - 3, bottom - 3, 0),
                                (left + 3, bottom - 3, 1), (left + 3, top + 3, 2)):
                ctx.arc(x, y, radius, start * pi / 2, (start + 1) * pi / 2)
            ctx.close_path()
            paint(color)
            ctx.fill()

        rounded(-1 if focus else 0, edge)
        rounded(1, fill)
        paint(edge)
        if part == "edit":
            ctx.rectangle(width - 1, 1, 1, height - 2)
        if part in ("up", "down"):
            ctx.rectangle(0, max(top, 0), 1, height - 1)
        if part == "down":
            ctx.rectangle(0, 0, width - 1, 1)
        ctx.fill()
    else:
        paint(fill)
        ctx.paint()
    surface.write_to_png(str(path))


def generate(folder, base, button, hover, pressed, disabled, field_disabled, border, focus):
    for state, face in (("", button), ("-hover", hover), ("-active", pressed),
                        ("-insensitive", disabled)):
        edge = focus if state in ("-hover", "-active") else border
        tile(folder / f"button{state}.png", face, edge)
        for direction in ("ltr", "rtl"):
            rtl = direction == "rtl"
            tile(folder / f"combo-entry-{direction}-button{state}.png",
                 face, edge, part="arrow", rtl=rtl)
            for half in ("up", "down"):
                tile(folder / f"spin-{direction}-{half}{state}.png",
                     face if state else base, edge, part=half, rtl=rtl)

    for state in ("", "-active", "-insensitive"):
        face = field_disabled if state == "-insensitive" else base
        active = state == "-active"
        edge = focus if active else border
        if not active:
            tile(folder / f"entry-background{state}.png", face)
        for prefix in ("", "notebook-"):
            tile(folder / f"{prefix}entry{state}.png", face, edge, focus=active)
            for direction in ("ltr", "rtl"):
                tile(folder / f"{prefix}combo-entry-{direction}-entry{state}.png",
                     face, edge, focus=active, part="edit", rtl=direction == "rtl")


if __name__ == "__main__":
    generate(ROOT / "assets", "e2e0db", "e2e0db", "abcdd0", "8eb9be",
             "d2d0cb", "dedbd5", "a39e95", "3a6570")
    generate(ROOT / "assets-dark", "37342e", "524e46", "356570", "294f58",
             "33312d", "33312d", "837e76", "8fb3bc")
