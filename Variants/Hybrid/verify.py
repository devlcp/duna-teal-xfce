"""Compare both packages with the base release and validate every button asset."""
from pathlib import Path
import subprocess
import tarfile
import io
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parent


def contents(path, name):
    with tarfile.open(path) as package:
        assert all(m.isfile() and m.name.startswith(name + "/")
                   and ".." not in Path(m.name).parts for m in package)
        return {m.name[len(name)+1:]: package.extractfile(m).read() for m in package}


for mode in ("Light", "Dark"):
    original = "Duna-Teal-" + mode
    name = "Duna-Teal-Hybrid-" + mode
    base = contents(ROOT.parents[1] / "dist" / f"{original}.tar.xz", original)
    files = contents(ROOT / f"{name}.tar.xz", name)
    assert name.encode() in files["index.theme"]
    assert not base.keys() - files.keys()
    changes = {p for p in files if files[p] != base.get(p)}
    buttons = {p for p in changes if p.startswith("xfwm4/") and p.endswith(".png")}
    vectors = {p for p in changes if "/titlebutton-" in p and p.endswith(".svg")}
    assert len(buttons) == 36 and len(vectors) == 32
    assert changes == buttons | vectors | {"index.theme", "README.md"}
    for path in vectors | buttons:
        data = files[path]
        dim = 16
        if path in vectors:
            data = subprocess.check_output(["rsvg-convert"], input=data)
            dim = 28 if "@2" in path else 14
        icon = Image.open(io.BytesIO(data))
        assert icon.size == (dim, dim)
        assert len(icon.getcolors()) > 1
    if "--installed" in sys.argv:
        target = Path.home() / ".themes" / name
        assert all((target / p).read_bytes() == data for p, data in files.items())
    print(name, len(files), "files verified")
