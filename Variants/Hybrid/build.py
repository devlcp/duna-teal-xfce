"""Build both standalone Hybrid themes from the unchanged Duna Teal 1.2.5 release."""
from hashlib import sha256
from pathlib import Path
import io
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parent
BASE = {
    "Light": "49d122c6e89808618437e260a2b10b56e870fc1ddccf3720db0049e01ae8b804",
    "Dark": "03242fba4415c7bde0d500d294e886021c25b6613351492c38b7139d6399acab",
}
# Light hover, Dark hover, Light press, Dark press
FACES = {
    "default": ("#32616b", "#a6d1da", "#214852", "#86b9c5"),
    "minimize": ("#805008", "#dfb967", "#653c06", "#caa04a"),
    "maximize": ("#286046", "#95bba6", "#194a35", "#79aa8d"),
    "close": ("#aa4934", "#ee9d82", "#873522", "#dd8065"),
}
STATES = {"": "active", "-backdrop": "inactive", "-hover": "prelight", "-active": "pressed"}
PATHS = {
    "menu": "M2.8 5.4C5.8 2.5 8.2 7.5 11.2 4.6M2.8 9.4C5.8 6.5 8.2 11.5 11.2 8.6",
    "stick": "M4.6 2.7Q7 2 9.4 2.7L9 6Q10.5 7 10.5 8Q7 7 3.5 8Q3.5 7 5 6ZM7 8V12",
    "shade": "M3.5 3.5H10.5M3 10Q7 3.5 11 10",
    "shade-toggled": "M3.5 3.5H10.5M3 7Q7 13.5 11 7",
    "minimize": "M2.8 7Q7 12 11.2 7",
    "maximize": "M2.8 8.5Q7 2 11.2 8.5",
    "restore": "M3 5.5Q7 11 11 5.5M4 11H10",
    "close": "M3.6 3.6Q7 8 10.4 10.4M10.4 3.6Q7 8 3.6 10.4",
}
PATHS["stick-toggled"] = PATHS["stick"]


def icon(action, state, dark, scale=1, frame=False):
    ink = "#b7d9df" if dark else "#193b43"
    bg = "#45403a" if dark else "#c9c3b9"
    if action == "close":
        ink = "#ffac91" if dark else "#883b2b"
    face = ""
    if state == "inactive":
        bg, ink = ("#373431", "#ada69d") if dark else ("#d5d1ca", "#706960")
    elif state in ("prelight", "pressed"):
        pressed = state == "pressed"
        key = "maximize" if action == "restore" else action
        color = FACES.get(key, FACES["default"])[2 * pressed + dark]
        radius = 6.2 if pressed else 7
        face = f'<circle cx="7" cy="7" r="{radius}" fill="{color}"/>'
        ink = "#392d26" if dark else "#ffffff"
    fill = ink if action == "stick-toggled" else "none"
    width = 1.45 if action.startswith("stick") else 1.6
    shape = (f'{face}<path d="{PATHS[action]}" fill="{fill}" stroke="{ink}" '
             f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')
    size = 14
    if frame:
        # Xfwm needs opaque edges. GTK draws on the application's header instead.
        size = 16
        shape = f'<rect width="16" height="16" fill="{bg}"/><g transform="translate(1 1)">{shape}</g>'
    dim = size * scale
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{dim}" height="{dim}" '
            f'viewBox="0 0 {size} {size}">{shape}</svg>\n').encode()


def build(mode):
    dark = mode == "Dark"
    old, name = f"Duna-Teal-{mode}", f"Duna-Teal-Hybrid-{mode}"
    base = ROOT.parents[1] / "dist" / f"{old}.tar.xz"
    if sha256(base.read_bytes()).hexdigest() != BASE[mode]:
        raise ValueError(f"Unexpected base package: {base}")
    with tarfile.open(base) as source:
        files = {m.name.removeprefix(old + "/"): source.extractfile(m).read()
                 for m in source if m.isfile()}
    files["index.theme"] = files["index.theme"].replace(old.encode(), name.encode())
    readme = files["README.md"].decode().replace(old, name)
    files["README.md"] = (readme.split("Version 1.2.5")[0] +
                          (ROOT / "install.md").read_text().replace("THEME_NAME", name)).encode()
    folder = "gtk-3.0/theme-graphics/title-buttons" + ("-dark" if dark else "")
    for action in ("close", "maximize", "minimize", "restore"):
        for suffix, state in STATES.items():
            for scale in (1, 2):
                path = f"{folder}/titlebutton-{action}{suffix}{'@2' if scale == 2 else ''}.svg"
                assert path in files
                files[path] = icon(action, state, dark, scale)
    for action in PATHS:
        key = {"minimize": "hide", "restore": "maximize-toggled"}.get(action, action)
        for state in STATES.values():
            files[f"xfwm4/{key}-{state}.png"] = subprocess.check_output(
                ["rsvg-convert"], input=icon(action, state, dark, frame=True))
    with tarfile.open(ROOT / f"{name}.tar.xz", "w:xz") as archive:
        for path, data in sorted(files.items()):
            entry = tarfile.TarInfo(f"{name}/{path}")
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))
    package = ROOT / f"{name}.tar.xz"
    return f"{sha256(package.read_bytes()).hexdigest()}  {package.name}\n"


if __name__ == "__main__":
    (ROOT / "SHA256SUMS").write_text("".join(build(mode) for mode in BASE))
