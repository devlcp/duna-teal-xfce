"""Exercise XFCE style classes in GTK 3 without changing the desktop."""
import ctypes
import unittest

from gi.repository import GObject

from test_controls import Gtk


def styled(widget, *classes):
    for name in classes:
        widget.get_style_context().add_class(name)
    return widget


class Desktop(unittest.TestCase):
    def setUp(self):
        Gtk.Settings.get_default().set_property("gtk-enable-animations", False)
        self.window = Gtk.OffscreenWindow()
        self.addCleanup(self.window.destroy)

    def check_color(self, widget, name, prop="background-color", state=Gtk.StateFlags.NORMAL):
        self.window.show_all()
        ctx = widget.get_style_context()
        ok, color = ctx.lookup_color(name)
        self.assertTrue(ok)
        self.assertEqual(ctx.get_property(prop, state).to_string(), color.to_string())

    def test_panel(self):
        panel = styled(self.window, "xfce4-panel", "background")
        clock = styled(Gtk.Button(label="12:34"), "flat")
        clock.set_name("clock-button")
        panel.add(clock)
        self.check_color(panel, "xfce_panel_bg_color")
        self.check_color(clock, "text_color", "color")
        ctx = panel.get_style_context()
        background = ctx.lookup_color("xfce_panel_bg_color")[1]
        text = ctx.lookup_color("text_color")[1]
        surface = ctx.lookup_color("theme_bg_color")[1]
        self.assertEqual(background.red > 0.5, surface.red > 0.5)
        self.assertGreater(abs(background.red - text.red), 0.5)
        # The theme must leave all available height to the clock, even
        # when the user's font itself needs more than a compact row.
        label = clock.get_child()
        for text in ("12:34", "12:34\n20 December 2026"):
            with self.subTest(text=text):
                label.set_text(text)
                self.assertEqual(clock.get_preferred_height(), label.get_preferred_height())

    def test_compact_clock(self):
        panel = styled(self.window, "xfce4-panel", "background")
        clock = styled(Gtk.Button(label="12:34"), "flat")
        clock.set_name("clock-button")
        panel.add(clock)
        provider = Gtk.CssProvider()
        provider.load_from_data(b"label { font: 14px Sans; }")
        clock.get_child().get_style_context().add_provider(
            provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        panel.show_all()
        self.assertLessEqual(clock.get_preferred_height()[0], 28)

    def test_vertical_clock(self):
        panel = styled(self.window, "xfce4-panel", "background", "vertical")
        clock = styled(Gtk.Button(label="12:34"), "flat")
        clock.set_name("clock-button")
        clock.get_child().set_angle(90)
        panel.add(clock)
        panel.show_all()
        self.assertEqual(clock.get_preferred_width(), clock.get_child().get_preferred_width())

    def test_task(self):
        panel = styled(self.window, "xfce4-panel", "background")
        tasks = styled(Gtk.Box(), "tasklist")
        panel.add(tasks)
        task = styled(Gtk.ToggleButton(), "flat")
        tasks.add(task)
        box = Gtk.Box(spacing=6)
        task.add(box)
        icon = Gtk.Image.new_from_icon_name("folder", Gtk.IconSize.LARGE_TOOLBAR)
        icon.set_pixel_size(22)
        # Match the image padding and packing in Xfce 4.20's tasklist.
        provider = Gtk.CssProvider()
        provider.load_from_data(b"image { padding: 3px; }")
        ctx = icon.get_style_context()
        ctx.add_provider(provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        box.pack_start(icon, False, False, 0)
        label = Gtk.Label(label="Window")
        box.pack_start(label, True, True, 0)
        task.set_active(True)
        self.check_color(task, "color_accent", state=Gtk.StateFlags.CHECKED)
        self.check_color(label, "selected_text_color", "color")
        labeled_width = task.get_preferred_width()[0]
        self.assertEqual(ctx.get_margin(Gtk.StateFlags.NORMAL).left, 0)
        label.hide()
        box.set_child_packing(icon, True, True, 0, Gtk.PackType.START)
        self.assertLessEqual(task.get_preferred_width()[0], 28)
        self.assertLessEqual(task.get_preferred_height()[0], 28)
        size = task.get_preferred_size()[0]
        task.set_active(False)
        ctx.add_class("minimized")
        minimized = task.get_preferred_size()[0]
        self.assertEqual((minimized.width, minimized.height), (size.width, size.height))
        ctx.remove_class("minimized")
        label.show()
        box.set_child_packing(icon, False, False, 0, Gtk.PackType.START)
        self.assertEqual(task.get_preferred_width()[0], labeled_width)

    def test_active_task_menu(self):
        panel = styled(self.window, "xfce4-panel", "background")
        tasks = styled(Gtk.Box(), "tasklist")
        panel.add(tasks)
        task = styled(Gtk.ToggleButton(), "flat")
        tasks.add(task)
        task.set_active(True)
        menu = Gtk.Menu()
        self.addCleanup(menu.destroy)
        menu.attach_to_widget(task, None)
        item = Gtk.MenuItem(label="Minimize")
        menu.append(item)
        menu.show_all()
        self.check_color(item.get_child(), "text_color", "color")
        item.set_state_flags(Gtk.StateFlags.PRELIGHT, False)
        self.check_color(item.get_child(), "selected_text_color", "color")

    def test_sidebar(self):
        side = styled(Gtk.Box(), "sidebar", "shortcuts-pane")
        styled(self.window, "thunar").add(side)
        view = Gtk.TreeView()
        side.add(view)
        self.check_color(view, "thunar_sidebar_bg")
        self.check_color(view, "color_accent", state=Gtk.StateFlags.SELECTED | Gtk.StateFlags.PRELIGHT)

    def test_path_and_files(self):
        box = Gtk.Box()
        styled(self.window, "thunar").add(box)
        path = styled(Gtk.Box(), "path-bar")
        box.add(path)
        button = styled(Gtk.ToggleButton(label="Home"), "path-bar-button")
        path.add(button)
        files = styled(Gtk.Box(), "standard-view")
        box.add(files)
        view = Gtk.IconView()
        files.add(view)
        self.check_color(button, "color_accent", state=Gtk.StateFlags.CHECKED)
        self.check_color(view, "color_accent", state=Gtk.StateFlags.SELECTED)

    def test_thunar_path_arrows(self):
        path = styled(Gtk.Box(), "path-bar")
        styled(self.window, "thunar").add(path)
        for icon in ("pan-start-symbolic", "pan-end-symbolic"):
            button = Gtk.Button.new_from_icon_name(icon, Gtk.IconSize.MENU)
            styled(button, "path-bar-button")
            path.add(button)
            self.window.show_all()
            image = button.get_image()
            padding = image.get_style_context().get_padding(Gtk.StateFlags.NORMAL)
            self.assertEqual(padding.left + padding.right, 0)

    def test_launcher(self):
        panel = styled(self.window, "xfce4-panel", "background")
        launcher = styled(Gtk.ToggleButton(), "flat")
        launcher.set_name("whiskermenu-button")
        launcher.add(Gtk.Image.new_from_icon_name("MXLogoStartDark-THE", Gtk.IconSize.LARGE_TOOLBAR))
        panel.add(launcher)
        self.check_color(launcher, "panel_launcher")
        self.assertEqual(launcher.get_style_context().get_property("background-color", Gtk.StateFlags.NORMAL).alpha, 0)
        self.check_color(launcher, "panel_launcher_hover", state=Gtk.StateFlags.PRELIGHT)
        self.assertLessEqual(launcher.get_preferred_height()[0], 28)

    def thunar_icon_view(self):
        ctypes.CDLL("libexo-2.so.0").exo_icon_view_get_type()
        view = GObject.new(GObject.type_from_name("ExoIconView"))
        files = styled(Gtk.Box(), "standard-view")
        styled(self.window, "thunar").add(files)
        files.add(view)
        self.window.show_all()
        return view

    def test_whisker_category_hover(self):
        self.window.set_name("whiskermenu-window")
        category = Gtk.ToggleButton(label="Accessories")
        self.window.add(category)
        hover = Gtk.StateFlags.PRELIGHT
        self.check_color(category, "color_600", state=hover | Gtk.StateFlags.CHECKED)
        self.check_color(category, "color_600", state=hover | Gtk.StateFlags.ACTIVE)
        ctx = category.get_style_context()
        self.check_color(category, "panel_active", state=hover)
        self.assertGreater(ctx.get_property("border-color", hover).alpha, 0.5)

    def test_whisker_application_list(self):
        self.window.set_name("whiskermenu-window")
        box = Gtk.Box()
        self.window.add(box)
        hover = Gtk.StateFlags.PRELIGHT
        selected = Gtk.StateFlags.SELECTED
        for view in (Gtk.TreeView(), Gtk.IconView()):
            box.add(view)
            with self.subTest(view=type(view).__name__):
                self.check_color(view, "panel_active", state=hover)
                for state in (selected, selected | hover):
                    self.check_color(view, "color_600", state=state)
                    self.check_color(view, "selected_text_color", "color", state)

    def test_whisker_search(self):
        self.window.set_name("whiskermenu-window")
        search = Gtk.SearchEntry()
        self.window.add(search)
        self.check_color(search, "control_focus", "border-color", Gtk.StateFlags.FOCUSED)
        self.check_color(search, "theme_base_color", state=Gtk.StateFlags.FOCUSED)

    def test_thunar_icon_hover(self):
        view = self.thunar_icon_view()
        ctx = view.get_style_context()
        hover = Gtk.StateFlags.PRELIGHT
        self.assertEqual(ctx.get_property("border-radius", hover), 6)
        self.assertEqual(ctx.get_border(hover).left, 0)
        base = ctx.lookup_color("theme_base_color")[1]
        focus = ctx.lookup_color("control_focus")[1]
        fill = ctx.get_property("background-color", hover)
        for channel in ("red", "green", "blue"):
            expected = 0.79 * getattr(base, channel) + 0.21 * getattr(focus, channel)
            self.assertAlmostEqual(getattr(fill, channel), expected, places=3)
        self.check_color(view, "color_accent", state=hover | Gtk.StateFlags.SELECTED)

    def test_thunar_drop_target(self):
        box = styled(Gtk.Box(), "standard-view")
        styled(self.window, "thunar").add(box)
        view = styled(Gtk.TreeView(), "view")
        box.add(view)
        drop = Gtk.StateFlags.DROP_ACTIVE
        ctx = view.get_style_context()
        self.check_color(view, "control_focus", "border-color", drop)
        border = ctx.get_border(drop)
        self.assertEqual((border.left, border.top, border.right, border.bottom), (2, 2, 2, 2))
        for name, edges in (("before", (1, 0)), ("after", (0, 1))):
            ctx.add_class(name)
            border = ctx.get_border(drop)
            self.assertEqual((border.top, border.bottom), edges)
            ctx.remove_class(name)

    def test_thunar_drag(self):
        # Thunar puts rubberband on the view itself.
        view = self.thunar_icon_view()
        ctx = view.get_style_context()
        ctx.add_class("rubberband")
        for state in (Gtk.StateFlags.NORMAL, Gtk.StateFlags.PRELIGHT, Gtk.StateFlags.SELECTED):
            with self.subTest(state=state):
                fill = ctx.get_property("background-color", state)
                self.assertGreater(fill.alpha, 0)
                self.assertLessEqual(fill.alpha, 0.15)
                self.assertEqual(ctx.get_property("border-radius", state), 0)
                self.assertEqual(ctx.get_border(state).left, 1)
        ctx.remove_class("rubberband")
        self.check_color(view, "color_accent", state=Gtk.StateFlags.SELECTED)
