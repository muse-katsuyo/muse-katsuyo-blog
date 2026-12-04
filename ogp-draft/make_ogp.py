#!/usr/bin/env python3
"""Draft OGP image (1200x630) for Muse活用ログ — code-drawn, no image gen.
Palette from affiliate-blog/static/style.css: ink #222, accent amber #b45309,
paper off-white. Motif: counted marks, echoing the canvas-design trial poster.
DRAFT ONLY — saved under ogp-draft/, not static/, so no build picks it up.
"""
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 1200 * S, 630 * S
PAPER_TOP = (250, 246, 236)
PAPER_BOT = (242, 234, 216)
INK = (34, 34, 34)
MUTED = (102, 102, 102)
AMBER = (180, 83, 9)
LINE = (200, 190, 170)

FONTS = "/home/hatch/workspace/custom-skills/canvas-design/canvas-fonts"
NOTO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
NOTO_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

def noto(size, bold=False):
    return ImageFont.truetype(NOTO_B if bold else NOTO, size * S, index=0)

def mono(size, bold=False):
    name = "IBMPlexMono-Bold.ttf" if bold else "IBMPlexMono-Regular.ttf"
    return ImageFont.truetype(f"{FONTS}/{name}", size * S)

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

# hairline frame
m = 36 * S
d.rectangle([m, m, W - m, H - m], outline=INK + (70,), width=2 * S)

# top mono label
d.text((72 * S, 66 * S), "MUSE  KATSUYO  LOG", font=mono(26, bold=True), fill=AMBER)
d.text((72 * S, 104 * S), "BEGINNER-FRIENDLY  NOTES  ON  USING  MUSE", font=mono(20), fill=MUTED)

# site name, large
d.text((70 * S, 168 * S), "Muse活用ログ", font=noto(118, bold=True), fill=INK)

# tagline
d.text((72 * S, 330 * S), "Museの活用を、初心者向けに解説する個人ブログ", font=noto(34), fill=INK)
d.text((72 * S, 384 * S), "Xアカウント @muse_katsuyo の記事版", font=noto(34), fill=MUTED)

# counted marks: 7 dots, one amber (the week motif, echoing the poster's lattice)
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
d.text((x0 + 7 * step + 16 * S, y - 16 * S), "数えた日を、ひとつずつ。", font=noto(26), fill=MUTED)

# amber seal, bottom right
sx, sy, ss = 1052 * S, 452 * S, 92 * S
d.rectangle([sx, sy, sx + ss, sy + ss], fill=AMBER)
seal = noto(56, bold=True)
ch = "活"
tw = d.textlength(ch, font=seal)
d.text((sx + (ss - tw) / 2, sy + 10 * S), ch, font=seal, fill=(250, 246, 236))

img = img.resize((1200, 630), Image.LANCZOS)
img.save("/home/hatch/workspace/affiliate-blog/ogp-draft/ogp.png")
print("saved ogp-draft/ogp.png")
