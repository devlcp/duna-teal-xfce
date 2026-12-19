# Changelog

Each version links to its GitHub release and downloads. Dates use Mexico City time.

## [1.1.3](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.1.3) - 2026-12-18

### Fixed

- In Light and Dark, hovered buttons now show a complete teal outline in horizontal and vertical groups.
- GTK 3 numeric fields keep their rounded corners when focused.

### Changed

- GTK 4 button groups have rounded outer corners, more space for icons and clearer disabled states.

## [1.1.2](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.1.2) - 2026-12-18

### Fixed

- The Xfce Window Buttons plugin centers icons when labels are hidden in both themes. The active window keeps its teal underline, and buttons with labels retain their spacing.

## [1.1.1](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.1.1) - 2026-12-18

### Fixed

- In Dark, the Whisker Menu button now has a transparent background at rest and a muted teal highlight on hover or when the menu is open.

If the launcher icon looks too dark, choose a symbolic icon in Whisker Menu settings.

## [1.1.0](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.1.0) - 2026-12-18

### Changed

- Thunar highlights filenames on hover with a soft, rounded teal background. Selected items keep their solid fill.
- Disabled fields, buttons and menus are easier to read in both themes.

### Fixed

- Progress bars retain their teal fill at low values, and vertical sliders have a continuous track.
- Keyboard focus stays visible on hover. GTK 4 highlights only the focused control.

[Compare Light and Dark in GTK 2, GTK 3, GTK 4 and Qt 6](docs/development.md#version-110-visual-audit)

## [1.0.1](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.0.1) - 2026-12-17

### Changed

- Dark uses PNG assets for smoother Xfwm4 window buttons and partially transparent frame corners.

When upgrading Dark from 1.0.0, switch themes and move the old `Duna-Teal-Dark` folder outside `~/.themes/` before extracting the new files. This keeps the old XPM assets separate from the new PNGs.

## [1.0.0](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.0.0) - 2026-12-17

### Added

- Separate Light and Dark packages with GTK 2, 3 and 4 styles, Xfwm4 window frames and Xfce notification themes.
- Translucent drag selection in Thunar, a teal underline for the active task on the panel and distinct hover and keyboard focus states for buttons.
