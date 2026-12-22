"""Check generated GTK 4 control rules and parser diagnostics."""
import re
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

    def test_switch_text_scaling(self):
        settings = Gtk.Settings.get_default()
        self.addCleanup(settings.set_property, "gtk-font-name",
                        settings.get_property("gtk-font-name"))

        def measure(points):
            settings.set_property("gtk-font-name", f"Sans {points}")
            switch = Gtk.Switch()
            return tuple(switch.measure(axis, -1).minimum
                         for axis in (Gtk.Orientation.HORIZONTAL, Gtk.Orientation.VERTICAL))

        for name in ("gtk.css", "gtk-dark.css"):
            with self.theme(name), self.subTest(name=name):
                small = measure(9)
                large = measure(21)
                self.assertGreaterEqual(small[0], 46)
                self.assertGreaterEqual(small[1], 28)
                self.assertGreater(large[1], small[1])
                self.assertGreaterEqual(large[0] - small[0], 2 * (large[1] - small[1]) - 2)

    def test_control_states(self):
        def size(widget):
            return tuple(widget.measure(axis, -1).minimum
                         for axis in (Gtk.Orientation.HORIZONTAL, Gtk.Orientation.VERTICAL))

        flags = Gtk.StateFlags
        for name in ("gtk.css", "gtk-dark.css"):
            with self.theme(name):
                entry = Gtk.Entry()
                spin = Gtk.SpinButton.new_with_range(0, 99, 1)
                self.assertEqual(size(entry)[1], size(spin)[1])
                for widget in (entry, spin, Gtk.ToggleButton(label="Day"),
                               Gtk.ToggleButton(icon_name="view-list-symbolic")):
                    baseline = size(widget)
                    for state in (flags.PRELIGHT, flags.ACTIVE, flags.CHECKED,
                                  flags.FOCUSED | flags.FOCUS_VISIBLE, flags.INSENSITIVE):
                        with self.subTest(name=name, widget=widget.get_css_classes(), state=state):
                            widget.set_state_flags(state, True)
                            self.assertEqual(size(widget), baseline)
                            if state in (flags.ACTIVE, flags.CHECKED) and isinstance(widget, Gtk.ToggleButton):
                                color = (widget.get_color() if hasattr(widget, "get_color")
                                         else widget.get_style_context().get_color())
                                self.assertEqual(color.to_string(), "rgb(226,224,219)")

    def test_selected_row(self):
        for name in ("gtk.css", "gtk-dark.css"):
            with self.subTest(name=name), self.theme(name):
                listing = Gtk.ListBox()
                label = Gtk.Label(label="Documents")
                listing.append(label)
                row = listing.get_row_at_index(0)
                def height(widget):
                    return widget.measure(Gtk.Orientation.VERTICAL, -1).minimum

                baseline = height(row)
                self.assertGreaterEqual(baseline, height(label) + 10)
                listing.select_row(row)
                row.set_state_flags(Gtk.StateFlags.PRELIGHT, False)
                color = (label.get_color() if hasattr(label, "get_color")
                         else label.get_style_context().get_color())
                self.assertEqual(color.to_string(), "rgb(226,224,219)")
                self.assertEqual(height(row), baseline)

    def test_window_controls(self):
        for name in ("gtk.css", "gtk-dark.css"):
            with self.subTest(name=name), self.theme(name):
                controls = Gtk.WindowControls(side=Gtk.PackType.END)
                window = Gtk.Window()
                self.addCleanup(window.destroy)
                window.set_child(controls)
                controls.set_decoration_layout(":minimize,maximize,close")
                button = controls.get_first_child()
                count = 0
                while button:
                    width = button.measure(Gtk.Orientation.HORIZONTAL, -1).minimum
                    self.assertGreaterEqual(width, 22)
                    button.set_state_flags(Gtk.StateFlags.PRELIGHT, False)
                    self.assertEqual(button.measure(Gtk.Orientation.HORIZONTAL, -1).minimum, width)
                    count += 1
                    button = button.get_next_sibling()
                self.assertEqual(count, 3)

    def test_dialog_frames(self):
        for name in ("gtk.css", "gtk-dark.css"):
            css = (Path(__file__).resolve().parents[1] / "gtk-4.0" / name).read_text()
            with self.subTest(name=name):
                self.assertNotIn("window.csd {", css)
                for state in ("", ":backdrop"):
                    selector = "window.dialog.csd" + state + " {"
                    self.assertIn(selector, css)
                    rule = css.split(selector, 1)[1].split("}", 1)[0]
                    self.assertIn("box-shadow: 0 5px 14px", rule)
                    self.assertIn("0 0 0 1px", rule)
                for state in ("maximized", "fullscreen", "tiled", "tiled-left",
                              "tiled-right", "tiled-top", "tiled-bottom"):
                    selector = "window.dialog.csd." + state
                    self.assertRegex(css, r"(?m)^.*" + re.escape(selector) +
                                     r"(?:,| )[^{}]*\{\s*border-radius: 0;\s*box-shadow: none;")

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
                for selector in ("listview > row:selected:not(:disabled)",
                                 "textview > text > selection", "entry > text > selection",
                                 "spinbutton > text > selection", "label > selection"):
                    rule = css.split(selector, 1)[-1].split("}", 1)[0]
                    self.assertIn(selector, css)
                    self.assertIn("background-color: @theme_selected_bg_color;", rule)
                    self.assertIn("color: @theme_selected_fg_color;", rule)
                self.assertIn("tooltip, tooltip.background {", css)
                self.assertIn("background-color: @button_hover;", css)
                for role in ("error", "warning"):
                    for widget in ("entry", "spinbutton"):
                        field = f"{widget}.{role}:not(:disabled)"
                        self.assertIn(field + " > text", css)
                        self.assertIn(field + ":focus-within", css)
                    for width in (1, 2):
                        self.assertIn(f"inset 0 0 0 {width}px @field_{role}", css)
                for kind in ("text-button", "image-button"):
                    self.assertRegex(css, rf"(?m)^button\.{kind}[^\n]*:checked:not\(:disabled\)")
                self.assertIn("background-color: @theme_selected_bg_color;", css)
                self.assertIn("spinbutton.horizontal > button:hover:not(:disabled)", css)
                for selector in ("label.other-month", "label.day-number:selected",
                                 "label.day-number.today", "label.day-number:checked",
                                 "label.day-number:focus:not(:selected)"):
                    self.assertIn(" > grid > " + selector, css)
                actions = path.parents[1] / "gtk-3.0" / "actions.css"
                self.assertIn(actions.read_text().strip(), css)
                for role in ("suggested-action", "destructive-action"):
                    self.assertIn(f"button.text-button:not(.flat).{role}:focus-visible", css)
                for group in (".linked", ".inline-toolbar"):
                    for end in ("first", "last"):
                        self.assertRegex(css, rf"(?m)^{group}[.]horizontal > button.*:{end}-child:dir[(]rtl[)]")
                    for orientation in (".horizontal", ".vertical"):
                        self.assertIn(group + orientation + " > button:not(:only-child)", css)
                    self.assertRegex(css, rf"(?m)^{group} > button[^\n]*:hover:not\(:disabled\)")
                for selector in ("checkbutton > radio:checked", "scale slider", "dropdown > button", "dropdown arrow"):
                    self.assertIn(selector, css)
                for node in ("scrollbar", "switch:checked", "checkbutton > check", "progressbar.horizontal"):
                    self.assertIn(node, css)
                self.assertIn("popover.menu.background { background-color: transparent; }", css)
                self.assertIn("label > link, button.link > label { text-decoration-line: underline; }", css)
                self.assertIn("popover > contents {", css)
                # GTK propagates focus-visible to the focused widget's ancestors.
                self.assertNotRegex(css, r"(?m)^:focus-visible\s*[,\{]")
                # The notebook must override the generic ring while keeping tab focus.
                self.assertIn("notebook:focus:focus-visible { outline: none; }", css)
                self.assertIn("notebook:focus > header > tabs > tab:checked {\n"
                              "  outline: 1px solid @theme_selected_fg_color;", css)
                for selector in (":focus:focus-visible", "entry:focus-within",
                                 "tab:checked", "modelbutton:hover"):
                    self.assertIn(selector, css)


if __name__ == "__main__":
    unittest.main()
