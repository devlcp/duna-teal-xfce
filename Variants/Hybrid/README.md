# Duna Teal Hybrid

Run `python3 -B tools/package.py` from the repository root to build all
four editions in `dist/`. See [development](../../docs/development.md).
The shared packager uses [hybrid.py](../../tools/hybrid.py) for Hybrid
window decorations. Classic keeps the original theme names.

Each archive contains installation instructions, licensing and attribution.
Xfwm uses 16 px opaque tiles. GTK 3 and GTK 4 share transparent 14 px
and 28 px vectors. Pressed backgrounds contract from 7 to 6.2 px in radius.
On the tested Xfwm desktop the menu button returns to its idle image on
mouse down. The other five buttons display their pressed assets.

## Thunar previews

The screenshots use the Xfwm button layout `OTS|HMC`. Installing the theme
preserves the user's layout.

| Theme | Rest | Minimize | Maximize | Close |
| --- | --- | --- | --- | --- |
| Light | [Rest](Previews/Light.png) | [Hover](Previews/Light-minimize-hover.png) | [Hover](Previews/Light-maximize-hover.png) | [Hover](Previews/Light-close-hover.png) |
| Dark | [Rest](Previews/Dark.png) | [Hover](Previews/Dark-minimize-hover.png) | [Hover](Previews/Dark-maximize-hover.png) | [Hover](Previews/Dark-close-hover.png) |
