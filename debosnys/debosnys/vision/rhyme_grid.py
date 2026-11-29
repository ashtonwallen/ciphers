from pathlib import Path

from PIL import Image, ImageDraw

BASE = Path(__file__).parent
PAGE_A, PAGE_B = [Image.open(BASE / f"c4{side}.png").convert("RGB") for side in "ab"]
COORDINATES = (
    (685, 396), (682, 479), (705, 548), (702, 624), (778, 702),
    (800, 779), (722, 854), (733, 935), (789, 1006), (786, 1087),
    (854, 1156), (884, 1232), (921, 1297), (914, 1377), (794, 1448),
    (800, 46), (884, 122), (821, 195), (818, 279), (849, 354),
)
grid = Image.new("RGB", (1100, 290), "white")
drawer = ImageDraw.Draw(grid)
for index, (x, y) in enumerate(COORDINATES):
    source = PAGE_A if index < 15 else PAGE_B
    crop = source.crop((x - 35, y - 26, x + 19, y + 24))
    crop = crop.resize((108, 100), Image.Resampling.BICUBIC)
    column = index // 2
    row = index % 2
    grid.paste(crop, (110 * column + 1, 140 * row + 22))
    drawer.text((110 * column + 5, 140 * row + 4), f"Line {index + 1}", fill="black")
grid.save(BASE / "rhyme_grid.png")
