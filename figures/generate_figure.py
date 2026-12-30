"""Generate figures/diagnostic.png (2400 x 1620 at 300 DPI).

Requires Pillow 11.3+ and Arial or DejaVu Sans.
Run from the repository root:
    python3 figures/generate_figure.py
"""
from collections import Counter
import itertools
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
WITNESS_9 = ROOT / "witnesses" / "square9.edges"
OUT_PNG = ROOT / "figures" / "diagnostic.png"


def load_font(size, bold):
    candidates = (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
        if bold
        else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    raise RuntimeError("Install Arial or DejaVu Sans to render diagnostic.png")


def compute_distance_counts(n):
    hist = Counter()
    size = n * n
    for s in range(size):
        sx, sy = divmod(s, n)
        for t in range(s + 1, size):
            tx, ty = divmod(t, n)
            dx = abs(sx - tx)
            dy = abs(sy - ty)
            d = min(dx, n - dx) + min(dy, n - dy)
            hist[d] += 1
    return [hist[i] for i in range(1, n)]


def main():
    img = Image.new("RGB", (2400, 1620), "white")
    draw = ImageDraw.Draw(img)
    ink = "#102740"
    muted = "#42586D"
    teal = "#007B78"

    def label(x, y, text, size=42, color=ink, bold=False, anchor="lm"):
        draw.text((x, y), str(text), font=load_font(size, bold), fill=color, anchor=anchor)

    edges = {
        (u, v): c
        for u, v, c in (map(int, r.split()) for r in WITNESS_9.read_text(encoding="ascii").splitlines())
    }
    h = [edges[tuple(sorted((i * 9, ((i + 1) % 9) * 9)))] for i in range(9)]
    v = [edges[(i * 9, i * 9 + 8)] for i in range(9)]
    counts = compute_distance_counts(9)
    assert len(counts) == 8 and sum(counts) == 3240

    label(120, 105, "Rainbow geodesics on the 9 x 9 torus", 82, ink, True)
    label(120, 207, "81 vertices     /     162 edges     /     Diameter 8     /     8 colors", 48, muted)
    draw.line((120, 286, 2280, 286), fill="#B4C6D3", width=4)

    label(120, 362, "A    Two color choices at each level", 53, ink, True)
    label(120, 439, "Level t = x - y modulo 9.   H increases x by 1.   V decreases y by 1.", 43, muted)

    palette = ["#28547D", "#905328", "#58773B", "#953B68", "#007B78", "#654D8F", "#A83625", "#47505C"]
    route = next(
        p
        for p in itertools.product("HV", repeat=8)
        if p.count("H") == 4 and len({(h if z == "H" else v)[i] for i, z in enumerate(p)}) == 8
    )

    for j, row_name in enumerate(["Level", "H", "V"]):
        label(125, 537 + j * 107, row_name, 44, muted, j > 0)

    for i in range(9):
        x = 415 + 214 * i
        label(x, 537, i, 43, muted, False, "mm")
        for j, word in enumerate([h, v]):
            y = 644 + 107 * j
            if i < 8 and route[i] == "HV"[j]:
                draw.rounded_rectangle((x - 103, y - 52, x + 103, y + 52), 15, fill=ink)
            draw.rounded_rectangle((x - 94, y - 43, x + 94, y + 43), 9, fill=palette[word[i]], outline="white", width=4)
            label(x, y, word[i], 49, "white", True, "mm")

    label(120, 876, "Outlined choices give a shortest path from (0, 0) to (4, 5) using each color once.", 43, muted)
    draw.line((120, 949, 2280, 949), fill="#B4C6D3", width=4)

    label(120, 1024, "B    Verified unordered pairs by distance", 53, ink, True)
    label(2280, 1024, "3,240 of 3,240", 49, teal, True, "rm")

    for i, c in enumerate(counts):
        x = 255 + i * 268
        height = round(270 * c / max(counts))
        draw.rectangle((x - 92, 1432 - height, x + 92, 1432), fill=teal if i != 7 else ink)
        label(x, 1390 - height, f"{c:,}", 43, ink, True, "mm")
        label(x, 1490, i + 1, 44, muted, False, "mm")

    draw.line((120, 1433, 2280, 1433), fill=ink, width=3)
    label(1200, 1565, "Shortest distance in edges", 43, muted, False, "mm")

    img.save(OUT_PNG, dpi=(300, 300), optimize=True)
    print(f"Wrote {OUT_PNG.relative_to(ROOT)} ({OUT_PNG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
