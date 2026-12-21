"""Generate optional local Papirus overlays for GTK menu actions."""
import argparse
import configparser
from pathlib import Path
import re
import subprocess
import tempfile

ICONS = {
    "actions": ("edit-copy", "edit-cut", "edit-paste", "edit-delete",
                "tap-create", "document-properties"),
    "places": ("user-trash",),
}


def render(source, output, scale):
    # A symbolic PNG uses the alpha mask of black pixels for the foreground.
    svg = source.read_text()
    if 'class="ColorScheme-Text"' not in svg:
        raise ValueError(f"Expected a monochrome Papirus action: {source}")
    svg, count = re.subn(r"\.ColorScheme-Text\s*\{[^}]+\}",
                         ".ColorScheme-Text { color:#000000; }", svg)
    if not count:
        raise ValueError(f"Missing Papirus foreground: {source}")
    subprocess.run(["rsvg-convert", "-z", str(scale), "-o", str(output)],
                   input=svg.encode(), check=True)


def build(parent, destination):
    parent = parent.absolute()
    source = configparser.ConfigParser(interpolation=None)
    source.optionxform = str
    source.read(parent / "index.theme")
    result = configparser.ConfigParser(interpolation=None)
    result.optionxform = str
    result["Icon Theme"] = {"Name": destination.name, "Inherits": parent.name}
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        root = Path(tmp) / destination.name
        for key in ("Directories", "ScaledDirectories"):
            included = []
            for folder in source["Icon Theme"].get(key, "").split(","):
                if not re.fullmatch(r"\d+x\d+(?:@2x)?/(actions|places)", folder):
                    continue
                section = source[folder]
                for name in ICONS[Path(folder).name]:
                    icon = parent / folder / (name + ".svg")
                    if not icon.is_file():
                        continue
                    target = root / folder
                    if not target.exists():
                        target.mkdir(parents=True)
                        included.append(folder)
                        result[folder] = dict(section)
                    if section.getint("Size") == 16:
                        render(icon, target / (name + ".symbolic.png"), section.getint("Scale", 1))
                    else:
                        # Missing sizes could otherwise fall back to the small mask.
                        (target / icon.name).symlink_to(icon)
            if included:
                result["Icon Theme"][key] = ",".join(included)
        if not (root / "16x16/actions/edit-copy.symbolic.png").is_file():
            raise ValueError(f"No Papirus menu icons found in {parent}")
        with (root / "index.theme").open("w") as stream:
            result.write(stream, space_around_delimiters=False)
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)
        root.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Local icon theme directory")
    parser.add_argument("--source", type=Path, default=Path("/usr/share/icons"))
    parser.add_argument("--variant", choices=("Light", "Dark"), required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    build(args.source / f"Papirus-{args.variant}", args.output / f"Duna-Papirus-{args.variant}")
