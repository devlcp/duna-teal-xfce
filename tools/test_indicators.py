"""Render GTK 3 controls with the active palette at normal scale."""
import unittest
from test_controls import Gtk


class Indicators(unittest.TestCase):
    def setUp(self):
        Gtk.Settings.get_default().set_property("gtk-enable-animations", False)

    def render(self, widget, width=-1, height=-1, keyboard_focus=False):
        window = Gtk.OffscreenWindow()
        self.addCleanup(window.destroy)
        window.add(widget)
        window.set_default_size(width, height)
        window.show_all()
        if keyboard_focus:
            from gi.repository import Gdk

            widget.grab_focus()
            window.set_focus_visible(True)
            event = Gdk.Event.new(Gdk.EventType.FOCUS_CHANGE)
            event.window = widget.get_window()
            event.in_ = True
            widget.send_focus_change(event)
            self.assertTrue(widget.has_visible_focus())
        while Gtk.events_pending():
            Gtk.main_iteration()
        pix = window.get_pixbuf()
        data = pix.get_pixels()
        step = pix.get_n_channels()
        pixels = []
        for y in range(pix.get_height()):
            start = y * pix.get_rowstride()
            pixels.extend(data[i:i + 3] for i in range(start, start + pix.get_width() * step, step))
        return pixels

    def color(self, widget, name):
        ok, value = widget.get_style_context().lookup_color(name)
        self.assertTrue(ok)
        return bytes(round(v * 255) for v in (value.red, value.green, value.blue))

    def test_progress(self):
        for orientation in (Gtk.Orientation.HORIZONTAL, Gtk.Orientation.VERTICAL):
            for fraction in (0, 0.5, 1):
                with self.subTest(orientation=orientation, fraction=fraction):
                    bar = Gtk.ProgressBar(orientation=orientation, fraction=fraction)
                    size = (200, -1) if orientation == Gtk.Orientation.HORIZONTAL else (-1, 200)
                    pixels = self.render(bar, *size)
                    fill = pixels.count(self.color(bar, "control_focus"))
                    self.assertAlmostEqual(fill, 200 * 6 * fraction, delta=24)
                    self.assertEqual(bar.get_style_context().get_color(Gtk.StateFlags.NORMAL).to_string(),
                                     bar.get_style_context().lookup_color("text_color")[1].to_string())

    def test_level_bar(self):
        for orientation in (Gtk.Orientation.HORIZONTAL, Gtk.Orientation.VERTICAL):
            size = (200, -1) if orientation == Gtk.Orientation.HORIZONTAL else (-1, 200)
            for fraction in (0, 0.01, 0.6, 1):
                with self.subTest(orientation=orientation, fraction=fraction):
                    bar = Gtk.LevelBar(orientation=orientation, value=fraction)
                    pixels = self.render(bar, *size)
                    self.assertEqual(len(pixels), 200 * 6)
                    fill = pixels.count(self.color(bar, "control_focus"))
                    if fraction == 0:
                        self.assertEqual(fill, 0)
                    else:
                        self.assertGreater(fill, 0)
                        self.assertAlmostEqual(fill, len(pixels) * fraction, delta=24)

    def test_discrete_level_bar(self):
        for orientation in (Gtk.Orientation.HORIZONTAL, Gtk.Orientation.VERTICAL):
            size = (200, -1) if orientation == Gtk.Orientation.HORIZONTAL else (-1, 200)
            for enabled in (True, False):
                with self.subTest(orientation=orientation, enabled=enabled):
                    bar = Gtk.LevelBar.new_for_interval(0, 5)
                    bar.set_orientation(orientation)
                    bar.set_mode(Gtk.LevelBarMode.DISCRETE)
                    bar.set_value(3)
                    bar.set_inverted(True)
                    bar.set_sensitive(enabled)
                    pixels = self.render(bar, *size)
                    fill = "control_focus" if enabled else "disabled_text_color"
                    self.assertAlmostEqual(pixels.count(self.color(bar, fill)), 3 * 38 * 6, delta=48)
                    self.assertAlmostEqual(pixels.count(self.color(bar, "progress_track")), 2 * 38 * 6, delta=32)

    def test_keyboard_focus(self):
        for cls in (Gtk.CheckButton, Gtk.RadioButton, Gtk.Switch):
            for hover in (False, True):
                with self.subTest(control=cls.__name__, hover=hover):
                    samples = []
                    for focused in (False, True):
                        widget = cls()
                        widget.set_active(True)
                        if cls != Gtk.Switch:
                            widget.set_label("Option")
                        if hover:
                            widget.set_state_flags(Gtk.StateFlags.PRELIGHT, False)
                        samples.append(self.render(widget, -1, 32, keyboard_focus=focused))
                    accent = self.color(widget, "control_focus")
                    self.assertEqual(len(samples[0]), len(samples[1]))
                    self.assertGreater(samples[1].count(accent) - samples[0].count(accent), 60)

    def test_field_and_switch_hover(self):
        for cls in (Gtk.Entry, Gtk.Switch):
            for enabled in (True, False):
                with self.subTest(control=cls.__name__, enabled=enabled):
                    samples = []
                    for hover in (False, True):
                        widget = cls(sensitive=enabled)
                        if cls == Gtk.Switch:
                            widget.set_active(True)
                        if hover:
                            widget.set_state_flags(Gtk.StateFlags.PRELIGHT, False)
                        samples.append(self.render(widget, -1, 32))
                    self.assertEqual(len(samples[0]), len(samples[1]))
                    self.assertEqual(samples[0] != samples[1], enabled)

    def test_switch_text_scaling(self):
        settings = Gtk.Settings.get_default()
        self.addCleanup(settings.set_property, "gtk-font-name",
                        settings.get_property("gtk-font-name"))

        def measure(points):
            settings.set_property("gtk-font-name", f"Sans {points}")
            switch = Gtk.Switch()
            switch.show()
            size = switch.get_preferred_size()[0]
            return size.width, size.height

        small = measure(9)
        large = measure(21)
        self.assertGreaterEqual(small[0], 46)
        self.assertGreaterEqual(small[1], 28)
        self.assertGreater(large[1], small[1])
        self.assertGreaterEqual(large[0] - small[0], 2 * (large[1] - small[1]) - 2)

    def test_switch(self):
        switch = Gtk.Switch(active=True)
        pixels = self.render(switch)
        self.assertGreater(pixels.count(self.color(switch, "color_accent")), 100)
        self.assertGreater(pixels.count(self.color(switch, "selected_text_color")), 100)

    def test_checks(self):
        for sensitive in (True, False):
            states = []
            for active, mixed in ((False, False), (True, False), (False, True)):
                check = Gtk.CheckButton(active=active, inconsistent=mixed, sensitive=sensitive)
                pixels = self.render(check)
                states.append(bytes().join(pixels))
                if sensitive and not active and not mixed:
                    self.assertGreater(pixels.count(self.color(check, "theme_base_color")), 100)
            self.assertEqual(len(set(states)), 3)

    def test_scrollbar(self):
        for orientation in (Gtk.Orientation.HORIZONTAL, Gtk.Orientation.VERTICAL):
            adj = Gtk.Adjustment(value=25, lower=0, upper=100, page_size=50)
            horizontal = orientation == Gtk.Orientation.HORIZONTAL
            size = (200, -1) if horizontal else (-1, 200)
            for dragging, color, thickness in ((False, "disabled_text_color", 8),
                                               (True, "control_focus", 10)):
                with self.subTest(orientation=orientation, dragging=dragging):
                    bar = Gtk.Scrollbar(orientation=orientation, adjustment=adj)
                    if dragging:
                        bar.get_style_context().add_class("dragging")
                    pixels = self.render(bar, *size)
                    self.assertEqual(len(pixels), 200 * 14)
                    width = bar.get_allocated_width()
                    start = (bar.get_allocated_height() // 2) * width
                    middle = pixels[width // 2::width] if horizontal else pixels[start:start + width]
                    self.assertEqual(middle.count(self.color(bar, color)), thickness)

    def test_radio_selection(self):
        for enabled in (True, False):
            with self.subTest(enabled=enabled):
                selected = Gtk.RadioButton()
                other = Gtk.RadioButton.new_from_widget(selected)
                selected.set_sensitive(enabled)
                other.set_sensitive(enabled)
                selected.set_active(True)
                first = self.render(selected)
                second = self.render(other)
                self.assertNotEqual(first, second)
                name = "color_accent" if enabled else "disabled_text_color"
                self.assertGreater(first.count(self.color(selected, name)), 50)

    def test_slider_fill(self):
        for orientation in (Gtk.Orientation.HORIZONTAL, Gtk.Orientation.VERTICAL):
            scale = Gtk.Scale.new_with_range(orientation, 0, 100, 1)
            scale.set_value(50)
            scale.set_draw_value(False)
            size = (200, -1) if orientation == Gtk.Orientation.HORIZONTAL else (-1, 200)
            pixels = self.render(scale, *size)
            self.assertGreater(pixels.count(self.color(scale, "control_focus")), 150)

    def test_combo_surface(self):
        combo = Gtk.ComboBoxText()
        combo.append_text("Documents")
        combo.set_active(0)
        pixels = self.render(combo)
        self.assertGreater(pixels.count(self.color(combo, "button_color")), 500)

    def test_switch_in_header(self):
        header = Gtk.HeaderBar()
        switch = Gtk.Switch(active=True)
        header.pack_start(switch)
        pixels = self.render(header)
        self.assertGreater(pixels.count(self.color(switch, "color_accent")), 100)

    def test_button_hover(self):
        for icon in (True, False):
            samples = []
            for state in (Gtk.StateFlags.NORMAL, Gtk.StateFlags.PRELIGHT,
                          Gtk.StateFlags.PRELIGHT | Gtk.StateFlags.ACTIVE,
                          Gtk.StateFlags.PRELIGHT | Gtk.StateFlags.FOCUSED):
                button = Gtk.Button(label="Add")
                if icon:
                    button.set_image(Gtk.Image.new_from_icon_name("list-add-symbolic", Gtk.IconSize.BUTTON))
                    button.set_always_show_image(True)
                button.set_state_flags(state, False)
                pixels = self.render(button, 110, 32)
                samples.append(pixels)
            with self.subTest(icon=icon):
                self.assertEqual(len({len(row) for row in samples}), 1)
                for index in (1, 3):
                    changed = sum(max(abs(a-b) for a, b in zip(x, y)) >= 28
                                  for x, y in zip(samples[0], samples[index]))
                    self.assertGreater(changed, len(samples[0]) * 0.45)
                self.assertNotEqual(samples[1], samples[2])

    def test_disabled_control_contrast(self):
        from test_contrast import ratio

        for cls in (Gtk.Button, Gtk.CheckButton, Gtk.RadioButton):
            with self.subTest(control=cls.__name__):
                widget = cls(label="Choice", sensitive=False)
                self.render(widget, 155, 32)
                label = widget.get_child().get_style_context()
                ink = label.get_color(label.get_state())
                fg = bytes(round(v * 255) for v in (ink.red, ink.green, ink.blue))
                bg = self.color(widget, "theme_bg_color")
                self.assertGreaterEqual(ratio("#" + fg.hex(), "#" + bg.hex()), 4.5)
