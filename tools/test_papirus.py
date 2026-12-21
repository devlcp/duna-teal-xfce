"""Check local icon overlays without changing desktop preferences."""
from pathlib import Path
import shutil
import tempfile
import unittest

import papirus


@unittest.skipUnless(shutil.which("rsvg-convert"), "Requires rsvg-convert")
class Papirus(unittest.TestCase):
    def test_overlay(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp) / "Papirus-Light"
            output = Path(tmp) / "Duna-Papirus-Light"
            sections = []
            for size, scale in ((16, 1), (16, 2), (24, 1)):
                folder = f"{size}x{size}" + ("@2x" if scale == 2 else "") + "/actions"
                directory = parent / folder
                directory.mkdir(parents=True)
                sections.append(f"[{folder}]\nSize={size}\nScale={scale}\n")
                (directory / "edit-copy.svg").write_text(
                    '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16">'
                    '<style>.ColorScheme-Text { color:#444444; }</style>'
                    '<path class="ColorScheme-Text" fill="currentColor" d="M2 2h8v8H2Z"/></svg>')
                (directory / "app.svg").touch()
            (parent / "index.theme").write_text(
                "[Icon Theme]\nDirectories=16x16/actions,24x24/actions\n"
                "ScaledDirectories=16x16@2x/actions\n" + "".join(sections))
            papirus.build(parent, output)
            self.assertIn("Inherits=Papirus-Light", (output / "index.theme").read_text())
            for folder, size in (("16x16", 16), ("16x16@2x", 32)):
                data = (output / folder / "actions/edit-copy.symbolic.png").read_bytes()
                self.assertEqual(int.from_bytes(data[16:20], "big"), size)
                self.assertEqual(int.from_bytes(data[20:24], "big"), size)
            large = Path("24x24/actions/edit-copy.svg")
            self.assertTrue((output / large).samefile(parent / large))
            self.assertFalse(list(output.rglob("app*")))
            with self.assertRaises(FileExistsError):
                papirus.build(parent, output)
