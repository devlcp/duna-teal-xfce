"""Verify each release from its archive alone, without installing it."""
import hashlib
import os
import subprocess
import tempfile
import re
import tarfile
from pathlib import Path, PurePosixPath
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
EDITIONS = ("Light", "Dark", "Hybrid-Light", "Hybrid-Dark")


class Packages(unittest.TestCase):
    def test_gtk3_resources(self):
        root = ROOT / "gtk-3.0"
        manifest = ET.parse(root / "gtk.gresource.xml")
        files = [node.text for node in manifest.iter("file")]
        self.assertEqual(len(files), len(set(files)))
        for name in files:
            self.assertTrue((root / name).is_file(), name)
        for path in root.rglob("*.css"):
            self.assertIn(path.relative_to(root).as_posix(), files)

    def test_standalone_themes(self):
        for variant in EDITIONS:
            with self.subTest(variant=variant):
                name = f"Duna-Teal-{variant}"
                palette = variant.removeprefix("Hybrid-")
                archive = DIST / f"{name}.tar.xz"
                self.assertTrue(archive.is_file(), archive.name)
                digest = hashlib.sha256(archive.read_bytes()).hexdigest()
                self.assertIn(f"{digest}  {archive.name}", (DIST / "SHA256SUMS").read_text().splitlines())
                files = {}
                with tarfile.open(archive) as tar:
                    for entry in tar:
                        path = PurePosixPath(entry.name)
                        self.assertEqual(path.parts[0], name)
                        self.assertNotIn("..", path.parts)
                        self.assertTrue(entry.isfile())
                        key = str(path.relative_to(name))
                        self.assertNotIn(key, files)
                        files[key] = tar.extractfile(entry).read()
                self.assertEqual({key.split('/')[0] for key in files}, {
                    "README.md", "COPYING", "index.theme", "gtk-2.0", "gtk-3.0",
                    "gtk-4.0", "xfwm4", "xfce-notify-4.0"})
                self.assertIn(f"GtkTheme={name}", files["index.theme"].decode().splitlines())
                self.assertIn(f"main-{palette.lower()}.css", files["gtk-3.0/gtk.css"].decode())
                for gtk in ("gtk-3.0", "gtk-4.0"):
                    self.assertEqual(files[gtk+"/gtk.css"], files[gtk+"/gtk-dark.css"])
                self.assertIn(b"#4e646a" if palette == "Dark" else b"#3a6570",
                              files["gtk-4.0/gtk.css"])
                assets = "assets-dark" if palette == "Dark" else "assets"
                self.assertEqual(files["gtk-2.0/assets/frame.png"],
                                 (ROOT / "gtk-2.0" / assets / "frame.png").read_bytes())
                for key, data in files.items():
                    if key.endswith(".svg"):
                        self.assertNotIn(b"/home/", data, key)
                    if key.endswith(".css"):
                        refs = re.findall(r'url\("([^"]+)"\)', data.decode())
                    elif key.endswith((".rc", "/gtkrc")):
                        refs = re.findall(r'(?:file\s*=|include)\s*"([^"]+)"', data.decode())
                    else:
                        continue
                    for ref in refs:
                        # GTK 4 shares the packaged GTK 3 title button SVGs.
                        target = os.path.normpath(PurePosixPath(key).parent / ref)
                        self.assertIn(target, files, key)
                self.assertIn("xfce-notify-4.0/gtk.css", files)
                self.assertIn("xfwm4/themerc", files)
                for frame in (ROOT / "xfwm4").glob("*.png"):
                    self.assertIn("xfwm4/" + frame.name, files.keys())
                    self.assertNotIn("xfwm4/" + frame.stem + ".xpm", files)

    def test_documented_install_preserves_existing_theme(self):
        with tempfile.TemporaryDirectory() as scratch:
            env = dict(os.environ, HOME=scratch, TMPDIR=scratch)
            for variant in EDITIONS:
                name = f"Duna-Teal-{variant}"
                script = (
                    'mkdir -p "$HOME/.themes"\n'
                    f'test ! -e "$HOME/.themes/{name}" &&\n'
                    f'    tar -xJf {name}.tar.xz -C "$HOME/.themes"'
                )

                def install():
                    return subprocess.run(["sh", "-c", script], cwd=DIST, env=env,
                                          capture_output=True, text=True)

                first = install()
                self.assertEqual(first.returncode, 0, first.stderr)
                theme = Path(scratch) / ".themes" / name
                readme = (theme / "README.md").read_text()
                self.assertIn(script, readme)
                self.assertNotIn("THEME_NAME", readme)
                sentinel = theme / "local-edit"
                sentinel.write_text("preserve")
                self.assertEqual(install().returncode, 1)
                self.assertEqual(sentinel.read_text(), "preserve")

    def test_hybrid_only_changes_window_controls_and_identity(self):
        def read(name):
            with tarfile.open(DIST / f"{name}.tar.xz") as archive:
                return {m.name.removeprefix(name + "/"): archive.extractfile(m).read()
                        for m in archive}

        for mode in ("Light", "Dark"):
            classic = read("Duna-Teal-" + mode)
            hybrid = read("Duna-Teal-Hybrid-" + mode)
            changes = {key for key in classic.keys() | hybrid.keys()
                       if classic.get(key) != hybrid.get(key)}
            vectors = {key for key in classic if "/titlebutton-" in key}
            self.assertEqual(len(vectors), 32)
            frames = {f"xfwm4/{button}-{state}.png"
                      for button in ("menu", "stick", "stick-toggled", "shade", "shade-toggled",
                                     "hide", "maximize", "maximize-toggled", "close")
                      for state in ("active", "inactive", "prelight", "pressed")}
            self.assertEqual(changes, frames | vectors | {"index.theme", "README.md"})
            self.assertTrue(classic.keys() <= hybrid.keys())
            for key in vectors:
                svg = ET.fromstring(hybrid[key])
                size = "28" if "@2" in key else "14"
                self.assertEqual((svg.get("width"), svg.get("height")), (size, size))
                self.assertEqual(svg.get("viewBox"), "0 0 14 14")
            for key in frames:
                png = hybrid[key]
                self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(png[16:24], (16).to_bytes(4, "big") * 2)
