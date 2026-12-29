# THEME_NAME

Duna Teal for Xfce 1.3.0 · Maintained by devlcp

An independent adaptation of [Desert-XFCE-4.16 Edition](https://www.xfce-look.org/p/1482698/)
by [PaulXFCE](https://www.xfce-look.org/member/455718), creator of
[Desert](https://www.gnome-look.org/p/1449286/).

This standalone theme includes GTK 2, GTK 3, GTK 4, XFWM4 and XFCE notifications.
It does not require the source theme or another variant. Its GTK dark entry
uses the same palette so applications requesting it keep this variant.

Classic keeps the original circular controls. Hybrid uses curved symbols
with teal, ochre, sage and terracotta feedback on hover and press.
Both styles preserve your Xfwm button layout. To match the Hybrid previews,
place Menu, Stick and Shade on the left and Minimize, Maximize and Close
on the right under Window Manager → Style.

If a two-line clock overlaps at larger text sizes, increase the row size in
Panel Preferences.

Keep the full theme directory together. GTK 4 uses the window button graphics
in `gtk-3.0/`, and GTK 3 loads shared stylesheets from the same directory.

If your launcher icon blends into the panel, choose a symbolic icon in Whisker
Menu settings. The theme preserves your icon choice.

When upgrading Dark from 1.0.0, move the old theme folder aside before
extracting. Mixing the previous XPM files with the new PNGs can leave
old window decorations in place.

## Install for your account

Run these commands from the download directory. For Xfce-Look or OpenDesktop,
replace `THEME_NAME.tar.xz` with `THEME_NAME-v1.3.0.tar.xz` in the command below.
If the destination exists, move it aside first to preserve local edits.

```sh
mkdir -p "$HOME/.themes"
test ! -e "$HOME/.themes/THEME_NAME" &&
    tar -xJf THEME_NAME.tar.xz -C "$HOME/.themes"
```

If already extracted, copy the single THEME_NAME directory into
`~/.themes/`. Its immediate children must include `index.theme` and `gtk-3.0/`.

## Activate

Select **THEME_NAME** in each of these XFCE settings.

1. Appearance → Style
2. Window Manager → Style
3. Notifications → Appearance → Theme

Reopen applications that cache their styles. If the panel forces dark mode,
disable that override to follow the selected palette. Icons, fonts, panel layout
and compositor settings remain under your control. Frame shadows require the
XFWM compositor and frame shadows to be enabled in Window Manager Tweaks.

Legacy GTK 2 applications need the Pixmap and Adwaita engines. All editions use
Murrine for button labels. Dark also uses it for menus and combo boxes.
Without Murrine, GTK 2 may warn and draw a white shadow behind disabled text.

Qt 6 applications using qt6gtk2 can show a short filled segment at 0%.
The style draws the same minimum width for several low values.

GTK 4 applications may use their own styles, especially those based on
libadwaita. This package
does not replace global GTK configuration.

## Revert

Restore the previous styles in all three settings before moving the installed
directory out of `~/.themes/`. Keep any other variant you still use.

## Credits and license

The GTK 2 files credit Bridge by ScionicSpectre. The Xfwm4 decoration
is based on Pop Xfwm by Spass. See `COPYING` for the GNU
Library General Public License, version 2. Preserve original notices.
