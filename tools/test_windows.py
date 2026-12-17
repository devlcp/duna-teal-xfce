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
