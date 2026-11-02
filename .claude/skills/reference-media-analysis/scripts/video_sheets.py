"""Keyframe contact sheets for reference videos.

Usage: python -I video_sheets.py <video folder> <out folder> [two-digit ids ...]
- Samples every 0.5 s; keeps a frame on scene change (mean absdiff > 28, >= 1.5 s apart) or every 5 s.
- Writes sheets/V<id>_<n>.jpg (8 columns x 3 rows, time label on each cell) and frames/<id>/<sec>.jpg (1 per second, 540 wide) for zooming.
- Video id = last two characters of the file name before .mp4.
"""
import glob
import os
import sys
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
IDS = sys.argv[3:]
SHEETS = os.path.join(OUT, "sheets")
FRAMES = os.path.join(OUT, "frames")
FONT = r"C:\Windows\Fonts\malgunbd.ttf"
TW, TH = 270, 585  # portrait 1080x2340 at 1/4


def work(f):
    vid = os.path.basename(f)[-6:-4]
    font = ImageFont.truetype(FONT, 30)
    c = cv2.VideoCapture(f)
    fps = c.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, round(fps / 2))
    vd = os.path.join(FRAMES, vid)
    os.makedirs(vd, exist_ok=True)
    samples, i = [], 0
    while c.grab():
        if i % step == 0:
            ok, fr = c.retrieve()
            if ok:
                t = i / fps
                samples.append((t, cv2.resize(fr, (TW, TH), interpolation=cv2.INTER_AREA)))
                if round(t * 2) % 2 == 0:
                    cv2.imwrite(os.path.join(vd, f"{int(round(t)):03d}.jpg"),
                                cv2.resize(fr, (540, round(540 * fr.shape[0] / fr.shape[1])), interpolation=cv2.INTER_AREA),
                                [cv2.IMWRITE_JPEG_QUALITY, 85])
        i += 1
    keys, last = [0], 0
    for k in range(1, len(samples)):
        d = np.mean(cv2.absdiff(samples[k][1], samples[k - 1][1]))
        gap = samples[k][0] - samples[last][0]
        if (d > 28 and gap >= 1.5) or gap >= 5:
            keys.append(k)
            last = k
    if keys[-1] != len(samples) - 1:
        keys.append(len(samples) - 1)
    per, cols = 24, 8
    for s in range(0, len(keys), per):
        chunk = keys[s:s + per]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * TW, rows * (TH + 40)), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for j, k in enumerate(chunk):
            t, im = samples[k]
            x, y = (j % cols) * TW, (j // cols) * (TH + 40)
            sheet.paste(Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)), (x, y + 40))
            d.text((x + 6, y + 2), f"V{vid} {t:.1f}s", fill=(255, 230, 60), font=font)
        sheet.save(os.path.join(SHEETS, f"V{vid}_{s // per + 1}.jpg"), quality=82)
    return vid, round(len(samples) / 2, 1), len(keys)


if __name__ == "__main__":
    os.makedirs(SHEETS, exist_ok=True)
    files = sorted(f for f in glob.glob(os.path.join(SRC, "*.mp4")) if not IDS or f[-6:-4] in IDS)
    with Pool(6) as p:
        for r in p.imap_unordered(work, files):
            print(r, flush=True)
