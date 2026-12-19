![Duna Teal — Light and dark themes for Xfce](docs/xfce-look/01-duna-teal.png)

# Duna Teal for Xfce

**Version 1.1.3** · [Gallery](docs/xfce-look/README.md) · [Install](#install) · [Activate](#activate-in-xfce) · [Credits and license](#credits-and-license)

An independently maintained adaptation of [Desert-XFCE-4.16 Edition](https://www.xfce-look.org/p/1482698/)
by [PaulXFCE](https://www.gnome-look.org/member/455718), the creator of
[Desert](https://www.gnome-look.org/p/1449286/).

Choose warm sand or charcoal for your Xfce desktop. Both variants use teal
for selections and keyboard focus, with matching styles for Thunar, the
panel, window frames and notifications.

| Light | Dark |
| :---: | :---: |
| [![Thunar and Appearance in Light](docs/xfce-look/02-light.png)](docs/xfce-look/02-light.png) | [![Thunar and Appearance in Dark](docs/xfce-look/03-dark.png)](docs/xfce-look/03-dark.png) |
| [Download Light · tar.xz](dist/Duna-Teal-Light.tar.xz) | [Download Dark · tar.xz](dist/Duna-Teal-Dark.tar.xz) |

Install either variant on its own or keep both and switch between them.
The previews use Papirus icons, Noto Sans and [optional wallpapers](docs/xfce-look/README.md#artwork-and-desktop-setup). These are separate from the theme packages.

<details>
<summary>Compare window controls, sliders and notifications</summary>

| Light | Dark |
| :---: | :---: |
| [![Light controls and progress notification](docs/xfce-look/04-light-controls.png)](docs/xfce-look/04-light-controls.png) | [![Dark controls and progress notification](docs/xfce-look/05-dark-controls.png)](docs/xfce-look/05-dark-controls.png) |

</details>

## What's new in 1.1.3

Both Light and Dark now show a complete teal outline when you hover over
a button in a horizontal or vertical group. GTK 3 numeric fields keep their
rounded corners when focused. In GTK 4, grouped buttons have rounded outer
corners, more room for icons and clearer disabled states.

### Previous changes in 1.1.2

In both Light and Dark, the Xfce **Window Buttons** plugin now centers each icon
on its button when labels are hidden. The active window keeps its teal underline.
Buttons with labels retain their previous spacing.

### Previous changes in 1.1.1

Duna Teal Dark now keeps the Whisker Menu button transparent at rest.
Hovering over it or opening the menu adds a muted teal highlight.
If your launcher icon is too dark, choose a symbolic icon in Whisker Menu settings.

### Previous changes in 1.1.0

Thunar now shows a soft, rounded teal background behind filenames on hover.
Selected items keep their solid fill.
Both variants improve the readability of disabled fields, buttons and menus.
Progress bars keep their teal fill at small values, vertical sliders have a
continuous track, and keyboard focus stays visible over hovered controls.
GTK 4 highlights the focused control without outlining the whole form.

[Compare Light and Dark in GTK 2, GTK 3, GTK 4 and Qt 6](docs/development.md#version-110-visual-audit)

## What changed in this adaptation

- Thunar keeps filenames visible through the drag-selection rectangle.
- The panel follows the selected palette and marks the active task with a teal line.
- Dialogs distinguish keyboard focus, suggested actions and destructive actions.
- Light and Dark have separate GTK 2 assets, GTK 3 and GTK 4 styles, window frames and notification styles.

[Panel and file selection](docs/xfce.png) · [Dialog buttons](docs/dialog-focus.png) · [Notification](docs/notification.png) · [GTK 4 controls](docs/audit-gtk4after.png)

## Wallpapers

[![Download Duna Teal wallpapers — Banner Light on the left and Desktop Dark on the right](docs/wallpapers/cover.png)](https://www.opendesktop.org/p/2384738/)

### Desktop Edition

These are the backgrounds shown in the Xfce screenshots above.

| Light | Dark |
| :---: | :---: |
| [![Birds above sunlit sand and teal dunes](docs/wallpapers/desktop-light.png)](docs/wallpapers/desktop-light.png) | [![Birds and a glowing sun above dark teal dunes](docs/wallpapers/desktop-dark.png)](docs/wallpapers/desktop-dark.png) |

### Banner Edition

| Light | Dark |
| :---: | :---: |
| [![Amber sun over sand and teal dunes under a cream sky](docs/wallpapers/light.png)](docs/wallpapers/light.png) | [![Amber sun over deep teal dunes under a charcoal sky](docs/wallpapers/dark.png)](docs/wallpapers/dark.png) |

[Download the official Duna Teal wallpapers](https://www.opendesktop.org/p/2384738/)
in 3840 × 2160 (16:9), 3840 × 2400 (16:10) or 3840 × 1600 (ultrawide).

## Install

Use the variant archives linked above. GitHub’s **Download ZIP** contains the development files for both variants.

1. Download the **Light** or **Dark** archive above. On GitHub, use **Download raw file** if the link opens a file preview.
2. Extract it into `~/.themes/`. Create the directory if needed. In Thunar, press **Ctrl+H** to show hidden folders.
3. Check that `index.theme` is directly inside the theme folder, for example `~/.themes/Duna-Teal-Light/index.theme`.

**Upgrading Dark from 1.0.0?** Move the old theme folder outside `~/.themes/` before extracting. This keeps the old XPM frames separate from the new PNGs.

If that folder already exists, back up local changes before replacing it.
The packages leave your icons, fonts, panel layout and compositor settings alone.

<details>
<summary>Verify the download and install from a terminal</summary>

Save [SHA256SUMS](dist/SHA256SUMS) next to the downloaded archive.
Run these commands in that directory. For Dark, change `Light` to `Dark` in the first line.

```sh
name=Duna-Teal-Light
grep -F "  $name.tar.xz" SHA256SUMS | sha256sum -c - &&
    mkdir -p "$HOME/.themes" &&
    test ! -e "$HOME/.themes/$name" &&
    tar -xJf "$name.tar.xz" -C "$HOME/.themes"
```

The command stops if verification fails or the destination already exists.

</details>

## Activate in Xfce

Choose the same full theme name in all three places under **Settings**.

| Component | Setting |
| --- | --- |
| Applications and panel | Appearance → Style |
| Window frames | Window Manager → Style |
| Notifications | Notifications → Appearance → Theme |

If the panel stays dark with Light selected, check the dark mode override
in Panel Preferences. Reopen applications that cache their theme.

To uninstall, switch all three settings back to your previous themes, then
move the unwanted variant out of `~/.themes/`.

## Compatibility

- GTK 2 applications need the Pixmap and Adwaita engines.
- Dark uses Murrine for GTK 2 button labels, menu labels and combo box text. Without it, GTK 2 can warn about the missing engine and draw a white shadow behind disabled text.
- GTK 3 and GTK 4 packages keep the chosen palette even when an application requests the dark stylesheet. Applications with their own styling, including some libadwaita apps, may look different.
- Frame shadows require compositing and frame shadows to be enabled in **Window Manager Tweaks**.

## Credits and license

| Contribution | Credit |
| --- | --- |
| Duna Teal adaptation and maintenance | devlcp |
| Original Desert theme and Xfce edition | [PaulXFCE](https://www.gnome-look.org/member/455718) · [GTK 3 source credit](gtk-3.0/main-light.css#L3) |
| GTK 2 foundation | Bridge by ScionicSpectre, credited in [gtkrc](gtk-2.0/gtkrc#L1) |
| Xfwm4 decoration foundation | Pop Xfwm by Spass, credited in [themerc](xfwm4/themerc#L1) |

The project includes the [GNU Library General Public License, version 2](COPYING).
Keep the original attribution and license notices with the files they cover.

## Build and contribute

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-dark.svg">
  <img src="docs/brand/logo-light.svg" alt="Duna Teal" width="220">
</picture>

[Logo files and color guide](docs/brand/README.md)

See the [development guide](docs/development.md) for build commands, tests
and visual comparisons. When reporting a visual issue, include the variant,
application, GTK version if known, and a screenshot with private details hidden.
