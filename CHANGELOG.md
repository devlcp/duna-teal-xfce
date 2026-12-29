# Changelog

Published versions link to GitHub releases. Dates use Mexico City time.

## [1.3.0](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.3.0) - 2026-12-28

- Add Hybrid Light and Hybrid Dark alongside Classic Light and Classic Dark. Classic retains the existing theme names and visual assets.
- Add curved symbols for Menu, Stick, Shade, Minimize, Maximize and Close in Hybrid. Minimize turns ochre on hover, maximize turns sage and close stays terracotta.
- Match GTK 3 and GTK 4 window buttons at 1× and 2×. All four standalone packages share one build and the same palette sources.
- Compare all four editions in the [nine-image gallery](docs/xfce-look/README.md).

## [1.2.5](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.2.5) - 2026-12-22

### Light and Dark

- GTK 2 uses warmer window and field colors, flat buttons and teal focus, with mirrored combo and spin controls. Light drops the disabled text shadow through Murrine.
- GTK 3 highlights unselected tree rows softly on hover in file choosers and system tools.
- Floating GTK 4 dialogs have rounded corners, an outline and shadows that follow keyboard focus, while ordinary modal windows stay unchanged.
- GTK 3 and GTK 4 switches scale with the root font while preserving the minimum track size.
- The five gallery previews now show the current Light and Dark styles.

## [1.2.4](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.2.4) - 2026-12-21

### Light and Dark

- Whisker Menu highlights the search field and makes hovered applications easier to distinguish from the selected one.
- Thunar highlights drop targets while keeping insertion lines distinct. GTK 3 column headers respond to hover and press without changing width.
- Mousepad keeps the close icon visible on the selected tab. GTK 4 draws a single keyboard focus outline on the active tab.
- Inactive tabs have a clearer hover border, and pressed buttons keep their labels in place.
- Focused windows stand out more clearly. Popovers cast stronger shadows in both variants.

## [1.2.3](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.2.3) - 2026-12-21

### Whisker Menu

- Added a teal background and a 1 px outline to Whisker Menu buttons on hover in Light and Dark.
- Kept the solid selection color when the pointer moves over a selected or pressed button.

## [1.2.2](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.2.2) - 2026-12-20

### GTK 4

- Selected text and rows stay visible when focus moves. Lists, tables, dropdowns and the file chooser gain clearer spacing and selection feedback.
- Header bars use the same circular window controls as GTK 3, with symbols on hover, press and keyboard focus. High-resolution displays use the 2× artwork.
- Linked buttons and inline toolbars place rounded corners on the outer edges in right-to-left layouts.

### Xfce panel

- The clock can use the full row height on horizontal panels and the full width on vertical panels. Large two-line clocks may still need a taller row.
- Vertical panels show the active task indicator on the left. Horizontal panels keep it along the bottom.

### Maintenance

- Light and Dark share GTK 3 rules for scrollbars, checkboxes, radio buttons and the Whisker menu. Both archives include the shared files.
- New checks cover GTK stylesheets, resource files, window controls and panel clock spacing.

## [1.2.1](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.2.1) - 2026-12-20

### Text and controls

- Dark links in GTK 3 have stronger contrast. GTK 4 underlines links so they remain recognizable without relying on color.
- Flat text buttons distinguish suggested and destructive actions in both GTK versions. Filled actions keep their existing colors.
- Search hints, entry placeholders, secondary labels and section captions are easier to distinguish from primary text.
- GTK 3 improves subtitle contrast. Inactive window titles remain legible in both variants.

### Menus and sidebars

- Menu shortcuts and disabled items have clearer contrast.
- GTK stack sidebars highlight the current page in teal. GTK 4 adds space around the labels.
- Fixed a GTK 4 popover background that covered the bottom of the menu button.

## [1.2.0](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.2.0) - 2026-12-19

### Desktop

- Thunar has a more distinct sidebar, clearer path arrows and lighter status text. The active tab keeps its solid teal background.
- Xfwm4 window frames have smoother upper corners. Minimize, maximize and close buttons show their symbols on hover and press.
- The Xfce panel highlights the active task in teal. Minimized windows use smaller, dimmer icons while keeping the same click target.
- Notifications have an inset teal accent, larger titles and action buttons, and an 8 px progress bar.

### GTK 3 and GTK 4

- Context menus have clearer separators, submenu arrows and shortcut spacing. GTK 3 reserves less space for empty indicators.
- Tabs give clearer feedback on close buttons and keyboard focus.
- Tooltips use a subtle teal border, 8 px corners and more consistent spacing.
- Fixed scrollbars widen from 8 to 10 px on hover and drag without shifting content. Overlay scrollbars start at 5 px.
- Dialogs separate actions from the message with a fine divider and a shaded footer. GTK 4 also improves title emphasis and button spacing.
- Controls use short transitions of 120–160 ms. Tab selection remains immediate and GTK animation preferences are respected.

## [1.1.5](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.1.5) - 2026-12-19

### Fixed

- In Light and Dark, checkboxes and radio buttons in GTK 3 menus now have visible outlines before hover. Selected options use a teal fill, and their marks stay visible when highlighted.

## [1.1.4](https://github.com/devlcp/duna-teal-xfce/releases/tag/v1.1.4) - 2026-12-19

### Fixed

- Suggested and destructive text buttons outside dialogs now have readable labels and distinct teal and terracotta backgrounds.
- Error and warning fields have higher contrast in both themes. Disabled fields return to neutral colors.
- GTK 4 level bars are visible again, including vertical and segmented bars.
- GTK 4 calendars show the selected date and keyboard focus. Dates in adjacent months are easier to distinguish in GTK 3 and GTK 4.

### Changed

- Level bars use a 6 px track and keep their teal fill at full capacity.
- GTK 4 toggles keep their selection color when the pointer moves away. Numeric fields and their buttons share a single border.
- GTK 4 calendars outline today and show marked dates in bold.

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
