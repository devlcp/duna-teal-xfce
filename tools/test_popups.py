"""Check transient GTK surfaces with the installed theme."""
from test_controls import Gtk, ROOT
import unittest


class Tooltip(Gtk.OffscreenWindow):
    pass


Tooltip.set_css_name("tooltip")


class Popups(unittest.TestCase):
    def check_surface(self, widget):
        ctx = widget.get_style_context()
        state = Gtk.StateFlags.NORMAL
        for prop, name in (("background-color", "menu_bg_solid_color"), ("color", "text_color")):
            self.assertEqual(ctx.get_property(prop, state).to_string(),
                             ctx.lookup_color(name)[1].to_string())

    def test_notification(self):
        provider = Gtk.CssProvider()
        provider.load_from_path(str(ROOT / "xfce-notify-4.0/gtk.css"))
        window = Gtk.OffscreenWindow()
        self.addCleanup(window.destroy)
        window.set_name("XfceNotifyWindow")
        window.get_style_context().add_provider(provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.check_surface(window)

    def test_tooltip(self):
        tip = Tooltip()
        self.addCleanup(tip.destroy)
        tip.get_style_context().add_class("background")
        self.check_surface(tip)

    def test_popover(self):
        popover = Gtk.Popover()
        self.addCleanup(popover.destroy)
        self.check_surface(popover)

    def test_menu(self):
        menu = Gtk.Menu()
        self.addCleanup(menu.destroy)
        self.assertEqual(menu.get_style_context().get_border(Gtk.StateFlags.NORMAL).left, 1)
        # GTK adds .csd when it maps a composited menu. Keep the square fallback.
        menu.get_toplevel().get_style_context().add_class("csd")
        self.assertEqual(menu.get_style_context().get_property("border-radius", Gtk.StateFlags.NORMAL), 8)
