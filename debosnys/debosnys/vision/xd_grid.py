from pathlib import Path
from PIL import Image, ImageDraw

base = Path(__file__).parent
source_a, source_b = [Image.open(base / f"c4{side}.png").convert("RGB") for side in "ab"]
data = (
  (2, 548, 477), (3, 453, 550), (3, 476, 550), (3, 705, 548), (4, 453, 628),
  (4, 700, 624), (5, 419, 704), (6, 540, 777), (7, 511, 853), (7, 535, 853),
  (8, 497, 930), (9, 476, 1004), (11, 496, 1157), (11, 619, 1157), (11, 782, 1153),
  (11, 802, 1151), (13, 800, 1302), (14, 750, 1377), (15, 408, 1448), (15, 428, 1448),
  (16, 448, 49), (17, 570, 124), (19, 474, 279), (20, 403, 352), (20, 425, 351),
)
width, height = 96, 114
canvas = Image.new("RGB", (width * 9, height * 3), "white")
draw = ImageDraw.Draw(canvas)
for i, (line, x, y) in enumerate(data):
    left, top = (i % 9) * width, (i // 9) * height
    source = source_a if line <= 15 else source_b
    crop = source.crop((x - 20, y - 34, x + 20, y + 8)).resize((80, 84))
    canvas.paste(crop, (left + 8, top + 22))
    draw.text((left + 9, top + 6), f"L{line} ({x})", fill="black")
canvas.save(base / "xd_grid.png")
