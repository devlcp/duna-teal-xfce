"""Check the color pairs shipped in both GTK variants."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def luminance(color):
    channels = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
              for v in channels]
    return sum(v * weight for v, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def ratio(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def palette(*paths):
    css = '\n'.join((ROOT / path).read_text() for path in paths)
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    colors = dict(re.findall(r'@define-color\s+(\w+)\s+([#@]\w+);', css))

    def resolve(name):
        value = colors[name]
        return resolve(value[1:]) if value.startswith('@') else value

    return resolve


class Contrast(unittest.TestCase):
    def test_gtk3(self):
        for mode in ('light', 'dark'):
            color = palette(f'gtk-3.0/theme-colors/colors-{mode}.css',
                            f'gtk-3.0/main-{mode}.css')
            for state, minimum in [('theme_selected', 4.5), ('insensitive', 3)]:
                with self.subTest(mode=mode, state=state):
                    self.assertGreaterEqual(ratio(color(state + '_fg_color'),
                                                  color(state + '_bg_color')), minimum)

    def test_adjacent_month_contrast(self):
        for mode, file in (("light", "gtk.css"), ("dark", "gtk-dark.css")):
            for path in (f"gtk-3.0/theme-colors/colors-{mode}.css", "gtk-4.0/" + file):
                with self.subTest(path=path):
                    color = palette(path)
                    other = color("calendar_other")
                    self.assertNotEqual(other, color("text_color"))
                    self.assertGreaterEqual(ratio(other, color("theme_base_color")), 4.5)

    def test_menu_and_sidebar(self):
        for mode, file in (("light", "gtk.css"), ("dark", "gtk-dark.css")):
            gtk3 = palette(f"gtk-3.0/theme-colors/colors-{mode}.css")
            gtk4 = palette("gtk-4.0/" + file)
            for color, surface in ((gtk3, "menu_bg_solid_color"), (gtk4, "popover_bg_color")):
                with self.subTest(mode=mode, surface=surface):
                    disabled = ratio(color("menu_disabled_fg"), color(surface))
                    self.assertGreaterEqual(disabled, 4.5)
                    self.assertLess(disabled, ratio(color("text_color"), color(surface)))
                    self.assertGreaterEqual(ratio(color("selected_text_color"), color("color_accent")), 4.5)

    def test_secondary_labels(self):
        for mode, file in (("light", "gtk.css"), ("dark", "gtk-dark.css")):
            for path in (f"gtk-3.0/theme-colors/colors-{mode}.css", "gtk-4.0/" + file):
                color = palette(path)
                for surface in ("theme_bg_color", "theme_base_color"):
                    with self.subTest(path=path, surface=surface):
                        contrast = ratio(color("disabled_control_text"), color(surface))
                        self.assertGreaterEqual(contrast, 4.5)
                        self.assertLess(contrast, ratio(color("text_color"), color(surface)))

    def test_placeholder_contrast(self):
        for mode, file in (("light", "gtk.css"), ("dark", "gtk-dark.css")):
            gtk3 = palette(f"gtk-3.0/theme-colors/colors-{mode}.css")
            gtk4 = palette("gtk-4.0/" + file)
            hint = gtk3("placeholder_text_color")
            self.assertEqual(hint, gtk4("placeholder_text_color"))
            for version, color in ((3, gtk3), (4, gtk4)):
                with self.subTest(mode=mode, gtk=version):
                    surface = color("theme_base_color")
                    self.assertGreaterEqual(ratio(hint, surface), 4.5)
                    self.assertLess(ratio(hint, surface), ratio(color("text_color"), surface))

    def test_flat_action_labels(self):
        for mode, file in (("light", "gtk.css"), ("dark", "gtk-dark.css")):
            gtk3 = palette(f"gtk-3.0/theme-colors/colors-{mode}.css")
            gtk4 = palette("gtk-4.0/" + file)
            for role in ("flat_suggested", "flat_destructive"):
                with self.subTest(mode=mode, role=role):
                    fg = gtk4(role)
                    self.assertEqual(fg, gtk3(role))
                    for surface in ("theme_bg_color", "theme_base_color"):
                        bg = gtk4(surface)
                        hover = "#" + "".join(
                            f"{round((int(bg[i:i+2], 16)*232 + int(fg[i:i+2], 16)*23)/255):02x}"
                            for i in (1, 3, 5))
                        self.assertGreaterEqual(ratio(fg, bg), 4.5)
                        self.assertGreaterEqual(ratio(fg, hover), 4.5)

    def test_action_hover(self):
        for mode in ("light", "dark"):
            color = palette(f"gtk-3.0/theme-colors/colors-{mode}.css", "gtk-3.0/actions.css")
            for role in ("color_accent", "dialog_danger"):
                # The 5% white hover overlay is the lightest enabled state.
                fill = color(role)
                hover = "#" + "".join(f"{round(int(fill[i:i+2], 16)*0.95 + 255*0.05):02x}"
                                      for i in (1, 3, 5))
                with self.subTest(mode=mode, role=role):
                    self.assertGreaterEqual(ratio("#ffffff", hover), 4.5)

    def test_validation_fields(self):
        for mode, file in (("light", "gtk.css"), ("dark", "gtk-dark.css")):
            gtk3 = palette(f"gtk-3.0/theme-colors/colors-{mode}.css")
            gtk4 = palette("gtk-4.0/" + file)
            for role in ("field_error", "field_warning"):
                with self.subTest(mode=mode, role=role):
                    self.assertEqual(gtk3(role), gtk4(role))
                    for colors in (gtk3, gtk4):
                        self.assertGreaterEqual(ratio(colors(role), colors("theme_base_color")), 4.5)

    def test_gtk4(self):
        for file in ('gtk.css', 'gtk-dark.css'):
            color = palette('gtk-4.0/' + file)
            self.assertGreaterEqual(ratio(color("disabled_control_text"), color("theme_bg_color")), 4.5)
            for state in ('theme_selected', 'accent', 'success', 'warning', 'error', 'destructive'):
                with self.subTest(file=file, state=state):
                    self.assertGreaterEqual(ratio(color(state + '_fg_color'),
                                                  color(state + '_bg_color')), 4.5)


if __name__ == '__main__':
    unittest.main()
