from pathlib import Path
from PIL import Image

base = Path(__file__).parent
scan_a, scan_b = [Image.open(base / f"c4{side}.png") for side in "ab"]
crop = Image.new("RGB", (495, 300), "white")
for i, (scan, box) in enumerate(((scan_a, (665, 1428, 830, 1478)), (scan_b, (665, 22, 830, 72)))):
    crop.paste(scan.crop(box).resize((495, 150), Image.Resampling.BICUBIC), (0, 150*i))
crop.save(base / "suffix_grid.png")
