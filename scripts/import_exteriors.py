from pathlib import Path
import json, re, urllib.request
from PIL import Image, ImageOps

root = Path("assets/exteriors")
manifest = json.loads((root / "manifest.json").read_text())
out = root / "web"
out.mkdir(exist_ok=True)
for name in manifest["files"]:
    p = root / name
    if not p.exists():
        req = urllib.request.Request(
            manifest["source"] + name, headers={"User-Agent": "OmniGreenWebsiteBuild"}
        )
        with urllib.request.urlopen(req, timeout=60) as response:
            p.write_bytes(response.read())
    with Image.open(p) as src:
        image = ImageOps.exif_transpose(src).convert("RGB")
        for size, suffix, quality in [(640, "-thumb", 78), (1600, "", 83)]:
            copy = image.copy()
            copy.thumbnail((size, size), Image.Resampling.LANCZOS)
            copy.save(
                out / (p.stem + suffix + ".webp"), "WEBP", quality=quality, method=5
            )
names = set(manifest["files"])
for path in Path("exteriors").rglob("*.html"):
    prefix = "../" * (len(path.parts) - 1)
    s = path.read_text()

    def convert(m):
        attr, name = m.group(1), m.group(2)
        if name not in names:
            return m.group(0)
        suffix = (
            "-thumb"
            if attr == "src" and path.as_posix() == "exteriors/projects/index.html"
            else ""
        )
        return f'{attr}="{prefix}assets/exteriors/web/{Path(name).stem}{suffix}.webp"'

    s2 = re.sub(
        r'(src|href)="(?:https://raw\.githubusercontent\.com/RyanGivans/cew/[^/]+/assets/images/photos/|(?:\.\./)+assets/exteriors/)([^"]+\.jpeg)"',
        convert,
        s,
    )
    if s != s2:
        path.write_text(s2)
