# Developing Duna Teal for Xfce

[Back to the project](../README.md)

## Commits and versioning

### One change per commit

1. Check the current branch, working tree, staged changes and recent history.
   Keep unrelated work intact. Use a dedicated branch for experiments.
2. Commit each complete, verified change separately. Include its tests,
   relevant documentation and generated files. Split stages that can be
   reviewed and reverted independently. Keep local settings, handoff notes,
   backups and temporary previews out of Git.
3. Use an English Conventional Commit subject with an imperative verb and
   a scope, for example `fix(gtk3): clarify Whisker search focus`. Explain
   non-obvious decisions in the body. Record the checks run and their
   results in the commit body or review notes.
4. Stage explicit paths or hunks. Review `git diff --cached` and run
   `git diff --cached --check`. Test the staged change in isolation if
   other edits are present. Verify shared visual changes in Light and Dark,
   including the affected interaction at 1× and 2×. Resolve failures before
   committing. Inspect the resulting commit and remaining working tree.
5. Preserve individual commits when integrating work. Avoid force pushes
   and correct published history with a new commit or a revert.

### Choosing a release number

Review all changes since the last published theme tag. Use the highest
applicable increment and reset lower components to zero.

| Increment | When to use it | Example |
| --- | --- | --- |
| Patch | Compatible fixes and visual refinements | Improve menu contrast |
| Minor | New features that preserve existing setups | Add support for another desktop component |
| Major | Changes that break existing installations or require migration | Rename installed theme directories |

Documentation and test maintenance alone do not require a theme release.
Version the theme, wallpapers and design tokens independently. Use
`X.Y.Z` in the theme documentation and store fields and `vX.Y.Z` for the
annotated Git tag. Never move a published tag or replace a published
package with different contents under the same version.

### Release checklist

- Review the commit range and confirm the target version is unused.
  Update the latest highlights in the README, the installation guide and
  the [changelog](../CHANGELOG.md). Use the Mexico City release date.
- Follow [Build and verify](#build-and-verify). Compare two clean builds
  byte for byte. Extract all four packages into an isolated home and test each
  variant at 1× and 2×. Run the GTK 4 and Qt 6 checks separately. Verify
  the generated manifests, all four archives and their checksums. Keep the
  published archives and their checksum file intact between releases.
- Group the release notes, version references and distribution files in
  `chore(release): prepare vX.Y.Z`. Rebuild from that commit and compare
  the results before tagging. Keep preparation, pushing and publishing
  separate so each can be reviewed.
- At publication, point the annotated tag at the verified release commit.
  Confirm the remote target, publish all four archives and `SHA256SUMS`, then
  download the public assets and compare them with the verified files.
  For store uploads, append `-vX.Y.Z` before `.tar.xz` and match each file
  version to the listing. Verify the active downloads on each storefront.

## Build and verify

Run the commands from the repository root. Use Python 3.9+ with LZMA support and `rsvg-convert` (Debian package `librsvg2-bin`). The packaging
command refreshes the GTK 4 builds, then writes all four archives and their
checksums to `dist/`. It leaves the active desktop settings unchanged.
Classic and Hybrid share the same source files for each palette.
`tools/hybrid.py` generates the Hybrid SVGs and Xfwm button tiles in memory.
Classic keeps the original folder names. Hybrid adds `Hybrid-` before the palette.
See [tokens.json](../tokens.json) for the design token version. Use a temporary checkout
or source copy when testing changes to preserve the published archives.

```sh
python3 -B tools/package.py
python3 -B -m unittest discover -s tools -p test_packages.py
(cd dist && sha256sum -c SHA256SUMS)
```

Publish the four archives and their matching `SHA256SUMS` together.
The source manifest records GTK 4 inputs and outputs. The archive checksums
cover the complete packages, including GTK 2 assets and installation notes.

## Development theme

The GTK 3 and GTK 4 selection palettes pair sand text with teal backgrounds
for 4.86:1 contrast in light mode and 4.74:1 in dark mode. GTK 4 uses white
on green and dark brown on amber. The GTK 3 disabled palette targets 3:1.
Individual applications may override these colors.

Edit GTK 3 palettes in `gtk-3.0/theme-colors/` and GTK 4 colors in `tokens.json`.
Run these checks from this directory after changing the palette.

```sh
python3 tools/build.py
python3 tools/test_contrast.py
sha256sum -c tools/checksums.sha256
```

## Controls

GTK 3 keeps base scrollbar, checkbox, radio and Whisker rules in
`scrollbars.css`, `checks.css` and `whisker.css`. Each variant imports them
from its main stylesheet at the original cascade positions. Shared refinements
in `controls.css`, `indicators.css` and `xfce.css` load afterwards. Register
new stylesheets in both `gtk-3.0/gtk.gresource.xml` and `tools/package.py`.

The GTK 4 generator
styles notebook tabs, menu popovers, text buttons and entries. Keyboard
focus is visible without outlining idle widgets.

In GTK 4, checked text and icon buttons keep the selection palette when
the pointer leaves. Spin buttons draw a single outer edge around the text
and both steppers. Compare these controls at rest, on hover, while pressed,
with keyboard focus and while disabled. Their dimensions should stay fixed.

With a display and PyGObject bindings for GTK 3 and GTK 4, run
`python3 tools/test_controls.py` for both GTK 3 variants and
`python3 tools/check_gtk4.py` for the generated GTK 4 stylesheets.
When testing in a virtual display, set `GTK_THEME` to the extracted edition
for GTK 4 too. The default GTK theme can add padding to level bars.
For Qt 6, use an Xfce session with Noto Sans 10.5 at 96 DPI. With no XSettings
provider, the vertical progress label can measure below 4.5 in Light.
These checks use separate processes because the GTK versions cannot
share a PyGObject interpreter.

GTK 3 previews in light and dark mode — [before](controls-before.png) and [after](controls-after.png).

### Panel orientation and GTK 4 window controls

Check horizontal and vertical Xfce panels at 24, 32, 40 and 48 px. The active
task indicator sits along the bottom in horizontal mode and the left edge in
vertical mode. A rotated clock has no horizontal padding or margins.

GTK 4 uses the variant's GTK 3 title button SVGs via relative paths. Keep both
directories together. Compare normal and maximized windows at 1× and 2×.
Check symbols on hover, press and keyboard focus. In right-to-left layouts,
verify the outer corners of linked buttons and the position of window controls.

GTK 4 draws a shadow and a thin outline on client-decorated dialogs.
Keep the outer blur and offset identical on focus changes. The frame
disappears when GTK reports maximized, fullscreen or tiled states.
Xfwm4 can snap windows without setting a GTK tiled class. Keep the rule
scoped to `window.dialog.csd` so adjacent regular windows meet cleanly.

### GTK 4 lists and text selection

Use a list, a column view, a multiline editor and an entry in the same window.
Select a row and a text range, then open a dropdown. Confirm that the selections
remain visible when focus moves and that pointer feedback differs from selection.
Check the file chooser with a selected file and compare its column headings with
the corresponding cells. Repeat in Light and Dark using the extracted packages.

### Calendars

GTK 3 uses the indeterminate state for adjacent months. GTK 4 exposes
individual day labels. Keep adjacent dates readable on the calendar surface
and use the selection palette for the chosen date. In GTK 4 a solid outline
marks today and a dashed outline tracks keyboard focus before selection.
Check both variants with week numbers on and off, then use the arrow keys
and Space to move and confirm the date.

## XFCE panel and Thunar

Both variants import `gtk-3.0/xfce.css`. The panel follows the light or dark palette and supports a
28 px horizontal layout with icon-only tasks and a transparent Whisker button. Use a symbolic launcher icon for contrast across both palettes.
The active task uses a teal fill, light text and a 2 px indicator. Minimized
windows use smaller icons at 60% opacity. Icon scaling keeps the full click
target in both labeled and icon-only layouts. Thunar uses the same selection
color for shortcuts, files and the current path. The drag rectangle uses a 10% tint and a square 1 px border.

The clock keeps its horizontal spacing and uses the full row height. Test a
two-line digital clock at 100%, 125% and 150% text scale. Xfce sets the row
size independently of the font. With Cantarell Ultra-Bold 12 for the time and
Cantarell 11 for the date, a 28 px row still overlaps at 150%. A 48 px row
fits both lines in the tested setup. Adjust **Panel Preferences → Display →
Row size** or use a single line if space is limited.

[GTK 3 preview](xfce.png) shows sample panel controls and ExoIconView during and after a simulated drag.
It does not capture a live desktop. Run the GTK 3 suite with a display and libexo-2.so.0.

```sh
(
    set -e
    scratch="$(mktemp -d)"
    export HOME="$scratch"
    trap 'rm -rf -- "${scratch:?}"' EXIT
    mkdir "$HOME/.themes"
    ln -s "$PWD" "$HOME/.themes/duna-teal-xfce"
    for mode in light dark; do
        GTK_THEME="duna-teal-xfce:$mode" python3 -B -m unittest discover -s tools
    done
)
```

## Optional Papirus action icons

With Papirus-Light or Papirus-Dark installed under `/usr/share/icons` and
`rsvg-convert` available, generate a local icon theme for each installed variant.

```sh
python3 -B tools/papirus.py ~/.local/share/icons --variant Light
python3 -B tools/papirus.py ~/.local/share/icons --variant Dark
```

Choose **Duna-Papirus-Light** or **Duna-Papirus-Dark** under Appearance → Icons.
Switch back to the original Papirus theme to undo the change. The generator
refuses to overwrite an existing directory. Keep the parent theme installed.

The overlay renders Papirus foreground masks for seven 16 px icons at 1× and
2×. GTK 3 can then use the current text color for Cut, Copy, Paste, Delete,
Trash, Create Archive and Properties. Other sizes link to the original files.
The icon setting applies across applications. Check the same Thunar image menu
at rest and on hover, including the application and wallpaper artwork.
These optional files are generated locally and are outside the theme archives.

## GTK 3 dialog buttons

Keyboard focus uses a single teal edge on standard text buttons.
GTK 3 and GTK 4 share [action styles](../gtk-3.0/actions.css) for non-flat
text buttons inside and outside dialogs. Destructive actions use terracotta
and suggested actions use teal. Disabled actions use neutral colors.
The theme respects GTK action classes regardless of button order or language.

[Focus comparison](dialog-focus.png) shows the original on the left
and the revised style on the right. Each variant shows an unclassified
action, a destructive action and a suggested action.

## GTK 2 and Qt 6 dialog buttons

Run `python3 -B tools/gtk2_controls.py` with Pycairo to regenerate the
flat button, entry, combo and spin control PNGs in both asset directories.
The package builder uses the checked-in PNGs. Keep the fixed borders in
`main.rc` in sync with the tiles. Joined fields have square inner edges
and mirrored corners in right-to-left layouts. Light uses a slightly
lighter disabled edit background than disabled buttons to keep Qt text legible.

The GTK 2 pixmap engine draws the default button underlay before the
normal button face. Keep the `buttondefault` rule above the general box
rules in `gtk-2.0/main.rc`. The 14 × 14 px underlay has a 3.25 px corner
radius and 4 px fixed margins. Light uses `#3a6570` and Dark uses `#8fb3bc`.

Run `python3 -B tools/check_qt6.py` in an X11 session with PyQt6, the
Qt 6 GTK 2 style and the GTK 2 Pixmap engine. It renders the source
variants in temporary home directories. It checks default and ordinary
buttons in normal, hovered, pressed and disabled states.
The checks compare flat button fills with GTK 3 and require at least 4.5:1
for the rendered label in every state. Both variants use Murrine for
button labels to avoid a white shadow behind disabled text. Dark also
uses it for menu labels and combo box text.

### Disabled buttons, checkboxes and radio buttons

Both variants target at least 4.5:1 for the labels on their default surfaces.
GTK 2 and Qt 6 use `@button_disabled_color` and 16 px indicator PNGs.
GTK 3 and GTK 4 use `@disabled_control_text` separately from the slider
and progress bar palette. GTK 4 falls back to the muted text token when
there is no control-specific override. Test empty, checked and mixed states.

### Disabled fields

GTK 2 entries, spin buttons and combo boxes use `@field_disabled_color`.
The Qt 6 GTK 2 style computes disabled edit text from the window background
and a sample button foreground. The `field_palette` rule adjusts that
foreground. This also affects applications using Qt's window and button
text palette. Check normal labels after changing `@field_palette_ink`.

Run `python3 -B tools/check_qt6.py` to check the rendered contrast of all
four field types. The project targets 4.5:1 for disabled Dark fields and
the Light non-editable combo box, and 3.5:1 for disabled Light edits in Qt.
These thresholds are specific to this theme.

### Level bars

GTK 3 and GTK 4 share the level bar rules in `gtk-3.0/indicators.css`.
The 6 px track uses the progress palette, including teal at full capacity.
Check continuous and discrete bars in both orientations, including empty,
low, full and disabled states. Run the GTK 4 check with a display to measure
the actual widget thickness.

### Progress bars

The GTK 2 progress fill uses the Light focus teal (`#3a6570`) and a
deeper shade of the Dark selection teal (`#456068`) for text contrast.
Keep the center color identical in the
horizontal and vertical tiles. The Pixmap engine matches the orientation
of the painted rectangle, so a narrow fill can use the other tile.

`tools/check_qt6.py` checks determinate and indeterminate bars in both
orientations and verifies at least 4.5:1 rendered text contrast on both
sides of the fill boundary. In a 164 px bar, qt6gtk2 sends
the same 4 px fill to GTK for 0%, 1% and 2%. The theme keeps that small
fill visible so early progress remains visible. Native GTK 2 and Qt
Fusion leave the bar empty at 0%.

### Sliders and scrollbars

GTK 2 scales use a 20 px circular handle inside a 26 px target. The
horizontal track tile is 21 × 26 px and the vertical tile is 26 × 21 px.
The 10 px caps leave one stretchable pixel along the direction of travel.
Disabled scales use a neutral track with a muted handle outline.

The active track, handle outline and dragged scrollbar use the GTK 3
focus colors (`#3a6570` in Light and `#8fb3bc` in Dark). Run
`python3 -B tools/check_qt6.py` to check both orientations, the endpoints,
disabled tracks and scrollbar dragging in both layout directions.

## Window frames

[Original XFWM frames](windows-before.png) · [Updated XFWM frames](windows-after.png)
· [GTK 3 light](windows-light.png) · [GTK 3 dark](windows-dark.png)

Run `python3 -B tools/dark_frame.py` to regenerate the sand frame in `xfwm4/`.
Packaging uses the same renderer for the charcoal frame. The 16 px minimize,
maximize and close buttons are plain circles at rest. Each reveals its
symbol and brightens on hover, then shrinks when pressed. Button edges blend into the title bar and the four corners use
partial transparency. GTK 3 applications that draw
their own headers follow the application palette. Maximized, tiled and
fullscreen GTK windows omit the outer shadow.

The reference desktop used Noto Sans Bold 10 and 22% frame shadow
opacity. These are desktop preferences. Installing an archive leaves them
unchanged.

## Notifications, menus and tooltips

GTK 2 and Qt 6 with the GTK 2 style use a 16 px menu indicator slot.
The radio and checkbox overlays are unscaled. Keep the slot aligned with
their PNG dimensions. The Qt check compares rendered indicator bounds
with each tile’s visible area and checks menu text contrast in both variants.
Disabled menu labels use `@menu_disabled_color` independently of other controls.

The XFCE notification style uses the active Duna Teal GTK 3 colors.
Select duna-teal-xfce in Notifications → Appearance when using
this GTK theme. The notification style is a separate XFCE preference.
When switching to an unrelated theme, select Default to restore the
previous notification style.

[Sample notification](notification.png) · [Light menus](popups-light.png)
· [Dark menus](popups-dark.png) · [Light tooltip](tooltip-light.png)
· [Dark tooltip](tooltip-dark.png)

GTK 3 keeps square corners for menus without client-side decorations.
The composited menu and popover surfaces use an 8 px radius. Edit GTK 4
popover and tooltip rules in `tools/build.py` before regenerating the CSS.

## Scrollbars, switches, checkboxes and progress bars

[GTK 3 before](indicators-before.png) · [GTK 3 after](indicators-after.png)
· [GTK 4](indicators-gtk4.png)

GTK 3 imports `gtk-3.0/indicators.css` directly. The GTK 4 generator embeds
the same rules and adds symbolic icons. Rebuild with `python3 tools/build.py`
after editing the shared stylesheet or GTK 4 palette tokens.

Switch sliders use the root font size because GTK 3 suppresses the local
switch font. The fixed track minimum protects small fonts. Compare active
and inactive switches beside large labels with both fill and center alignment.
The slider should stay round, with room for both positions.

The GTK 3 rendering tests cover horizontal and vertical controls, empty
and full progress bars, and the three checkbox states at normal scale.

## Version 1.1.0 visual audit

These controls were rendered from the extracted themes at normal
scale. Compare the enabled and disabled rows, the selected and mixed marks,
and the slider handle against each track. In GTK 3 and GTK 4, Preview shows
pointer hover and Apply has keyboard focus. In Qt 6, Apply is the default
action and the progress bars show 5% and 50%.

| Toolkit | Light | Dark |
| --- | --- | --- |
| GTK 2 | ![Light GTK 2 controls](audit-1.1.0/light-gtk2.png) | ![Dark GTK 2 controls](audit-1.1.0/dark-gtk2.png) |
| GTK 3 | ![Light GTK 3 controls](audit-1.1.0/light-gtk3.png) | ![Dark GTK 3 controls](audit-1.1.0/dark-gtk3.png) |
| GTK 4 | ![Light GTK 4 controls](audit-1.1.0/light-gtk4.png) | ![Dark GTK 4 controls](audit-1.1.0/dark-gtk4.png) |
| Qt 6 with qt6gtk2 | ![Light Qt 6 controls](audit-1.1.0/light-qt6.png) | ![Dark Qt 6 controls](audit-1.1.0/dark-qt6.png) |

GTK 4 propagates `:focus-visible` to ancestors. Pair it with `:focus` to
keep the ring on the current control. Entries and spin buttons use
`:focus-within` so the whole field shows one outline when editing text.

## Visual consistency audit

[GTK 3 before](audit-before.png) · [GTK 3 after](audit-after.png)
· [GTK 4 before](audit-gtk4before.png) · [GTK 4 after](audit-gtk4after.png)

Each sample shows the light palette above the dark one. The GTK 3 sample
includes selected and unselected radio buttons, disabled states, drop-downs,
sliders, switches, checkboxes, progress, scrolling and dialog actions.
GTK 4 samples cover radio buttons, drop-downs and sliders.

Shared scale and progress rules live in `gtk-3.0/indicators.css`. GTK 3
radio buttons and combo boxes use `gtk-3.0/controls.css`. GTK 4 uses
different widget nodes for those two controls, so their rules live in
`tools/build.py`. Keep application-specific overrides in their existing
scope. The GTK 2 packages use separate image sets for the two palettes.

## Button hover

[Before](hover-before.png) · [After](hover-after.png)

The GTK 3 samples show normal, hovered, pressed and disabled states from left
to right. Standard buttons transition to a teal surface over 130 ms. GTK 3
uses the palette's button_hover color for mixed icon and text buttons as
well as text-only actions. GTK 4 uses the button-hover token.
