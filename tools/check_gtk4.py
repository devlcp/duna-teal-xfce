"""Check generated GTK 4 control rules and parser diagnostics."""
import unittest
from contextlib import contextmanager
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gdk, Gtk


class Controls(unittest.TestCase):
    @contextmanager
    def theme(self, name):
        display = Gdk.Display.get_default()
        if display is None:
            self.skipTest("Widget measurement requires a display")
        provider = Gtk.CssProvider()
        provider.load_from_path(str(Path(__file__).resolve().parents[1] / "gtk-4.0" / name))
        Gtk.StyleContext.add_provider_for_display(display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        try:
            yield
        finally:
            Gtk.StyleContext.remove_provider_for_display(display, provider)

    def test_level_bar_thickness(self):
        horizontal, vertical = Gtk.Orientation.HORIZONTAL, Gtk.Orientation.VERTICAL
        for name in ("gtk.css", "gtk-dark.css"):
            with self.theme(name):
                for axis, cross in ((horizontal, vertical), (vertical, horizontal)):
                    for mode in (Gtk.LevelBarMode.CONTINUOUS, Gtk.LevelBarMode.DISCRETE):
                        with self.subTest(name=name, axis=axis, mode=mode):
                            bar = Gtk.LevelBar.new_for_interval(0, 5)
                            bar.set_orientation(axis)
                            bar.set_mode(mode)
                            bar.set_value(3)
                            self.assertEqual(bar.measure(cross, -1).minimum, 6)

    def test_variants(self):
        for name in ("gtk.css", "gtk-dark.css"):
            path = Path(__file__).resolve().parents[1] / "gtk-4.0" / name
            errors = []
            provider = Gtk.CssProvider()
            provider.connect("parsing-error", lambda p, section, err: errors.append(str(err)))
            provider.load_from_path(str(path))
            css = path.read_text()
            with self.subTest(name=name):
                self.assertEqual(errors, [])
                self.assertNotIn("* {", css)
                self.assertIn("tooltip {", css)
                self.assertIn("background-color: @button_hover;", css)
                for role in ("error", "warning"):
                    for widget in ("entry", "spinbutton"):
                        field = f"{widget}.{role}:not(:disabled)"
                        self.assertIn(field + " > text", css)
                        self.assertIn(field + ":focus-within", css)
                    for width in (1, 2):
                        self.assertIn(f"inset 0 0 0 {width}px @field_{role}", css)
                actions = path.parents[1] / "gtk-3.0" / "actions.css"
                self.assertIn(actions.read_text().strip(), css)
                for role in ("suggested-action", "destructive-action"):
                    self.assertIn(f"button.text-button:not(.flat).{role}:focus-visible", css)
                for group in (".linked", ".inline-toolbar"):
                    for orientation in (".horizontal", ".vertical"):
                        self.assertIn(group + orientation + " > button:not(:only-child)", css)
                    self.assertRegex(css, rf"(?m)^{group} > button[^\n]*:hover:not\(:disabled\)")
                for selector in ("checkbutton > radio:checked", "scale slider", "dropdown > button", "dropdown arrow"):
                    self.assertIn(selector, css)
                for node in ("scrollbar", "switch:checked", "checkbutton > check", "progressbar.horizontal"):
                    self.assertIn(node, css)
                self.assertIn("popover > contents {", css)
                # GTK propagates focus-visible to the focused widget's ancestors.
                self.assertNotRegex(css, r"(?m)^:focus-visible\s*[,\{]")
                for selector in (":focus:focus-visible", "entry:focus-within",
                                 "tab:checked", "modelbutton:hover"):
                    self.assertIn(selector, css)


if __name__ == "__main__":
    unittest.main()
