![Duna Teal for Xfce with Classic and Hybrid in Light and Dark](docs/xfce-look/01-duna-teal.png)

# Duna Teal for Xfce

[![Latest release](https://img.shields.io/github/v/release/devlcp/duna-teal-xfce?style=flat-square&color=396572&label=version)](https://github.com/devlcp/duna-teal-xfce/releases/latest)
![Xfce 4.20](https://img.shields.io/badge/Xfce-4.20-396572?style=flat-square)
![GTK 2, 3 and 4](https://img.shields.io/badge/GTK-2%20%7C%203%20%7C%204-396572?style=flat-square)

Duna Teal brings the colors of the desert to Xfce. Choose warm sand in
**Light** or charcoal in **Dark**, then pick **Classic** circular window
buttons or **Hybrid** curved symbols. All four editions use teal to mark
selections and keyboard focus across GTK applications.

[View Duna Teal on OpenDesktop](https://www.opendesktop.org/p/2384681/)

[Download](#download) · [Gallery](docs/xfce-look/README.md) · [Installation](#install) · [Activate](#activate-in-xfce) · [Wallpapers](#wallpapers) · [Changelog](CHANGELOG.md) · [Xfce-Look](https://www.xfce-look.org/p/2384681/)

## Download

Each download includes a complete theme for GTK 2, 3 and 4, Xfwm4 and
Xfce notifications. Install one edition or keep all four side by side.
Classic keeps the original `Duna-Teal-Light` and `Duna-Teal-Dark` names.

### Classic

| Light | Dark |
| :---: | :---: |
| [![Thunar context menu, Xfce panel, Appearance and progress notification in Light](docs/xfce-look/02-light.png)](docs/xfce-look/02-light.png) | [![Thunar context menu, Xfce panel, Appearance and progress notification in Dark](docs/xfce-look/03-dark.png)](docs/xfce-look/03-dark.png) |
| [Download Light · tar.xz](https://github.com/devlcp/duna-teal-xfce/releases/latest/download/Duna-Teal-Light.tar.xz) | [Download Dark · tar.xz](https://github.com/devlcp/duna-teal-xfce/releases/latest/download/Duna-Teal-Dark.tar.xz) |

### Hybrid

| Light | Dark |
| :---: | :---: |
| [![Hybrid Light desktop with Thunar and Appearance settings](docs/xfce-look/04-hybrid-light.png)](docs/xfce-look/04-hybrid-light.png) | [![Hybrid Dark desktop with Thunar and Appearance settings](docs/xfce-look/05-hybrid-dark.png)](docs/xfce-look/05-hybrid-dark.png) |
| [Download Hybrid Light · tar.xz](https://github.com/devlcp/duna-teal-xfce/releases/latest/download/Duna-Teal-Hybrid-Light.tar.xz) | [Download Hybrid Dark · tar.xz](https://github.com/devlcp/duna-teal-xfce/releases/latest/download/Duna-Teal-Hybrid-Dark.tar.xz) |

[Compare the Hybrid controls in Thunar](Variants/Hybrid/README.md#thunar-previews).

The previews use Papirus icons, Noto Sans and [optional wallpapers](#wallpapers). These are separate from the theme packages.

<details>
<summary>Compare GTK 3 and GTK 4 controls across all four editions</summary>

| Edition | Light | Dark |
| --- | :---: | :---: |
| Classic | [![Classic Light GTK 3 and GTK 4 sample windows](docs/xfce-look/06-light-controls.png)](docs/xfce-look/06-light-controls.png) | [![Classic Dark GTK 3 and GTK 4 sample windows](docs/xfce-look/07-dark-controls.png)](docs/xfce-look/07-dark-controls.png) |
| Hybrid | [![Hybrid Light GTK 3 and GTK 4 sample windows](docs/xfce-look/08-hybrid-light-controls.png)](docs/xfce-look/08-hybrid-light-controls.png) | [![Hybrid Dark GTK 3 and GTK 4 sample windows](docs/xfce-look/09-hybrid-dark-controls.png)](docs/xfce-look/09-hybrid-dark-controls.png) |

</details>

## What's new in 1.3.0

Hybrid gives all six Xfwm buttons distinct symbols. Hover over minimize
to see an ochre circle, maximize for sage, or close for terracotta.
GTK 3 and GTK 4 use matching window buttons. Switching editions preserves
your button layout.

[View full changelog](CHANGELOG.md)

## Features

- Thunar keeps filenames visible through the drag-selection rectangle.
- The panel follows the selected palette and highlights the active task with a teal background.
- Dialogs distinguish keyboard focus, suggested actions and destructive actions.
- Light and Dark have separate GTK 2 assets, GTK 3 and GTK 4 styles, window frames and notification styles.

[Panel and file selection](docs/xfce.png) · [Dialog buttons](docs/dialog-focus.png) · [Notification](docs/notification.png) · [GTK 4 controls](docs/audit-gtk4after.png)

## Install

1. Choose [Light or Dark](#download) and save the `.tar.xz` file. GitHub’s **Download ZIP** contains the source files for all four editions.
2. If you’re upgrading, switch to another theme first. Move the existing variant folder outside `~/.themes/` to preserve local edits and avoid mixing old and new files.
3. Extract the archive into `~/.themes/`. Create the directory if needed. In Thunar, press **Ctrl+H** to show hidden folders.
4. Check that `index.theme` sits directly inside the theme folder, for example `~/.themes/Duna-Teal-Light/index.theme`.

The packages leave your icons, fonts, panel layout and compositor settings alone.

<details>
<summary>Verify the download and install from a terminal</summary>

Save [SHA256SUMS](https://github.com/devlcp/duna-teal-xfce/releases/latest/download/SHA256SUMS) next to the downloaded archive.
Run these commands in that directory. Set `name` to the downloaded filename without `.tar.xz`.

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

## Wallpapers

[![Download Duna Teal wallpapers — Banner Light on the left and Desktop Dark on the right](docs/wallpapers/cover.png)](https://www.opendesktop.org/p/2384738/)

[Download the official Duna Teal wallpapers](https://www.opendesktop.org/p/2384738/)
in 3840 × 2160 (16:9), 3840 × 2400 (16:10) or 3840 × 1600 (ultrawide).

<details>
<summary>View all wallpapers — Desktop &amp; Banner Editions</summary>

### Desktop Edition

These are the backgrounds shown in the Xfce screenshots above.

| Light | Dark |
| :---: | :---: |
| [![Birds above sunlit sand and teal dunes](docs/wallpapers/desktop-light.png)](docs/wallpapers/desktop-light.png) | [![Birds and a glowing sun above dark teal dunes](docs/wallpapers/desktop-dark.png)](docs/wallpapers/desktop-dark.png) |

### Banner Edition

| Light | Dark |
| :---: | :---: |
| [![Amber sun over sand and teal dunes under a cream sky](docs/wallpapers/light.png)](docs/wallpapers/light.png) | [![Amber sun over deep teal dunes under a charcoal sky](docs/wallpapers/dark.png)](docs/wallpapers/dark.png) |

</details>

## Compatibility

- GTK 2 applications need the Pixmap and Adwaita engines.
- Both variants use Murrine for GTK 2 button labels. Dark also uses it for menu labels and combo box text.
- GTK 3 and GTK 4 packages keep the chosen palette even when an application requests the dark stylesheet. Applications with their own styling, including some libadwaita apps, may look different.
- Frame shadows require compositing and frame shadows to be enabled in **Window Manager Tweaks**.

## Troubleshooting

<details>
<summary>The panel stays dark with Light selected</summary>

Open **Panel Preferences** and check the dark mode override. Make sure **Appearance → Style** is set to **Duna-Teal-Light**.

</details>

<details>
<summary>The Whisker Menu icon blends into the panel</summary>

Open Whisker Menu settings and choose a symbolic icon that follows the panel text color.

</details>

<details>
<summary>GTK 2 applications show theme engine warnings</summary>

Check which engine the warning names. Install the missing Pixmap, Adwaita or Murrine engine from your distribution’s repositories, then reopen the application. A missing Murrine engine can also leave a white shadow behind disabled text.

</details>

<details>
<summary>Some applications look different from the previews</summary>

Check the [three Xfce theme settings](#activate-in-xfce) and reopen the application. Some applications provide their own styles or window controls. To match the icons and fonts in the screenshots, see the [desktop setup](docs/xfce-look/README.md#artwork-and-desktop-setup).

</details>

<details>
<summary>My changes don’t appear after an upgrade</summary>

Check that the archive hasn’t created a second theme folder inside the first. When upgrading Dark from 1.0.0, old XPM frames can remain alongside newer PNGs. Follow the [clean installation steps](#install), reselect the theme and reopen affected applications.

</details>

<details>
<summary>How do I uninstall a variant?</summary>

Switch all three [Xfce settings](#activate-in-xfce) back to your previous themes. Move the unwanted variant out of `~/.themes/`.

</details>

## Contributing & feedback

Found a bug or have a suggestion? For visual issues, include the variant, application, GTK version if known, and a screenshot with private details hidden.

[Report an issue](https://github.com/devlcp/duna-teal-xfce/issues) · [Leave feedback on Xfce-Look](https://www.xfce-look.org/p/2384681/)

See the [development guide](docs/development.md) for build commands, tests and visual comparisons.

## Credits and license

An independently maintained adaptation of [Desert-XFCE-4.16 Edition](https://www.xfce-look.org/p/1482698/)
by [PaulXFCE](https://www.xfce-look.org/member/455718), the creator of
[Desert](https://www.gnome-look.org/p/1449286/).

| Contribution | Credit |
| --- | --- |
| Duna Teal adaptation and maintenance | devlcp |
| Original Desert theme and Xfce edition | [PaulXFCE](https://www.xfce-look.org/member/455718) · [GTK 3 source credit](gtk-3.0/main-light.css#L3) |
| GTK 2 foundation | Bridge by ScionicSpectre, credited in [gtkrc](gtk-2.0/gtkrc#L1) |
| Xfwm4 decoration foundation | Pop Xfwm by Spass, credited in [themerc](xfwm4/themerc#L1) |

The project includes the [GNU Library General Public License, version 2](COPYING).
Keep the original attribution and license notices with the files they cover.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-dark.svg">
  <img src="docs/brand/logo-light.svg" alt="Duna Teal" width="220">
</picture>

[Logo files and color guide](docs/brand/README.md)
