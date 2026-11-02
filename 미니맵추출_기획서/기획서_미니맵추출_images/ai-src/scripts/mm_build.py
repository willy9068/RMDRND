"""Minimap mockup: material strips (AI flat colour fields, graded + made seamless) -> code-drawn tiles A1-A8 and mockups B1/B2.
Run with the ComfyUI venv python. Geometry follows the doc: 2 m = 128 px, block 80 px tall = top face 48 + front 32 (6:4), outline 5 px."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path(r"D:\Image Create\minimap_mockup"); C = OUT / "candidates"; SRC = OUT / "ai_src"; SRC.mkdir(exist_ok=True)
INK = (30, 34, 64)            # doc palette outline #1E2240
S = 4                         # supersample
TW, BH, TOP, FR, OL = 128, 80, 48, 32, 5
PICK = dict(tan=("tex_run_top_b1", (0, 152, 1536, 384), (222, 164, 98)),
            lime=("tex_front_b1", (0, 288, 1536, 384), (143, 212, 46)),
            brown=("tex_front_b3", (0, 0, 1536, 384), (192, 118, 58)),
            water=("tex_swim_top_b2", (0, 168, 1536, 320), (46, 134, 232)))


def grade(a, target):
    m = a.reshape(-1, 3).mean(0)
    return np.clip(a * (np.array(target) / m), 0, 255)


def seamless(a):
    w = a.shape[1]; r = np.roll(a, w // 2, axis=1)
    wt = (np.sin(np.pi * np.arange(w) / w) ** 2)[None, :, None]
    return a * wt + r * (1 - wt)


def mat(k, size):
    name, box, target = PICK[k]
    im = Image.open(C / f"{name}.png".replace("_b1.png", "_b1.png"))
    return im


def load(k, w, h):
    name, box, target = PICK[k]
    im = Image.open(C / (name + "1.png" if name.endswith("_b") else name + ".png")) if False else None
    return None


def material(k):
    name, box, target = PICK[k]
    n = name[:-1] + name[-1]            # e.g. tex_run_top_b1 -> file tex_run_top_b1.png
    im = Image.open(C / f"{name}.png").convert("RGB").crop(box)
    a = np.asarray(im).astype(float)
    a = grade(a, target)
    if k == "water":                    # waves: crop the stretch whose two ends match best, so it repeats without ghosting
        best = (1e18, 0, 1536)
        for L in range(1000, 1537, 4):
            for x0 in range(0, 1536 - L + 1, 8):
                dif = np.abs(a[:, x0 + L - 4:x0 + L].mean(1) - a[:, x0:x0 + 4].mean(1)).sum() + np.abs(a[:, x0 + L - 1] - a[:, x0 + 4]).sum() * 0
                if dif < best[0]: best = (dif, x0, L)
        _, x0, L = best
        return Image.fromarray(np.clip(a[:, x0:x0 + L], 0, 255).astype(np.uint8)).resize((1536, a.shape[0]), Image.LANCZOS)
    # flat fields: only the average colour of the AI field is used (its grain/blotches did not read as flat cartoon colour)
    return Image.fromarray(np.tile(a.reshape(-1, 3).mean(0), (a.shape[0], a.shape[1], 1)).astype(np.uint8))


def ink_rows(im, top=0, bottom=0):
    d = ImageDraw.Draw(im)
    if top: d.rectangle([0, 0, im.width, top - 1], fill=INK)
    if bottom: d.rectangle([0, im.height - bottom, im.width, im.height], fill=INK)
    return im


def make_strips():
    W, H = 1536, 384
    tan, lime, brown, water = (material(k) for k in ("tan", "lime", "brown", "water"))
    run = tan.resize((W, H), Image.LANCZOS)
    run.paste(lime.resize((W, 80)), (0, 40)); ink_rows(run, top=40)
    front = brown.resize((W, H), Image.LANCZOS)
    sh = np.asarray(front).astype(float) * 0.82
    f = np.asarray(front).copy(); f[270:344] = sh[270:344].astype(np.uint8); front = Image.fromarray(f)
    ink_rows(front, bottom=40)
    swim = water.resize((W, H), Image.LANCZOS); ink_rows(swim, top=40)
    # pillar: same body colour as the front strip, flat (a rotated/stretched AI field showed a seam when tiled vertically)
    c = np.tile(np.asarray(brown).reshape(-1, 3).mean(0), (1536, 384, 1)); c[:, 40:140] = np.clip(c[:, 40:140] * 1.12 + 6, 0, 255)
    col = Image.fromarray(c.astype(np.uint8)); d = ImageDraw.Draw(col)
    d.rectangle([0, 0, 39, 1535], fill=INK); d.rectangle([344, 0, 383, 1535], fill=INK)
    return dict(tex_run_top=run, tex_front=front, tex_swim_top=swim, tex_column=col)


STRIPS = None


def window(strip, k, w_px, h_px, axis=0):
    """k-th consecutive window of the (wrap-around) strip, resized to the given pixel size."""
    if axis == 0:
        a = np.tile(np.asarray(strip), (1, 2, 1)); x0 = (k * 1024) % 1536
        return Image.fromarray(a[:, x0:x0 + 1024]).resize((w_px, h_px), Image.LANCZOS)
    a = np.tile(np.asarray(strip), (2, 1, 1)); y0 = (k * 1024) % 1536
    return Image.fromarray(a[y0:y0 + 1024]).resize((w_px, h_px), Image.LANCZOS)


def rr_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255); return m


def outline(img, r, width=OL * S):
    ImageDraw.Draw(img).rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=r, outline=INK, width=width)


def run_block(w=TW, k=0):
    im = Image.new("RGBA", (w * S, BH * S), (0, 0, 0, 0))
    tex = Image.new("RGB", im.size)
    tex.paste(window(STRIPS["tex_run_top"], k, w * S, TOP * S), (0, 0))
    tex.paste(window(STRIPS["tex_front"], k, w * S, FR * S), (0, TOP * S))
    im.paste(tex, (0, 0), rr_mask(*im.size, 9 * S)); outline(im, 9 * S)
    return im


def swim_block(w=TW, k=0, left_rim=False, right_rim=False):
    im = Image.new("RGBA", (w * S, BH * S), (0, 0, 0, 0))
    tex = Image.new("RGB", im.size)
    tex.paste(window(STRIPS["tex_swim_top"], k, w * S, TOP * S), (0, 0))
    tex.paste(window(STRIPS["tex_front"], k, w * S, FR * S), (0, TOP * S))
    rim = 18 * S; sand = window(STRIPS["tex_run_top"], k, w * S, TOP * S)
    d = ImageDraw.Draw(tex)
    if left_rim:
        tex.paste(sand.crop((0, 0, rim, TOP * S)), (0, 0)); d.rectangle([rim - 2 * S, 0, rim + 2 * S - 1, TOP * S - 1], fill=INK)
    if right_rim:
        tex.paste(sand.crop((w * S - rim, 0, w * S, TOP * S)), (w * S - rim, 0)); d.rectangle([w * S - rim - 2 * S, 0, w * S - rim + 2 * S - 1, TOP * S - 1], fill=INK)
    im.paste(tex, (0, 0), rr_mask(*im.size, 9 * S)); outline(im, 9 * S)
    return im


def pillar(h, cap, w=64, k=0):
    ch = h + (24 if cap else 0)
    im = Image.new("RGBA", (w * S, ch * S), (0, 0, 0, 0))
    tex = Image.new("RGB", im.size)
    tex.paste(window(STRIPS["tex_column"], k, w * S, h * S, axis=1), (0, (ch - h) * S))
    if cap:
        tex.paste(window(STRIPS["tex_run_top"], k, w * S, 24 * S), (0, 0))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=7 * S, fill=255)
    im.paste(tex, (0, 0), m)
    d = ImageDraw.Draw(im)
    if cap:
        d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=7 * S, outline=INK, width=OL * S)
        d.rectangle([0, 24 * S - 2 * S, im.width, 24 * S + S], fill=INK)  # cap / pillar separation
    else:
        d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=7 * S, outline=INK, width=OL * S)
    return im


def down(im):
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


def paste_at(canvas, tile, x, y):
    canvas.alpha_composite(tile, (x, y))


def checker_img(w=12, h=BH, cols=2, rows=6, scale=S):
    im = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=3 * scale, fill=(255, 255, 255, 255))
    cw, ch = im.width / cols, im.height / rows
    for r in range(rows):
        for c in range(cols):
            if (r + c) % 2 == 0:
                d.rectangle([c * cw, r * ch, (c + 1) * cw, (r + 1) * ch], fill=(24, 24, 24, 255))
    m = rr_mask(*im.size, 3 * scale); im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", im.size, 0), m))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=3 * scale, outline=INK, width=max(2, int(1.5 * scale)))
    return im


def tiles():
    t = {}
    t["START"] = down(run_block(k=0)); t["RUN_LOOP"] = down(run_block(k=1))
    t["SWIM_START"] = down(swim_block(k=0, left_rim=True)); t["SWIM_LOOP"] = down(swim_block(k=1)); t["SWIM_EXIT"] = down(swim_block(k=2, right_rim=True))
    cs = Image.new("RGBA", (TW * S, 128 * S), (0, 0, 0, 0))
    cs.alpha_composite(run_block(w=64, k=0), (0, (128 - BH) * S)); cs.alpha_composite(pillar(128, False, k=0), (64 * S, 0))
    t["CLIMB_START"] = down(cs); t["CLIMB_LOOP"] = down(pillar(128, True, k=1)); t["FINISH"] = down(run_block(k=3))
    return t


def font(sz, bold=True):
    return ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf", sz)


def purple(w, h):
    a = np.zeros((h, w, 3)); top, bot = np.array([150, 110, 235]), np.array([110, 70, 205])
    for y in range(h): a[y] = top + (bot - top) * y / h
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


def label(d, xy, text, sz=15, fill=(255, 255, 255, 255), anchor="mm"):
    d.text(xy, text, font=font(sz), fill=fill, anchor=anchor, stroke_width=2, stroke_fill=(40, 20, 90, 255))


def mockup_course(path):
    Wc, Hc = 1340, 580; im = purple(Wc, Hc); d = ImageDraw.Draw(im)
    label(d, (Wc // 2, 30), "추출 결과 목업 (이해용) — 타일 순서 → 블록 배치", 24)
    base = 470; x0 = 50
    seq = [("START", 0), ("RUN_LOOP", 0), ("SWIM_START", 0), ("SWIM_LOOP", 0), ("SWIM_EXIT", 0)]
    T = TILES; x = x0; names = []
    # ground blocks
    runk = 0
    for nm in ["START", "RUN_LOOP", "SWIM_START", "SWIM_LOOP", "SWIM_EXIT"]:
        k = {"START": 0, "RUN_LOOP": 1, "SWIM_START": 0, "SWIM_LOOP": 1, "SWIM_EXIT": 2}[nm]
        tile = down(run_block(k=k)) if nm in ("START", "RUN_LOOP") else None
        if nm == "SWIM_START": tile = down(swim_block(k=0, left_rim=True))
        if nm == "SWIM_LOOP": tile = down(swim_block(k=1))
        if nm == "SWIM_EXIT": tile = down(swim_block(k=2, right_rim=True))
        paste_at(im, tile, x, base - BH); names.append((nm, x, 128)); x += 128
    # climb: START (floor + pillar), LOOP stacked on the pillar
    cs = T["CLIMB_START"]; paste_at(im, cs, x, base - 128); names.append(("CLIMB_START", x, 128))
    cl = T["CLIMB_LOOP"]; paste_at(im, cl, x + 64, base - 128 - cl.height); names.append(("CLIMB_LOOP", x + 64, 64))
    cap_top = base - 128 - cl.height
    x += 128
    names.append(("GLIDE_LOOP (빈칸)", x, 128)); d.rounded_rectangle([x + 6, cap_top, x + 122, cap_top + BH], radius=10, outline=(255, 255, 255, 120), width=2); x += 128
    paste_at(im, down(run_block(k=1)), x, cap_top); names.append(("RUN_LOOP", x, 128)); x += 128
    paste_at(im, T["FINISH"], x, cap_top); names.append(("FINISH", x, 128)); xend = x + 128
    # checker lines: START left end, FINISH right end
    ck = down(checker_img()); paste_at(im, ck, x0 + 4, base - BH); paste_at(im, ck, xend - 16, cap_top)
    d = ImageDraw.Draw(im)
    for nm, nx, nw in names:
        if nm == "CLIMB_LOOP": label(d, (nx - 8, cap_top + 100), nm, 13, anchor="rm")
        elif nx > 800: label(d, (nx + nw // 2, cap_top + BH + 18), nm, 13)
        else: label(d, (nx + nw // 2, 515), nm, 13)
    label(d, (Wc // 2, 555), "AI는 재질만, 모양·길이·배치는 코드 / 2m = 128px / 활공 구간은 이미지 없음", 13, (235, 225, 255, 255))
    im.convert("RGB").save(path, quality=93)


def mockup_set(path):
    Wc, Hc = 940, 545; im = purple(Wc, Hc); d = ImageDraw.Draw(im)
    label(d, (Wc // 2, 30), "테마 블록 세트 — Common (목업, 이해용)", 24)
    order = ["START", "RUN_LOOP", "SWIM_START", "SWIM_LOOP", "SWIM_EXIT", "CLIMB_START", "CLIMB_LOOP", "FINISH"]
    cw, ch = 220, 218
    for i, nm in enumerate(order):
        r, c = divmod(i, 4); cx, cy = 20 + c * (cw + 10), 62 + r * (ch + 10)
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=14, fill=(255, 255, 255, 38))
        tile = TILES[nm]; s = min(1.45, (cw - 30) / tile.width, (ch - 60) / tile.height)
        t2 = tile.resize((round(tile.width * s), round(tile.height * s)), Image.LANCZOS)
        im.alpha_composite(t2, (cx + (cw - t2.width) // 2, cy + 12 + (ch - 60 - t2.height) // 2))
        label(d, (cx + cw // 2, cy + ch - 20), nm, 15)
    label(d, (Wc // 2, Hc - 14), "GLIDE_LOOP 는 이미지 없음(빈칸)", 13, (235, 225, 255, 255))
    im.convert("RGB").save(path, quality=93)


def finals():
    for k, v in STRIPS.items():
        v.save(OUT / f"{k}_Common.png")
    # cap / pool edge / checker (code-drawn: AI gave perspective boxes and blobs)
    W = 1024
    cap = Image.new("RGBA", (W * 2, W * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(cap)
    top = window(STRIPS["tex_run_top"], 0, 1800, 700)
    cap.paste(top, (124, 700), rr_mask(1800, 700, 120)); ImageDraw.Draw(cap).rounded_rectangle([124, 700, 1923, 1399], radius=120, outline=INK, width=36)
    cap.resize((W, W), Image.LANCZOS).save(OUT / "cap_Common.png")
    pe = Image.new("RGBA", (W * 2, W * 2), (0, 0, 0, 0))
    sw = window(STRIPS["tex_swim_top"], 0, 1000, 1400); sd = window(STRIPS["tex_run_top"], 0, 1000, 1400)
    body = Image.new("RGB", (1500, 1400)); body.paste(sd.crop((0, 0, 500, 1400)), (0, 0)); body.paste(sw.crop((0, 0, 1000, 1400)), (500, 0))
    pe.paste(body, (274, 324), rr_mask(1500, 1400, 100)); dd = ImageDraw.Draw(pe)
    dd.rectangle([754, 324, 790, 1723], fill=INK); dd.rounded_rectangle([274, 324, 1773, 1723], radius=100, outline=INK, width=36)
    pe.resize((W, W), Image.LANCZOS).save(OUT / "tex_pool_edge_Common.png")
    ck = checker_img(w=340, h=1000, scale=2); cv = Image.new("RGBA", (W * 2, W * 2), (0, 0, 0, 0)); cv.alpha_composite(ck, ((W * 2 - ck.width) // 2, (W * 2 - ck.height) // 2))
    cv.resize((W, W), Image.LANCZOS).save(OUT / "checker.png")


if __name__ == "__main__":
    STRIPS = make_strips()
    TILES = tiles()
    finals()
    for nm, im in TILES.items():
        im.save(OUT / f"block_{nm}_Common.png")
    # AI source picks (raw crops used) kept for the record
    for k, (name, box, target) in PICK.items():
        Image.open(C / f"{name}.png").save(SRC / f"{name}.png")
    mockup_course(OUT / "07_목업_타일배치_결과.jpg")
    mockup_set(OUT / "08_목업_테마블록세트.jpg")
    print({k: v.size for k, v in TILES.items()})
