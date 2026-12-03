import string
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from parse_display import URL, load_grid

COMPARE_SIZE = 32

FULL_BLOCK = "\u2588"  # █ — full height: two 1s on the y axis
UPPER_HALF = "\u2580"  # ▀ — half height: one 1 (top sub-row)
LIGHT_SHADE = "\u2591"  # ░ — half height: one 1 (top sub-row)


def to_binary_grid(grid):
    h = len(grid)
    w = len(grid[0]) if grid else 0
    binary = [[0] * w for _ in range(h * 2)]

    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if not cell.strip():
                continue
            top, bottom = y * 2, y * 2 + 1
            if cell == FULL_BLOCK:
                binary[top][x] = 1
                binary[bottom][x] = 1
            elif cell in (UPPER_HALF, LIGHT_SHADE):
                binary[top][x] = 1
            else:
                binary[top][x] = 1

    return binary


def trim_grid(grid):
    filled = [(x, y) for y, row in enumerate(grid) for x, v in enumerate(row) if v]
    if not filled:
        return grid

    x0, x1 = min(x for x, _ in filled), max(x for x, _ in filled)
    y0, y1 = min(y for _, y in filled), max(y for _, y in filled)
    return [row[x0 : x1 + 1] for row in grid[y0 : y1 + 1]]


def _font(size=48):
    for name in ("DejaVuSansMono-Bold.ttf", "consolab.ttf", "arialbd.ttf"):
        path = Path("C:/Windows/Fonts") / name
        if path.is_file():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def _render_letter(letter, size=64):
    img = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(img)
    font = _font(int(size * 0.75))
    box = draw.textbbox((0, 0), letter, font=font)
    x = (size - (box[2] - box[0])) // 2 - box[0]
    y = (size - (box[3] - box[1])) // 2 - box[1]
    draw.text((x, y), letter, fill=255, font=font)
    return [
        [1 if img.getpixel((x, y)) > 127 else 0 for x in range(size)]
        for y in range(size)
    ]


def fit_grid(grid, target_w, target_h):
    h, w = len(grid), len(grid[0])
    scale = min(target_w / w, target_h / h)
    new_w = max(1, round(w * scale))
    new_h = max(1, round(h * scale))

    scaled = [[0] * new_w for _ in range(new_h)]
    for y in range(new_h):
        sy = min(h - 1, int(y * h / new_h))
        for x in range(new_w):
            sx = min(w - 1, int(x * w / new_w))
            scaled[y][x] = grid[sy][sx]

    out = [[0] * target_w for _ in range(target_h)]
    ox = (target_w - new_w) // 2
    oy = (target_h - new_h) // 2
    for y in range(new_h):
        for x in range(new_w):
            out[y + oy][x + ox] = scaled[y][x]
    return out


def iou(a, b):
    hit = union = 0
    for y in range(len(a)):
        for x in range(len(a[0])):
            fa, fb = bool(a[y][x]), bool(b[y][x])
            if fa and fb:
                hit += 1
            if fa or fb:
                union += 1
    return hit / union if union else 0.0


def recognize_letter(grid):
    unknown = fit_grid(
        trim_grid(to_binary_grid(grid)),
        COMPARE_SIZE,
        COMPARE_SIZE,
    )

    scores = []
    for letter in string.ascii_uppercase:
        template = fit_grid(
            trim_grid(_render_letter(letter)),
            COMPARE_SIZE,
            COMPARE_SIZE,
        )
        scores.append((letter, iou(unknown, template)))

    scores.sort(key=lambda item: item[1], reverse=True)
    best_letter, best_score = scores[0]
    confidence = best_score
    if len(scores) > 1:
        confidence = best_score - scores[1][1] + best_score * 0.5

    return scores[:5], best_letter, min(1.0, confidence)


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else URL
    grid = load_grid(url)
    top5, predicted, confidence = recognize_letter(grid)

    print(f"IoU on a fixed {COMPARE_SIZE}×{COMPARE_SIZE} canvas (unknown scaled once).\n")
    print("Top matches (IoU):")
    for letter, score in top5:
        print(f"  {letter}: {score:.4f}")

    print(f"\nPredicted: {predicted}")
    print(f"Confidence: {confidence:.2%}")


if __name__ == "__main__":
    main()