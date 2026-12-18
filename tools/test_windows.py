"""Check XFWM title contrast and the GTK decoration states."""
import unittest
from test_controls import ROOT
from test_contrast import ratio


class Windows(unittest.TestCase):
    def test_titles(self):
        settings = dict(line.split("=", 1) for line in
                        (ROOT / "xfwm4/themerc").read_text().splitlines() if "=" in line)
        for state in ("active", "inactive"):
            with self.subTest(state=state):
                # Darkest part of the original sand title gradient.
                self.assertGreaterEqual(ratio(settings[state + "_text_color"], "#b2aba2"), 4.5)
        self.assertEqual(settings["button_spacing"], "8")

    def test_shadows(self):
        for mode in ("light", "dark"):
            css = (ROOT / f"gtk-3.0/main-{mode}.css").read_text()
            with self.subTest(mode=mode):
                self.assertNotIn("0px 16px 28px 8px", css)
                self.assertIn("decoration:backdrop {", css)
                self.assertRegex(css, r"\.tiled-left decoration\s*\{\s*box-shadow: none;")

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

    def test_dark_frame_edges(self):
        import tarfile
        from gi.repository import GdkPixbuf

        with tarfile.open(ROOT / "dist/Duna-Teal-Dark.tar.xz") as archive:
            def pixels(name, size):
                path = f"Duna-Teal-Dark/xfwm4/{name}.png"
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
                    if state in ("pressed", "prelight"):
                        center = {p for row in rows[4:12] for p in row[4:12]}
                        self.assertGreater(len(center), 2)

            for state in ("active", "inactive"):
                for edge, size in (("top", (6, 30)), ("bottom", (3, 3))):
                    left = pixels(f"{edge}-left-{state}", size)
                    right = pixels(f"{edge}-right-{state}", size)
                    self.assertEqual(right, [row[::-1] for row in left])
                    self.assertTrue(any(0 < p[3] < 255 for row in left for p in row))
