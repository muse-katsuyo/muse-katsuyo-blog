#!/usr/bin/env python3
"""Per-article OGP images (1200x630), PIL-drawn in the site palette.
Same motifs as ogp-draft/make_ogp.py (paper gradient, hairline frame,
mono label, 7-dot week motif, amber seal). Output: static/ogp-<slug>.png
"""
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
S = 2
W, H = 1200 * S, 630 * S
PAPER_TOP = (250, 246, 236)
PAPER_BOT = (242, 234, 216)
INK = (34, 34, 34)
MUTED = (102, 102, 102)
AMBER = (180, 83, 9)

FONTS = "/home/hatch/workspace/custom-skills/canvas-design/canvas-fonts"
NOTO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
NOTO_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

def noto(size, bold=False):
    return ImageFont.truetype(NOTO_B if bold else NOTO, size * S, index=0)

def mono(size, bold=False):
    name = "IBMPlexMono-Bold.ttf" if bold else "IBMPlexMono-Regular.ttf"
    return ImageFont.truetype(f"{FONTS}/{name}", size * S)

def parse_front(text):
    meta = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
    return meta

def wrap(text, font, max_w, draw):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=font) <= max_w:
            cur += ch
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines

def make(meta):
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / H
        r = int(PAPER_TOP[0] + (PAPER_BOT[0] - PAPER_TOP[0]) * t)
        g = int(PAPER_TOP[1] + (PAPER_BOT[1] - PAPER_TOP[1]) * t)
        b = int(PAPER_TOP[2] + (PAPER_BOT[2] - PAPER_TOP[2]) * t)
        for x in range(0, W, 8):
            for dx in range(8):
                px[x + dx, y] = (r, g, b)
    d = ImageDraw.Draw(img, "RGBA")
    m = 36 * S
    d.rectangle([m, m, W - m, H - m], outline=INK + (70,), width=2 * S)
    d.text((72 * S, 62 * S), "MUSE  KATSUYO  LOG", font=mono(26, bold=True), fill=AMBER)
    d.text((72 * S, 106 * S), meta.get("category_label", ""), font=noto(30, bold=True), fill=AMBER)

    title = meta.get("title", "")
    max_w = (1200 - 144) * S
    size, lines = 68, []
    for size in (68, 60, 54):
        font = noto(size, bold=True)
        lines = wrap(title, font, max_w, d)
        if len(lines) <= 3:
            break
    font = noto(size, bold=True)
    y = 168 * S
    for line in lines[:3]:
        d.text((72 * S, y), line, font=font, fill=INK)
        y += int(size * 1.32) * S

    # 7-dot week motif + site name, bottom left
    y = 486 * S
    x0 = 72 * S
    step = 56 * S
    for i in range(7):
        cx = x0 + i * step
        if i == 2:
            d.ellipse([cx - 13 * S, y - 13 * S, cx + 13 * S, y + 13 * S], fill=AMBER)
        else:
            d.ellipse([cx - 11 * S, y - 11 * S, cx + 11 * S, y + 11 * S],
                      outline=MUTED + (180,), width=2 * S)
    d.text((x0 + 7 * step + 16 * S, y - 16 * S), "Muse活用ログ", font=noto(26), fill=MUTED)

    # amber seal, bottom right
    sx, sy, ss = 1052 * S, 452 * S, 92 * S
    d.rectangle([sx, sy, sx + ss, sy + ss], fill=AMBER)
    seal = noto(56, bold=True)
    ch = "活"
    tw = d.textlength(ch, font=seal)
    d.text((sx + (ss - tw) / 2, sy + 10 * S), ch, font=seal, fill=(250, 246, 236))

    img = img.resize((1200, 630), Image.LANCZOS)
    out = ROOT / "static" / f"ogp-{meta['slug']}.png"
    img.save(out)
    print("saved", out.name, f"({len(lines)} lines, size {size})")

def main():
    for src in sorted((ROOT / "content" / "articles").glob("*.md")):
        meta = parse_front(src.read_text(encoding="utf-8"))
        if meta.get("draft") == "true":
            continue
        make(meta)

if __name__ == "__main__":
    main()
