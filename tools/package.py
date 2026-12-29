"""Build deterministic, standalone XFCE archives from Duna Teal sources."""
import hashlib
import io
import re
from pathlib import Path
import tarfile

import build
from hybrid import apply_controls
from dark_frame import tile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
BASE = "Duna-Teal"
VARIANTS = ("Light", "Dark", "Hybrid-Light", "Hybrid-Dark")


def files_for(variant):
    if variant not in VARIANTS:
        raise ValueError(f"Unknown theme: {variant}")
    palette = variant.removeprefix("Hybrid-")
    dark = palette == "Dark"
    name = f"{BASE}-{variant}"
    mode = palette.lower()
    sources = {"COPYING": "COPYING", "xfce-notify-4.0/gtk.css": "xfce-notify-4.0/gtk.css"}
    sources["gtk-2.0/gtkrc"] = "gtk-2.0/gtkrc-dark" if dark else "gtk-2.0/gtkrc"
    for rc in ["main.rc", "apps.rc", "hacks.rc"] + (["hacks-dark.rc"] if dark else []):
        sources["gtk-2.0/" + rc] = "gtk-2.0/" + rc
    assets = "assets-dark" if dark else "assets"
    for src in (ROOT / "gtk-2.0" / assets).glob("*.png"):
        sources["gtk-2.0/assets/" + src.name] = src
    for gtk in ("gtk-3.0", "gtk-4.0"):
        entry = gtk + ("/gtk-dark.css" if dark else "/gtk.css")
        sources[gtk + "/gtk.css"] = entry
        sources[gtk + "/gtk-dark.css"] = entry
    for css in ("controls.css", "actions.css", "indicators.css", "xfce.css",
                "scrollbars.css", "checks.css", "whisker.css", f"main-{mode}.css",
                f"theme-colors/colors-{mode}.css"):
        sources["gtk-3.0/" + css] = "gtk-3.0/" + css
    buttons = "title-buttons-dark" if dark else "title-buttons"
    for folder in ("global-graphics", "theme-graphics/" + buttons):
        for src in (ROOT / "gtk-3.0" / folder).glob("*.svg"):
            sources[str(src.relative_to(ROOT))] = src
    files = {dest: (ROOT / src).read_bytes() for dest, src in sources.items()}
    for path, data in files.items():
        if path.endswith(".svg"):
            files[path] = re.sub(rb' inkscape:export-filename="[^"]*"', b'', data)
    files["index.theme"] = (ROOT / "index.theme").read_text().replace("duna-teal-xfce", name).encode()
    files["README.md"] = (ROOT / "docs/install.md").read_text().replace("THEME_NAME", name).encode()
    frame = (ROOT / "xfwm4/themerc").read_text()
    if dark:
        frame = frame.replace("#193b43", "#b7d9df").replace("#433f39", "#cdc6ba")
    files["xfwm4/themerc"] = frame.encode()
    for src in (ROOT / "xfwm4").glob("*.png"):
        files["xfwm4/" + src.name] = tile(src.stem) if dark else src.read_bytes()
    if variant.startswith("Hybrid-"):
        apply_controls(files, "gtk-3.0/theme-graphics/" + buttons, dark)
    return name, files


def pack(variant):
    name, files = files_for(variant)
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w:xz", format=tarfile.USTAR_FORMAT) as tar:
        for path, content in sorted(files.items()):
            info = tarfile.TarInfo(f"{name}/{path}")
            info.size = len(content)
            info.mtime = 0
            info.mode = 0o644
            tar.addfile(info, io.BytesIO(content))
    return name + ".tar.xz", data.getvalue()


if __name__ == "__main__":
    build.main()
    DIST.mkdir(exist_ok=True)
    archives = dict(pack(v) for v in VARIANTS)
    sums = []
    for filename, content in archives.items():
        (DIST / filename).write_bytes(content)
        sums.append(f"{hashlib.sha256(content).hexdigest()}  {filename}\n")
        print(filename, len(content), "bytes")
    (DIST / "SHA256SUMS").write_text("".join(sums))
