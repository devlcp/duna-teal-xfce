"""Check XFWM title contrast and the GTK decoration states."""
import re
import tarfile
import unittest
from dark_frame import LIGHT, tile
from test_controls import ROOT
from test_contrast import ratio


class Windows(unittest.TestCase):
    def test_titles(self):
        settings = dict(line.split("=", 1) for line in
                        (ROOT / "xfwm4/themerc").read_text().splitlines() if "=" in line)
        for state in ("active", "inactive"):
            with self.subTest(state=state):
                self.assertGreaterEqual(ratio(settings[state + "_text_color"], LIGHT[state]), 4.5)
        self.assertEqual(settings["button_spacing"], "8")

    def test_shadows(self):
        for mode in ("light", "dark"):
            css = (ROOT / f"gtk-3.0/main-{mode}.css").read_text()
            with self.subTest(mode=mode):
                self.assertNotIn("0px 16px 28px 8px", css)
                self.assertIn("decoration:backdrop {", css)
                self.assertRegex(css, r"\.tiled-left decoration\s*\{\s*box-shadow: none;")

    def test_focus_shadow_geometry(self):
        for mode in ("light", "dark"):
            css = (ROOT / f"gtk-3.0/main-{mode}.css").read_text()
            with self.subTest(mode=mode):
                # The outer blur determines the size of GTK's client-side frame.
                shadows = re.findall(
                    r"^decoration(?::backdrop)?\s*\{[^}]*box-shadow:\s*"
                    r"(0 \d+px \d+px) rgba\([\d, ]+,([\d.]+)\)", css, re.M)
                self.assertEqual(len(shadows), 2)
                active, inactive = shadows
                self.assertEqual(active[0], inactive[0])
                self.assertGreater(float(active[1]), float(inactive[1]))

    def test_header_title(self):
        from test_controls import Gtk
        header = Gtk.HeaderBar()
        title = Gtk.Label(label="Downloads")
        title.get_style_context().add_class("title")
        header.set_custom_title(title)
        header.show_all()
        ctx = title.get_style_context()
        self.assertEqual(ctx.get_property("font-weight", Gtk.StateFlags.NORMAL), 700)
        self.assertNotEqual(ctx.get_color(Gtk.StateFlags.NORMAL).to_string(),
                            ctx.get_color(Gtk.StateFlags.BACKDROP).to_string())

    def test_sand_tiles(self):
        for path in (ROOT / "xfwm4").glob("*.png"):
            with self.subTest(name=path.name):
                self.assertEqual(path.read_bytes(), tile(path.stem, LIGHT))

    def test_frame_edges(self):
        for variant in ("Light", "Dark"):
            with self.subTest(variant=variant):
                self.check_frame(variant)

    def check_frame(self, variant):
        from gi.repository import GdkPixbuf

        with tarfile.open(ROOT / f"dist/Duna-Teal-{variant}.tar.xz") as archive:
            def pixels(name, size):
                path = f"Duna-Teal-{variant}/xfwm4/{name}.png"
                loader = GdkPixbuf.PixbufLoader.new_with_type("png")
                loader.write(archive.extractfile(path).read())
                loader.close()
                image = loader.get_pixbuf()
                width, height = size
                self.assertEqual((image.get_width(), image.get_height()), size)
                self.assertTrue(image.get_has_alpha())
                data, stride = image.get_pixels(), image.get_rowstride()
                return [[data[y*stride+x*4:y*stride+x*4+4] for x in range(width)]
                        for y in range(height)]

            for button in ("hide", "maximize", "close", "menu", "shade",
                           "stick", "shade-toggled", "stick-toggled"):
                for state in ("active", "inactive", "prelight", "pressed"):
                    rows = pixels(f"{button}-{state}", (16, 16))
                    self.assertGreater(len(set(rows[2])), 3)
                    self.assertEqual(rows[2], rows[2][::-1])
                    center = {p for row in rows[4:12] for p in row[4:12]}
                    if button in ("hide", "maximize", "close") and state in ("active", "inactive"):
                        self.assertEqual(len(center), 1, (button, state))
                    elif state != "inactive":
                        self.assertGreater(len(center), 2)
                        face = "#" + rows[3][7][:3].hex()
                        contrast = max(ratio(face, "#" + p[:3].hex()) for p in center)
                        self.assertGreaterEqual(contrast, 3, (button, state))

            for state in ("active", "inactive"):
                for edge, size in (("top", (6, 30)), ("bottom", (3, 3))):
                    left = pixels(f"{edge}-left-{state}", size)
                    right = pixels(f"{edge}-right-{state}", size)
                    self.assertEqual(right, [row[::-1] for row in left])
                    self.assertTrue(any(0 < p[3] < 255 for row in left for p in row))
                    if edge == "top":
                        # Measure the visible curve after Xfwm4 applies its binary mask.
                        inset = [sum(p[3] < 255 for p in row) for row in left]
                        self.assertEqual(inset, [4, 2, 1, 1] + [0] * 26)
                        self.assertEqual(left[0][-1], pixels(f"title-1-{state}", (9, 30))[0][0])
                        self.assertEqual(left[6][0], pixels(f"left-{state}", (1, 10))[0][0])
