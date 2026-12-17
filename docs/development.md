# Developing Duna Teal for Xfce

[Back to the project](../README.md)

## Build and verify

Run the commands from the repository root. Use Python 3 with LZMA support. The packaging
command refreshes the GTK 4 builds, then writes both archives and their
checksums to `dist/`. It leaves the active desktop settings unchanged.
The design token version 1.5.0 is separate from the theme release 1.0.0.

```sh
python3 -B tools/package.py
python3 -B -m unittest discover -s tools -p test_packages.py
(cd dist && sha256sum -c SHA256SUMS)
```

Keep both archives, checksums and manifests in sync with the sources. After
rebuilding an unchanged checkout, `git diff --exit-code` should report no changes.
The README links directly to the two archives in `dist/`.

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

Both GTK 3 variants import `gtk-3.0/controls.css`. The GTK 4 generator
styles notebook tabs, menu popovers, text buttons and entries. Keyboard
focus is visible without outlining idle widgets.

With a display and PyGObject bindings for GTK 3 and GTK 4, run
`python3 tools/test_controls.py` for both GTK 3 variants and
`python3 tools/check_gtk4.py` for the generated GTK 4 stylesheets.
These checks use separate processes because the GTK versions cannot
share a PyGObject interpreter.

GTK 3 previews in light and dark mode — [before](controls-before.png) and [after](controls-after.png).

## XFCE panel and Thunar

Both variants import `gtk-3.0/xfce.css`. The panel follows the light or dark palette and supports a
28 px horizontal layout with icon-only tasks and a dark MX launcher icon.
The active task has a 2 px teal indicator. Thunar uses the same selection
color for shortcuts, files and the current path. The drag rectangle uses a 10% tint and a square 1 px border.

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

## GTK 3 dialog buttons

Keyboard focus uses a single teal edge on standard text buttons. Dialogs
can mark destructive actions in terracotta and suggested actions in teal.
The theme respects GTK action classes regardless of button order or language.

[Focus comparison](dialog-focus.png) shows the original on the left
and the revised style on the right. Each variant shows an unclassified
action, a destructive action and a suggested action.

## Window frames

[Original XFWM frames](windows-before.png) · [Updated XFWM frames](windows-after.png)
· [GTK 3 light](windows-light.png) · [GTK 3 dark](windows-dark.png)

The development theme uses a sand XFWM frame. The Dark package ships its own XPM tiles. GTK 3 applications that draw
their own headers follow the application palette. Maximized, tiled and
fullscreen GTK windows omit the outer shadow.

The reference desktop used Noto Sans Bold 10 and 22% frame shadow
opacity. These are desktop preferences. Installing an archive leaves them
unchanged.

## Notifications, menus and tooltips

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

The GTK 3 rendering tests cover horizontal and vertical controls, empty
and full progress bars, and the three checkbox states at normal scale.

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
