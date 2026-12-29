"""Render Duna Teal widgets with Qt 6 and the GTK 2 style in isolation."""
from ctypes import CDLL, c_void_p
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from package import VARIANTS, files_for
from test_contrast import palette, ratio


class GtkStyle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PyQt6.QtWidgets import QApplication

        cls.name = os.environ["TEST_THEME"]
        # Override XSettings only inside this process, never on the desktop.
        gtk = CDLL("libgtk-x11-2.0.so.0")
        # Qt caches the GTK palette when the application starts.
        gtk.gtk_init(None, None)
        gtk.gtk_settings_get_default.restype = c_void_p
        settings = c_void_p(gtk.gtk_settings_get_default())
        gtk.g_object_set(settings, b"gtk-theme-name", cls.name.encode(), None)
        cls.app = QApplication([])
        if cls.app.style().objectName().lower() != "qt6gtk2":
            raise RuntimeError("The Qt 6 GTK 2 style is required")
        cls.app.processEvents()

    def test_dialog_buttons(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QDialog, QPushButton

        name = self.name
        dialog = QDialog()
        button = QPushButton("OK", dialog)
        button.resize(85, 32)
        accent = "#8fb3bc" if name.endswith("Dark") else "#3a6570"
        mode = "dark" if name.endswith("Dark") else "light"
        gtk3 = palette(f"gtk-3.0/theme-colors/colors-{mode}.css")
        faces = {"normal": gtk3("button_color"), "hover": gtk3("button_hover"),
                 "disabled": gtk3("insensitive_bg_color")}
        for default in (False, True):
            button.setAutoDefault(default)
            button.setDefault(default)
            for state in ("normal", "hover", "pressed", "disabled"):
                with self.subTest(theme=name, default=default, state=state):
                    button.setEnabled(state != "disabled")
                    button.setDown(state == "pressed")
                    button.setAttribute(Qt.WidgetAttribute.WA_UnderMouse, state == "hover")
                    image = button.grab().toImage()
                    for y in (1, 2, 29, 30):
                        left = image.pixelColor(1, y).getRgb()
                        right = image.pixelColor(83, y).getRgb()
                        self.assertLessEqual(max(abs(a - b) for a, b in zip(left, right)), 5)
                    if state == "normal":
                        self.assertEqual(image.pixelColor(42, 0).name() == accent, default)
                    face = image.pixelColor(12, 16).name()
                    self.assertEqual(face, image.pixelColor(12, 6).name())
                    if state == "pressed":
                        self.assertNotIn(face, faces.values())
                    else:
                        self.assertEqual(face, faces[state])
                    # The GTK 2 style can paint a different color than QPalette.
                    ink = max((image.pixelColor(x, y).name()
                               for x in range(24, 61) for y in range(6, 26)),
                              key=lambda color: ratio(color, face))
                    contrast = ratio(ink, face)
                    self.assertGreaterEqual(contrast, 4.5)
                    if state == "normal":
                        enabled_contrast = contrast
                    elif state == "disabled":
                        self.assertLess(contrast, enabled_contrast)

    def test_disabled_choices(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QCheckBox, QRadioButton

        for cls in (QCheckBox, QRadioButton):
            renders = set()
            for state in ("empty", "checked", "mixed"):
                if cls is QRadioButton and state == "mixed":
                    continue
                with self.subTest(theme=self.name, control=cls.__name__, state=state):
                    widget = cls("Choice")
                    widget.resize(155, 32)
                    widget.setChecked(state == "checked")
                    if state == "mixed":
                        widget.setCheckState(Qt.CheckState.PartiallyChecked)
                    widget.setEnabled(False)
                    image = widget.grab().toImage()
                    bg = image.pixelColor(128, 16).name()
                    indicator = tuple(image.pixelColor(x, y).name()
                                      for y in range(6, 26) for x in range(22))
                    renders.add(indicator)
                    self.assertGreaterEqual(max(ratio(c, bg) for c in indicator), 3)
                    text = (image.pixelColor(x, y).name()
                            for y in range(6, 26) for x in range(24, 100))
                    self.assertGreaterEqual(max(ratio(c, bg) for c in text), 4.5)
            self.assertEqual(len(renders), 3 if cls is QCheckBox else 2)

    def test_entry_tiles(self):
        from PyQt6.QtGui import QImage

        mode = "dark" if self.name.endswith("Dark") else "light"
        color = palette(f"gtk-3.0/theme-colors/colors-{mode}.css")
        assets = Path.home() / ".themes" / self.name / "gtk-2.0" / "assets"
        for prefix in ("", "notebook-"):
            for part in ("", "combo-entry-ltr-", "combo-entry-rtl-"):
                for suffix in ("", "-active", "-insensitive"):
                    path = assets / f"{prefix}{part}entry{suffix}.png"
                    with self.subTest(tile=path.name):
                        image = QImage(str(path))
                        self.assertFalse(image.isNull())
                        x, y = image.width() // 2, image.height() // 2
                        background = "entry-background"
                        if suffix == "-insensitive":
                            background += suffix
                        fill = QImage(str(assets / f"{background}.png"))
                        self.assertFalse(fill.isNull())
                        self.assertEqual(image.pixelColor(x, y), fill.pixelColor(0, 0))
                        if suffix != "-insensitive":
                            self.assertEqual(image.pixelColor(x, y).name(), color("theme_base_color"))
                        if suffix == "-active":
                            self.assertEqual(image.pixelColor(x, 0).name(), color("control_focus"))

    def test_field_contrast(self):
        from PyQt6.QtWidgets import QComboBox, QLineEdit, QSpinBox

        combo = QComboBox()
        editable = QComboBox()
        editable.setEditable(True)
        for field in (combo, editable):
            field.addItem("Automatic")
        spin = QSpinBox()
        spin.setValue(25)
        for field in (combo, editable, QLineEdit("Sample"), spin):
            with self.subTest(theme=self.name, field=type(field).__name__,
                              editable=field is editable):
                field.resize(170, 32)
                contrasts = []
                for enabled in (True, False):
                    field.setEnabled(enabled)
                    image = field.grab().toImage()
                    bg = image.pixelColor(114, 16).name()
                    contrasts.append(max(
                        ratio(image.pixelColor(x, y).name(), bg)
                        for x in range(5, 100) for y in range(6, 26)))
                # Qt derives disabled edit text by blending the window palette.
                minimum = 4.5 if field is combo or self.name.endswith("Dark") else 3.5
                self.assertGreaterEqual(contrasts[1], minimum)
                self.assertGreater(contrasts[0], contrasts[1])

    def test_sliders(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QSlider

        accent = "#8fb3bc" if self.name.endswith("Dark") else "#3a6570"
        for orientation in (Qt.Orientation.Horizontal, Qt.Orientation.Vertical):
            horizontal = orientation == Qt.Orientation.Horizontal
            slider = QSlider(orientation)
            slider.resize(*((200, 26) if horizontal else (26, 200)))
            slider.setRange(0, 100)
            for value in (0, 25, 50, 75, 100):
                with self.subTest(orientation=orientation.name, value=value):
                    slider.setValue(value)
                    image = slider.grab().toImage()
                    # Read from the minimum end through the center of the handle.
                    line = [image.pixelColor(i, 13) if horizontal else image.pixelColor(13, 199 - i)
                            for i in range(200)]
                    center = 13 + round(174 * value / 100)
                    for i in range(15, center - 11):
                        self.assertEqual(line[i].name(), accent, i)
                    self.assertNotIn(accent, [c.name() for c in line[center + 12:]])
                    self.assertIn(accent, [c.name() for c in line[center - 10:center - 6]])

            slider.setValue(50)
            slider.setEnabled(False)
            image = slider.grab().toImage()
            with self.subTest(orientation=orientation.name, enabled=False):
                before, after = ((50, 13), (150, 13)) if horizontal else ((13, 150), (13, 50))
                self.assertEqual(image.pixelColor(*before), image.pixelColor(*after))
                self.assertNotEqual(image.pixelColor(*before).name(), accent)

    def test_scrollbar_drag(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtGui import QPainter
        from PyQt6.QtWidgets import QScrollBar, QStyle, QStyleOptionSlider

        accent = "#8fb3bc" if self.name.endswith("Dark") else "#3a6570"
        for orientation in (Qt.Orientation.Horizontal, Qt.Orientation.Vertical):
            bar = QScrollBar(orientation)
            bar.resize(*((200, 13) if orientation == Qt.Orientation.Horizontal else (13, 200)))
            bar.setRange(0, 100)
            bar.setPageStep(50)
            bar.setValue(50)
            for direction in (Qt.LayoutDirection.LeftToRight, Qt.LayoutDirection.RightToLeft):
                with self.subTest(orientation=orientation.name, direction=direction.name):
                    bar.setLayoutDirection(direction)
                    pixmap = bar.grab()
                    center = pixmap.rect().center()
                    normal = pixmap.toImage().pixelColor(center).name()
                    option = QStyleOptionSlider()
                    bar.initStyleOption(option)
                    option.subControls = QStyle.SubControl.SC_All
                    option.activeSubControls = QStyle.SubControl.SC_ScrollBarSlider
                    option.state |= QStyle.StateFlag.State_Sunken | QStyle.StateFlag.State_MouseOver
                    with QPainter(pixmap) as painter:
                        bar.style().drawComplexControl(QStyle.ComplexControl.CC_ScrollBar,
                                                       option, painter, bar)
                    self.assertNotEqual(normal, accent)
                    self.assertEqual(pixmap.toImage().pixelColor(center).name(), accent)

    def test_progress_bars(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QProgressBar

        fill = "#456068" if self.name.endswith("Dark") else "#3a6570"
        for orientation in (Qt.Orientation.Horizontal, Qt.Orientation.Vertical):
            horizontal = orientation == Qt.Orientation.Horizontal
            bar = QProgressBar()
            bar.setOrientation(orientation)
            size = (164, 22) if horizontal else (22, 164)
            bar.resize(*size)
            bar.setRange(0, 100)
            bar.setTextVisible(False)
            centerline = [(i, 11) if horizontal else (11, i) for i in range(164)]
            previous_width = 0
            for value in (0, 1, 2, 5, 25, 50, 75, 100):
                with self.subTest(orientation=orientation.name, value=value):
                    bar.setValue(value)
                    image = bar.grab().toImage()
                    width = sum(image.pixelColor(x, y).name() == fill for x, y in centerline)
                    if value == 0:
                        # qt6gtk2 may ask GTK to paint a 4 px chunk even at zero.
                        self.assertLessEqual(width, 4)
                    else:
                        self.assertGreater(width, 0)
                        self.assertGreaterEqual(width, previous_width)
                        # The 162 px inner track includes the chunk's two 2 px caps.
                        expected = max(0, round(162 * value / 100) - 4)
                        self.assertAlmostEqual(width, expected, delta=3)
                    previous_width = width

            bar.setRange(0, 0)
            image = bar.grab().toImage()
            width = sum(image.pixelColor(x, y).name() == fill for x, y in centerline)
            with self.subTest(orientation=orientation.name, mode="indeterminate"):
                self.assertGreater(width, 4)
                self.assertLess(width, 158)

            bar.setRange(0, 100)
            bar.setValue(50)
            plain = bar.grab().toImage()
            bar.setTextVisible(True)
            labeled = bar.grab().toImage()
            track_sample = (125, 11) if horizontal else (11, 40)
            for surface in (fill, plain.pixelColor(*track_sample).name()):
                with self.subTest(orientation=orientation.name, value=50, surface=surface):
                    visible_contrast = max((
                        ratio(labeled.pixelColor(x, y).name(), surface)
                        for x in range(size[0]) for y in range(size[1])
                        if plain.pixelColor(x, y).name() == surface
                    ), default=1)
                    self.assertGreaterEqual(visible_contrast, 4.5)

    def test_menu_items(self):
        from PyQt6.QtGui import QActionGroup, QImage
        from PyQt6.QtWidgets import QMenu

        for kind in ("radio", "checkbox"):
            menu = QMenu()
            group = QActionGroup(menu)
            for label in ("Unlimited", "Limited at 100 kB/s", "Disabled"):
                item = menu.addAction(label)
                if kind == "radio":
                    group.addAction(item)
                item.setCheckable(True)
            checked, unchecked, disabled = menu.actions()
            checked.setChecked(True)
            disabled.setEnabled(False)
            menu.resize(menu.sizeHint())
            assets = Path.home() / ".themes" / self.name / "gtk-2.0/assets"
            image = menu.grab().toImage()
            for action in (checked, unchecked, disabled):
                rect = menu.actionGeometry(action)
                y0, y1 = rect.top(), rect.bottom() + 1
                bg = image.pixelColor(1, rect.center().y()).name()
                with self.subTest(kind=kind, item=action.text()):
                    # Measure visible ink, not the palette reported by Qt.
                    ink = max((image.pixelColor(x, y).name()
                               for x in range(25, rect.width() - 12)
                               for y in range(y0, y1)), key=lambda c: ratio(c, bg))
                    self.assertGreaterEqual(ratio(ink, bg), 4.5)
                    if action == checked:
                        enabled_contrast = ratio(ink, bg)
                    if action == disabled:
                        self.assertLess(ratio(ink, bg), enabled_contrast)

            for action in (checked, unchecked, disabled):
                for hover in ([False, True] if action.isEnabled() else [False]):
                    with self.subTest(kind=kind, item=action.text(), hover=hover):
                        menu.setActiveAction(action if hover else None)
                        image = menu.grab().toImage()
                        rect = menu.actionGeometry(action)
                        # Compare the visible bounds with the actual tile. Some
                        # hover images intentionally have transparent padding.
                        suffix = "-checked" if action.isChecked() else ""
                        if hover:
                            suffix += "-hover"
                        elif not action.isEnabled():
                            suffix += "-insensitive"
                        tile = QImage(str(assets / f"menu-{kind}{suffix}.png"))
                        self.assertFalse(tile.isNull())
                        expected = [(x, y) for y in range(tile.height())
                                    for x in range(tile.width())
                                    if tile.pixelColor(x, y).alpha()]
                        actual = [(x, y) for y in range(rect.top(), rect.bottom() + 1)
                                  for x in range(2, 24)
                                  if image.pixel(x, y) != image.pixel(1, y)]
                        self.assertTrue(actual)
                        for axis in (0, 1):
                            source = [p[axis] for p in expected]
                            painted = [p[axis] for p in actual]
                            self.assertEqual(max(source) - min(source),
                                             max(painted) - min(painted))


if __name__ == "__main__":
    if "TEST_THEME" in os.environ:
        unittest.main()
    else:
        for variant in VARIANTS:
            name, files = files_for(variant)
            with tempfile.TemporaryDirectory() as home:
                for path, data in files.items():
                    if path.startswith("gtk-2.0/"):
                        target = Path(home, ".themes", name, path)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(data)
                env = dict(os.environ, HOME=home, TEST_THEME=name, QT_SCALE_FACTOR="1",
                           QT_QPA_PLATFORMTHEME="gtk2", QT_STYLE_OVERRIDE="qt6gtk2",
                           GTK_MODULES="", GTK2_RC_FILES="")
                subprocess.run([sys.executable, "-B", __file__], env=env, check=True)
