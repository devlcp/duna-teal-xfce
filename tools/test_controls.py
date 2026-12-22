"""Check the installed GTK 3 theme with real widget style contexts."""
import os
import subprocess
import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("GTK_THEME", ROOT.name)

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk


def hex_color(rgba, surface=None):
    channels = (rgba.red, rgba.green, rgba.blue)
    if surface is not None:
        base = (surface.red, surface.green, surface.blue)
        channels = [a * rgba.alpha + b * (1 - rgba.alpha) for a, b in zip(channels, base)]
    return "#" + "".join(f"{round(c * 255):02x}" for c in channels)


class Controls(unittest.TestCase):
    def setUp(self):
        Gtk.Settings.get_default().set_property("gtk-enable-animations", False)
        self.window = Gtk.OffscreenWindow()
        self.addCleanup(self.window.destroy)
        self.box = Gtk.Box()
        self.window.add(self.box)

    def style(self, widget, flags=Gtk.StateFlags.NORMAL):
        self.box.add(widget)
        self.window.show_all()
        context = widget.get_style_context()
        context.set_state(flags)
        return lambda prop: context.get_property(prop, flags)

    def test_gtk3_stylesheets(self):
        for entry in ("gtk.css", "gtk-dark.css"):
            with self.subTest(entry=entry):
                provider = Gtk.CssProvider()
                errors = []
                provider.connect("parsing-error", lambda p, section, err: errors.append(str(err)))
                provider.load_from_path(str(ROOT / "gtk-3.0" / entry))
                self.assertEqual(errors, [])

    def test_header_subtitle_contrast(self):
        from test_contrast import ratio

        for selected in (False, True):
            bar = Gtk.HeaderBar()
            if selected:
                bar.get_style_context().add_class("selection-mode")
            self.box.add(bar)
            for name in ("title", "subtitle"):
                label = Gtk.Label(label=name)
                ctx = label.get_style_context()
                ctx.add_class(name)
                bar.pack_start(label)
                self.window.show_all()
                bg = ctx.lookup_color("color_accent" if selected else "headerbar_color")[1]
                for state in (Gtk.StateFlags.NORMAL, Gtk.StateFlags.BACKDROP):
                    with self.subTest(selected=selected, name=name, state=state):
                        ctx.set_state(state)
                        fg = ctx.get_color(state)
                        fg.alpha *= ctx.get_property("opacity", state)
                        self.assertGreaterEqual(ratio(hex_color(fg, bg), hex_color(bg)), 4.5)

    def test_link_contrast(self):
        from test_contrast import ratio

        link = Gtk.LinkButton.new_with_label("https://example.org", "Xfwm4 theme")
        self.box.add(link)
        self.window.show_all()
        ctx = link.get_style_context()
        surface = ctx.lookup_color("theme_bg_color")[1]
        self.assertGreaterEqual(ratio(hex_color(ctx.get_color(Gtk.StateFlags.LINK)),
                                      hex_color(surface)), 4.5)

    def test_flat_action_contrast(self):
        from test_contrast import ratio

        flags = Gtk.StateFlags
        for role in ("suggested-action", "destructive-action"):
            button = Gtk.Button(label="Action")
            ctx = button.get_style_context()
            ctx.add_class("flat")
            ctx.add_class(role)
            self.box.add(button)
            self.window.show_all()
            surface = ctx.lookup_color("theme_bg_color")[1]
            for state in (flags.NORMAL, flags.PRELIGHT, flags.FOCUSED,
                          flags.ACTIVE | flags.PRELIGHT, flags.CHECKED):
                with self.subTest(role=role, state=state):
                    ctx.set_state(state)
                    bg = ctx.get_property("background-color", state)
                    if state == flags.NORMAL:
                        self.assertEqual(bg.alpha, 0)
                    self.assertGreaterEqual(ratio(hex_color(ctx.get_color(state)),
                                                  hex_color(bg, surface)), 4.5)

    def test_button(self):
        self.assertEqual(self.style(Gtk.Button(label="Open"))("min-height"), 26)

    def test_linked_hover_separator(self):
        self.check_hover_separator("linked")

    def test_panel_preferences_hover_separator(self):
        self.check_hover_separator("inline-toolbar")

    def test_vertical_hover_separator(self):
        for style_class in ("linked", "inline-toolbar"):
            with self.subTest(style=style_class):
                self.check_hover_separator(style_class, Gtk.Orientation.VERTICAL)

    def check_hover_separator(self, style_class, orientation=Gtk.Orientation.HORIZONTAL):
        group = Gtk.Box(orientation=orientation)
        vertical = orientation == Gtk.Orientation.VERTICAL
        edge = "border-top-color" if vertical else "border-left-color"
        group.get_style_context().add_class(style_class)
        self.box.add(group)
        buttons = [Gtk.Button(label="Add"), Gtk.Button(label="Remove"),
                   Gtk.Button.new_from_icon_name("open-menu-symbolic", Gtk.IconSize.MENU),
                   Gtk.Button.new_from_icon_name("dialog-information-symbolic", Gtk.IconSize.MENU)]
        for button in buttons:
            group.add(button)
        buttons[-1].set_sensitive(False)
        self.window.show_all()
        size = group.get_preferred_size()
        for button, neighbor in zip(buttons, buttons[1:]):
            ctx = neighbor.get_style_context()
            state = ctx.get_state()
            original = ctx.get_property(edge, state)
            if vertical:
                self.assertEqual(ctx.get_border(state).top, 1)
                self.assertEqual(ctx.get_border(state).right, 1)
            button.set_state_flags(Gtk.StateFlags.PRELIGHT, False)
            self.assertEqual(ctx.get_property(edge, state),
                             ctx.lookup_color("control_focus")[1])
            self.assertEqual(group.get_preferred_size()[0].width, size[0].width)
            self.assertEqual(group.get_preferred_size()[0].height, size[0].height)
            button.unset_state_flags(Gtk.StateFlags.PRELIGHT)
            self.assertEqual(ctx.get_property(edge, state), original)

    def test_tree_row_hover(self):
        view = Gtk.TreeView()
        self.box.add(view)
        self.window.show_all()
        ctx = view.get_style_context()
        flags = Gtk.StateFlags
        hover = flags.PRELIGHT
        fill = ctx.lookup_color("tree_row_hover")[1]
        self.assertEqual(ctx.get_property("background-color", hover), fill)
        self.assertEqual(ctx.get_color(hover), ctx.lookup_color("text_color")[1])
        self.assertNotEqual(ctx.get_property("background-color", flags.NORMAL), fill)
        for state in (flags.SELECTED, flags.SELECTED | flags.FOCUSED, flags.INSENSITIVE):
            with self.subTest(state=state):
                for prop in ("background-color", "color"):
                    self.assertEqual(ctx.get_property(prop, state | hover),
                                     ctx.get_property(prop, state))
        ctx.add_class("rubberband")
        self.assertNotEqual(ctx.get_property("background-color", hover), fill)

    def test_sortable_column_heading(self):
        view = Gtk.TreeView()
        column = Gtk.TreeViewColumn(title="Name")
        column.set_clickable(True)
        view.append_column(column)
        self.box.add(view)
        self.window.show_all()
        button = column.get_button()
        ctx = button.get_style_context()
        flags = Gtk.StateFlags
        for state, fill, ink in (
            (flags.PRELIGHT, "panel_active", "text_color"),
            (flags.ACTIVE | flags.PRELIGHT, "color_600", "selected_text_color"),
        ):
            with self.subTest(state=state):
                self.assertEqual(ctx.get_property("background-color", state), ctx.lookup_color(fill)[1])
                self.assertEqual(ctx.get_color(state), ctx.lookup_color(ink)[1])

    def test_selected_tab_close_icon(self):
        tabs = Gtk.Notebook()
        self.box.add(tabs)
        close = Gtk.Button.new_from_icon_name("window-close", Gtk.IconSize.MENU)
        close.set_relief(Gtk.ReliefStyle.NONE)
        tabs.append_page(Gtk.Label(label="Document"), close)
        tabs.append_page(Gtk.Label(label="Other"), Gtk.Label(label="Other"))
        self.window.show_all()
        ctx = close.get_image().get_style_context()
        self.assertEqual(ctx.get_color(ctx.get_state()), ctx.lookup_color("selected_text_color")[1])

    def test_button_states(self):
        def color(state):
            return self.style(Gtk.Button(label="Open"), state)("background-color").to_string()

        states = (Gtk.StateFlags.NORMAL, Gtk.StateFlags.PRELIGHT, Gtk.StateFlags.ACTIVE)
        self.assertEqual(len({color(state) for state in states}), 3)

    def test_pressed_text_button(self):
        flags = Gtk.StateFlags
        button = Gtk.Button(label="Open")
        ctx = button.get_style_context()
        self.box.add(button)
        self.window.show_all()
        size = button.get_preferred_size()[0]
        for state in (flags.ACTIVE, flags.ACTIVE | flags.PRELIGHT | flags.FOCUSED):
            button.set_state_flags(state, True)
            self.assertEqual(ctx.get_property("background-color", state),
                             ctx.lookup_color("color_600")[1])
            self.assertEqual(ctx.get_color(state), ctx.lookup_color("selected_text_color")[1])
            current = button.get_preferred_size()[0]
            self.assertEqual((current.width, current.height), (size.width, size.height))

    def test_focused_text_button(self):
        button = Gtk.Button(label="Delete")
        style = self.style(button, Gtk.StateFlags.FOCUSED)
        focus = button.get_style_context().lookup_color("control_focus")[1]
        self.assertEqual(style("border-color").to_string(), focus.to_string())
        self.assertEqual(style("outline-width"), 0)
        self.assertEqual(style("min-height"), 26)

    def test_standalone_actions(self):
        flags = Gtk.StateFlags
        for role, fill in (("suggested-action", "color_accent"),
                           ("destructive-action", "dialog_danger")):
            button = Gtk.Button(label="Action")
            ctx = button.get_style_context()
            ctx.add_class(role)
            self.box.add(button)
            self.window.show_all()
            size = button.get_preferred_size()[0]
            for state in (flags.NORMAL, flags.PRELIGHT, flags.ACTIVE | flags.PRELIGHT,
                          flags.FOCUSED, flags.FOCUSED | flags.PRELIGHT, flags.INSENSITIVE):
                with self.subTest(role=role, state=state):
                    button.set_state_flags(state, True)
                    disabled = state == flags.INSENSITIVE
                    expected = "theme_bg_color" if disabled else fill
                    self.assertEqual(ctx.get_property("background-color", state),
                                     ctx.lookup_color(expected)[1])
                    fg = ctx.get_color(state)
                    if disabled:
                        self.assertEqual(fg, ctx.lookup_color("disabled_control_text")[1])
                    else:
                        self.assertEqual(fg.to_string(), "rgb(255,255,255)")
                    current = button.get_preferred_size()[0]
                    self.assertEqual((size.width, size.height), (current.width, current.height))

    def test_dialog_footer(self):
        for dialog in (Gtk.Dialog(use_header_bar=0), Gtk.MessageDialog(text="Confirm")):
            self.addCleanup(dialog.destroy)
            button = dialog.add_button("Cancel", Gtk.ResponseType.CANCEL)
            area = button.get_parent()
            footer = area.get_parent().get_style_context()
            state = Gtk.StateFlags.NORMAL
            with self.subTest(dialog=type(dialog).__name__):
                self.assertEqual(footer.get_border(state).top, 1)
                self.assertGreaterEqual(footer.get_padding(state).top, 8)
                self.assertGreaterEqual(button.get_style_context().get_margin(state).left, 4)

    def test_dialog_actions(self):
        dialog = Gtk.MessageDialog(text="Confirm")
        self.addCleanup(dialog.destroy)
        for role in ("destructive-action", "suggested-action"):
            button = dialog.add_button(role, Gtk.ResponseType.OK)
            ctx = button.get_style_context()
            ctx.add_class(role)
            button.show()
            for state in (Gtk.StateFlags.NORMAL, Gtk.StateFlags.FOCUSED,
                          Gtk.StateFlags.PRELIGHT, Gtk.StateFlags.ACTIVE):
                with self.subTest(role=role, state=state):
                    background = ctx.get_property("background-color", state)
                    self.assertEqual(background.alpha, 1)
                    self.assertEqual(ctx.get_property("min-height", state), 26)
                    expected = "dialog_danger" if role == "destructive-action" else "color_accent"
                    if state == Gtk.StateFlags.NORMAL:
                        self.assertEqual(background.to_string(), ctx.lookup_color(expected)[1].to_string())

    def test_validation_fields(self):
        flags = Gtk.StateFlags
        for role in ("error", "warning"):
            for widget in (Gtk.Entry(), Gtk.SpinButton.new_with_range(0, 99, 1)):
                ctx = widget.get_style_context()
                ctx.add_class(role)
                self.box.add(widget)
                self.window.show_all()
                size = widget.get_preferred_size()[0]
                for state in (flags.NORMAL, flags.PRELIGHT, flags.FOCUSED,
                              flags.FOCUSED | flags.PRELIGHT, flags.INSENSITIVE):
                    with self.subTest(role=role, widget=type(widget).__name__, state=state):
                        widget.set_state_flags(state, True)
                        if state == flags.INSENSITIVE:
                            self.assertEqual(ctx.get_color(state), ctx.lookup_color("disabled_text_color")[1])
                        else:
                            color = ctx.lookup_color("field_" + role)[1]
                            self.assertEqual(ctx.get_color(state), color)
                            self.assertEqual(ctx.get_property("border-color", state), color)
                            self.assertEqual(ctx.get_property("background-color", state),
                                             ctx.lookup_color("theme_base_color")[1])
                        current = widget.get_preferred_size()[0]
                        self.assertEqual((current.width, current.height), (size.width, size.height))

    def test_calendar_dates(self):
        calendar = Gtk.Calendar()
        self.style(calendar)
        ctx = calendar.get_style_context()
        flags = Gtk.StateFlags
        self.assertEqual(ctx.get_color(flags.INCONSISTENT), ctx.lookup_color("calendar_other")[1])
        self.assertEqual(ctx.get_color(flags.SELECTED), ctx.lookup_color("selected_text_color")[1])
        self.assertEqual(ctx.get_property("background-color", flags.SELECTED),
                         ctx.lookup_color("theme_selected_bg_color")[1])

    def test_entry_focus(self):
        normal = self.style(Gtk.Entry())("border-color")
        focused = self.style(Gtk.Entry(), Gtk.StateFlags.FOCUSED)("border-color")
        self.assertNotEqual(normal.to_string(), focused.to_string())

    def test_disabled_entry(self):
        entry = Gtk.Entry()
        color = self.style(entry, Gtk.StateFlags.INSENSITIVE)("color")
        ok, expected = entry.get_style_context().lookup_color("disabled_text_color")
        self.assertTrue(ok)
        self.assertEqual(color.to_string(), expected.to_string())

    def test_entry(self):
        self.assertEqual(self.style(Gtk.Entry())("min-height"), 28)

    def test_spin_button_inner_entry(self):
        spin = Gtk.SpinButton.new_with_range(0, 99, 1)
        self.style(spin)
        # GTK 3 exposes the embedded entry as a CSS node, not a child widget.
        path = spin.get_path().copy()
        node = path.append_type(Gtk.Entry)
        path.iter_set_object_name(node, "entry")
        inner = Gtk.StyleContext()
        inner.set_path(path)
        inner.set_parent(spin.get_style_context())
        for state in (Gtk.StateFlags.NORMAL, Gtk.StateFlags.FOCUSED,
                      Gtk.StateFlags.INSENSITIVE):
            with self.subTest(state=state):
                inner.set_state(state)
                self.assertEqual(inner.get_property("background-color", state).alpha, 0)

    def test_menu(self):
        menu = Gtk.Menu()
        self.addCleanup(menu.destroy)
        item = Gtk.MenuItem(label="Open")
        menu.append(item)
        menu.show_all()
        self.assertEqual(item.get_style_context().get_padding(Gtk.StateFlags.NORMAL).left, 10)

    def test_tabs(self):
        book = Gtk.Notebook()
        self.box.add(book)
        child = Gtk.Box()
        label = Gtk.Label(label="Tab")
        book.append_page(child, label)
        book.set_tab_reorderable(child, True)
        self.window.show_all()
        self.assertGreaterEqual(child.get_allocation().y, 28)


if __name__ == "__main__":
    for variant in ("light", "dark"):
        os.environ["GTK_THEME"] = ROOT.name + ":" + variant
        subprocess.run([sys.executable, "-B", "-m", "unittest", "test_controls"],
                       cwd=ROOT / "tools", check=True)
