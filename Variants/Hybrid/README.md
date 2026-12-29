# Duna Teal Hybrid

Independent Light and Dark builds based on the Duna Teal v1.2.5 releases
in ../../dist. Both original archives are checked by SHA-256 before use.

Run `python3 build.py` with Python 3.9+ and rsvg-convert. The build writes
two standalone archives and SHA256SUMS here. It never installs or activates
a theme. Run `python3 verify.py` with Pillow to check file scope and render
the GTK assets. Add `--installed` to compare both local installs.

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
