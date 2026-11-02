"""Contact sheets for reference screenshots: 4 images per sheet, same height, IMGnn label.

Usage: python -I image_sheets.py <image folder> <out folder>
Image id = last two characters of the file name before the extension.
"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1], os.path.join(sys.argv[2], "imgsheets")
os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", 34)
H = 1300
fs = sorted(glob.glob(os.path.join(SRC, "*.jpg")) + glob.glob(os.path.join(SRC, "*.png")))
for s in range(0, len(fs), 4):
    ims = []
    for f in fs[s:s + 4]:
        im = Image.open(f).convert("RGB")
        ims.append((os.path.splitext(os.path.basename(f))[0][-2:], im.resize((round(im.width * H / im.height), H))))
    sheet = Image.new("RGB", (sum(i.width for _, i in ims) + 20 * len(ims), H + 50), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    x = 0
    for n, im in ims:
        sheet.paste(im, (x, 50))
        d.text((x + 6, 4), f"IMG{n}", fill=(255, 230, 60), font=F)
        x += im.width + 20
    sheet.save(os.path.join(OUT, f"I{s // 4 + 1:02d}.jpg"), quality=85)
    print(s // 4 + 1, sheet.size)
