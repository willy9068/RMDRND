"""Pocket Champs-style race course mockup (side view 2.5D blocks) from a Map Tool tile order.

Usage:
  python -I race_course_mockup.py "START RUN_LOOP*3 SWIM_LOOP*4 CLIMB_START CLIMB_LOOP RUN_LOOP*2 GLIDE_LOOP*2 RUN_LOOP FINISH" out.png
  options: --theme orange|cyan|green  --labels  --chips  --plain  --title "..."  --distance 260

Geometry (RMD Map Tool 2m tiles): RUN_LOOP/SWIM_LOOP 2 m forward, START/FINISH 1 m (checker only, no run part in front); CLIMB_START/CLIMB_LOOP a wall 1 m thick, 2 m up
(wall only, no floor in front; one solid front-colour column, CLIMB_START only longer down to the ground, top end in edge colour);
GLIDE_LOOP sqrt(3) m forward, 1 m down, drawn as an empty gap. SWIM_START/SWIM_EXIT are removed (swim = SWIM_LOOP only).
"""
import argparse
import math
import re

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = r"C:\Windows\Fonts\malgunbd.ttf"
PX = 26            # px per metre
THICK = 1.6        # block thickness (m)
COL_W = 0.55       # drawn width of the 1 m climb wall: thin like the Pocket Champs column, not to scale
OUTLINE = 6
INK = (20, 22, 40)
WATER, WAVE = (3, 151, 251), (98, 177, 254)   # default water #0397FB, wave #62B1FE (IMG42)

# Measured on Pocket Champs prep-screen minimaps (orange: IMG02 gadget ascent, cyan: IMG42, green: V52 estimate)
THEMES = {
    "orange": {"body": (254, 154, 45), "panel": (254, 206, 135), "front": (236, 106, 38), "bg": (111, 158, 231), "bar": (74, 100, 149)},
    "cyan": {"body": (206, 252, 254), "panel": (120, 222, 240), "front": (53, 183, 219), "bg": (160, 129, 241), "bar": (82, 12, 173)},
    "green": {"body": (214, 244, 236), "panel": (246, 192, 138), "front": (120, 210, 90), "bg": (160, 129, 241), "bar": (82, 12, 173)},
}
GEO = {"START": (1, 0), "RUN_LOOP": (2, 0), "FINISH": (1, 0), "SWIM_LOOP": (2, 0),
       "CLIMB_START": (0, 2), "CLIMB_LOOP": (0, 2), "GLIDE_LOOP": (math.sqrt(3), -1)}
LENGTH = {"START": 1, "FINISH": 1, "RUN_LOOP": 2, "SWIM_LOOP": 2, "CLIMB_START": 2, "CLIMB_LOOP": 2, "GLIDE_LOOP": 2}   # travel per tile (m)
TERRAIN = {"START": "출발", "FINISH": "도착", "RUN_LOOP": "달리기", "SWIM_LOOP": "수영",
           "CLIMB_START": "등반", "CLIMB_LOOP": "등반", "GLIDE_LOOP": "활공"}
CHIP = {"START": "S", "FINISH": "F", "RUN_LOOP": "R", "SWIM_LOOP": "W",
        "CLIMB_START": "C▶", "CLIMB_LOOP": "C", "GLIDE_LOOP": "G"}


def font(size):
    return ImageFont.truetype(FONT, size)


def parse(spec):
    tiles = []
    for tok in spec.split():
        m = re.fullmatch(r"([A-Z_]+?)(?:_2m)?(?:\*(\d+))?", tok)
        if not m or m.group(1) not in GEO:
            raise SystemExit(f"unknown tile: {tok}")
        tiles += [m.group(1)] * int(m.group(2) or 1)
    return tiles


def layout(tiles):
    """World positions: (tile, x, h, dx, dy) in metres."""
    out, x, h = [], 0.0, 0.0
    for t in tiles:
        dx, dy = GEO[t]
        out.append((t, x, h, dx, dy))
        x, h = x + dx, h + dy
    return out


def render(tiles, theme, margin=50):
    pos = layout(tiles)
    lo = min(min(h, h + dy) for _, _, h, _, dy in pos) - THICK
    hi = max(max(h, h + dy) for _, _, h, _, dy in pos)
    width = round((max(x + dx for _, x, _, dx, _ in pos) + COL_W) * PX) + margin * 2
    height = round((hi - lo) * PX) + margin * 2

    def X(m):
        return margin + round(m * PX)

    def Y(m):
        return margin + round((hi - m) * PX)

    water, wave = theme.get("water", WATER), theme.get("wave", WAVE)
    body = Image.new("L", (width, height), 0)
    bd = ImageDraw.Draw(body)
    floors = []   # (x0, x1, h, kind, tile)
    columns = []  # (x0, top_h, bottom_h)
    for t, x, h, dx, dy in pos:
        if t == "GLIDE_LOOP":
            continue
        if t.startswith("CLIMB"):
            # CLIMB_START is the same solid column as CLIMB_LOOP, only longer: it reaches down through the ground thickness
            bottom = h - THICK if t == "CLIMB_START" else h
            columns.append((x, h + dy, bottom))
            bd.rectangle((X(x), Y(h + dy), X(x + COL_W), Y(bottom)), fill=255)
        else:
            kind = "swim" if t.startswith("SWIM") else "checker" if t in ("START", "FINISH") else "run"
            floors.append((x, x + dx, h, kind, t))
            bd.rectangle((X(x), Y(h), X(x + dx), Y(h - THICK)), fill=255)
    # rounded silhouette: blur + threshold, then outline = dilation ring
    body = body.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 128 else 0)
    ring = body.filter(ImageFilter.MaxFilter(OUTLINE * 2 + 1))

    fill = Image.new("RGBA", (width, height), theme["body"] + (255,))
    d = ImageDraw.Draw(fill)
    front_h = round(THICK * PX * 0.32)
    # columns first in the front colour, only the very top end in the edge colour (Pocket Champs IMG06);
    # floor blocks are drawn afterwards so a block sitting on a column covers it
    stacks = []   # CLIMB_START + CLIMB_LOOP... at the same x form one column, so the edge colour is only at the very top
    for x0, top, bottom in columns:
        if stacks and abs(stacks[-1][0] - x0) < 1e-6 and abs(stacks[-1][1] - bottom) < 1e-6:
            stacks[-1][1] = top
        else:
            stacks.append([x0, top, bottom])
    for x0, top, bottom in stacks:
        d.rectangle((X(x0), Y(top), X(x0 + COL_W), Y(bottom)), fill=theme["front"])
        cap = max(8, round(COL_W * PX * 0.9))   # top face about as tall as the column is wide, so it reads as 2.5D
        d.rectangle((X(x0), Y(top), X(x0 + COL_W), Y(top) + cap), fill=theme["body"])
    for x0, x1, h, kind, t in floors:   # floor body, then the darker front part at its bottom
        d.rectangle((X(x0), Y(h), X(x1), Y(h - THICK)), fill=theme["body"])
        d.rectangle((X(x0), Y(h - THICK) - front_h, X(x1), Y(h - THICK)), fill=theme["front"])
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    img.paste(Image.new("RGBA", (width, height), INK + (255,)), (0, 0), ring)   # outline once, around the merged shape
    img.paste(fill, (0, 0), body)                                                # colours cut to the rounded body
    d = ImageDraw.Draw(img)
    pad, panel_h = 6, round(THICK * PX * 0.5)
    runs = []   # inner top panels, merged per run of same height and kind
    for x0, x1, h, kind, t in floors:
        if kind == "checker":
            continue
        if runs and runs[-1][3] == kind and runs[-1][2] == h and abs(runs[-1][1] - x0) < 1e-6:
            runs[-1][1] = x1
        else:
            runs.append([x0, x1, h, kind])
    for x0, x1, h, kind in runs:
        box = (X(x0) + pad, Y(h) + pad, X(x1) - pad, Y(h) + pad + panel_h)
        if kind == "swim":
            d.rounded_rectangle(box, radius=4, fill=water)
            for row in (box[1] + panel_h * 0.35, box[1] + panel_h * 0.7):
                for wx in range(box[0] + 2, box[2] - 10, 12):
                    d.arc((wx, row - 4, wx + 12, row + 4), 200, 340, fill=wave, width=2)
        else:
            d.rounded_rectangle(box, radius=4, fill=theme["panel"])
    # START / FINISH (1 m) are only the checker (shared image in the real tool; drawn here only for the mockup), no colour change
    for x0, x1, h, kind, t in floors:
        if kind == "checker":   # light top panel with a tall 2-column checker filling its height
            d.rounded_rectangle((X(x0) + pad, Y(h) + pad, X(x1) - pad, Y(h) + pad + panel_h), radius=4, fill=theme["panel"])
            s = 5
            cx = (X(x0) + X(x1)) // 2 - s
            for i in range(2):
                for j in range(panel_h // s):
                    c = (25, 25, 25) if (i + j) % 2 == 0 else (255, 255, 255)
                    d.rectangle((cx + i * s, Y(h) + pad + j * s, cx + i * s + s - 1, Y(h) + pad + j * s + s - 1), fill=c)
    return img, pos, X, Y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tiles")
    ap.add_argument("out")
    ap.add_argument("--theme", default="orange", choices=THEMES)
    ap.add_argument("--labels", action="store_true", help="terrain labels above each section")
    ap.add_argument("--chips", action="store_true", help="Map Tool tile order chips below")
    ap.add_argument("--plain", action="store_true", help="transparent background, no card")
    ap.add_argument("--title", default="")
    ap.add_argument("--distance", type=int, help="value for the ↔ label (default: sum of tile travel lengths, glide included)")
    ap.add_argument("--palette", help="custom colours 'edge,top,front[,water]' as hex, e.g. A3BC5A,E8D0A8,8A8A90")
    ap.add_argument("--glide-note", action="store_true", help='"활공 N칸 = 빈칸" above each glide gap')
    a = ap.parse_args()
    theme = dict(THEMES[a.theme])
    if a.palette:   # edge = block rim (body), top = inner panel, front = bottom part and columns
        cols = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in a.palette.replace("#", "").split(",")]
        theme.update(body=cols[0], panel=cols[1], front=cols[2])
        if len(cols) > 3:
            theme["water"] = cols[3]
    tiles = parse(a.tiles)
    course, pos, X, Y = render(tiles, theme)
    dist = a.distance if a.distance is not None else sum(LENGTH[t] for t in tiles)

    top = 30 + (50 if a.title else 0) + (60 if a.labels else 0)
    bottom = 70 + (90 if a.chips else 0)
    title_w = round(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(a.title, font=font(26))) + 60 if a.title else 0
    W, H = max(course.width + 60, 640, title_w), course.height + top + bottom
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0) if a.plain else theme["bg"] + (255,))
    d = ImageDraw.Draw(canvas)
    if not a.plain:
        d.rectangle((0, top + course.height - 40, W, top + course.height + 50), fill=theme["bar"])
    ox = (W - course.width) // 2
    canvas.alpha_composite(course, (ox, top))
    txt = (255, 255, 255) if not a.plain else INK
    d.text((W // 2, top + course.height + 25), f"↔ {dist}M", fill=(220, 228, 245) if not a.plain else INK, font=font(22), anchor="mm")
    if a.title:
        d.text((W // 2, 30), a.title, fill=txt, font=font(26), anchor="mm", stroke_width=0 if a.plain else 3, stroke_fill=INK)
    if a.glide_note:   # one note per run of glide tiles, centred over the gap
        gaps = []
        for t, x, h, dx, dy in pos:
            if t == "GLIDE_LOOP":
                if gaps and abs(gaps[-1][1] - x) < 1e-6:
                    gaps[-1][1], gaps[-1][2] = x + dx, gaps[-1][2] + 1
                else:
                    gaps.append([x, x + dx, 1, h])
        for x0, x1, n, h in gaps:
            d.text((ox + (X(x0) + X(x1)) // 2, top + Y(h) - 30), f"활공 {n}칸 = 빈칸", fill=(255, 235, 120) if not a.plain else (200, 40, 40),
                   font=font(16), anchor="mm", stroke_width=0 if a.plain else 3, stroke_fill=INK)
    if a.labels:   # one label per terrain section, above the course
        sections = []
        for t, x, h, dx, dy in pos:
            name = "달리기" if t in ("START", "FINISH") else TERRAIN[t]
            if sections and sections[-1][0] == name:
                sections[-1][2] = x + max(dx, COL_W)
            else:
                sections.append([name, x, x + max(dx, COL_W)])
        right = [-1e9, -1e9]   # last label right edge per row; narrow sections drop to the second row
        for name, x0, x1 in sections:
            cx = ox + (X(x0) + X(x1)) // 2
            w = d.textlength(name, font=font(16))
            row = 0 if cx - w / 2 > right[0] + 6 else 1
            right[row] = cx + w / 2
            d.text((cx, top - 14 - row * 22), name, fill=(255, 235, 120) if not a.plain else (200, 40, 40), font=font(16),
                   anchor="mm", stroke_width=0 if a.plain else 3, stroke_fill=INK)
        d.text((W - 16, top - 62), "진행 방향: 출발 → 도착", fill=txt, font=font(14), anchor="ra",
               stroke_width=0 if a.plain else 2, stroke_fill=INK)
    if a.chips:
        cy, cx = H - 80, 20
        for t in tiles:
            if cx > W - 60:
                break
            d.rounded_rectangle((cx, cy, cx + 40, cy + 30), radius=6, fill=(60, 60, 80))
            d.text((cx + 20, cy + 15), CHIP[t], fill=(255, 255, 255), font=font(13), anchor="mm")
            cx += 44
        d.text((20, cy + 40), "Map Tool 타일 순서  S=START  R=RUN_LOOP  W=SWIM_LOOP  C▶/C=CLIMB_START/LOOP  G=GLIDE_LOOP(빈칸)  F=FINISH",
               fill=txt, font=font(12))
    d.text((W - 12, H - 12), "목업(이해용)", fill=(235, 240, 255) if not a.plain else (120, 120, 120), font=font(13), anchor="rd")
    canvas.save(a.out)
    print(a.out, canvas.size)


if __name__ == "__main__":
    main()
