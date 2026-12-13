from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

root = Path("assets/interiors")
out = root / "web"
out.mkdir(exist_ok=True)
photos = sorted(
    (
        p
        for p in root.iterdir()
        if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
    ),
    key=lambda p: (len(p.stem), p.stem),
)
sheet = (
    Image.new("RGB", (960, ((len(photos) + 3) // 4) * 190), "#f5f3ed")
    if photos
    else None
)
for i, path in enumerate(photos):
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
        for size, suffix, quality in [(640, "-thumb", 78), (1600, "", 83)]:
            copy = image.copy()
            copy.thumbnail((size, size), Image.Resampling.LANCZOS)
            copy.save(
                out / (path.stem + suffix + ".webp"), "WEBP", quality=quality, method=6
            )
        if sheet:
            tile = image.copy()
            tile.thumbnail((224, 158), Image.Resampling.LANCZOS)
            x, y = (i % 4) * 240, (i // 4) * 190
            sheet.paste(
                tile, (x + (240 - tile.width) // 2, y + (158 - tile.height) // 2)
            )
            ImageDraw.Draw(sheet).text((x + 8, y + 164), path.name, fill="#19241c")
if sheet:
    sheet.save(out / "contact-sheet.jpg", quality=75, optimize=True)
