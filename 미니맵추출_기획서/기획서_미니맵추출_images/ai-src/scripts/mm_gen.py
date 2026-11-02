"""Minimap mockup request: material strips for tile blocks (FLUX schnell). Prompts from the doc section 4, recoloured to the
user's 3 reference screenshots (near-black outline, tan-orange body, lime-green trim, blue water with white wavy lines).
FLUX has no negative prompt: 'no text / no watermark / no perspective' dropped from the style block, doc negatives rephrased positively."""
import sys, json, time, urllib.request, urllib.parse
from pathlib import Path
sys.path.insert(0, r"D:\Image Create\tools\session_scripts")
import ink_gen as G

OUT = Path(r"D:\Image Create\minimap_mockup"); CAND = OUT / "candidates"; LOG = OUT / "generation_log.json"
STYLE = ("STYLE: 2D casual mobile game UI asset, flat cartoon style, clean saturated flat colors with very soft cel shading, "
         "thick uniform near-black outlines, rounded corners, simple bold chunky shapes readable at very small size, orthographic flat side view.")
STRIP = (1536, 384)
SEED = 9100
TAN, BROWN, LIME, BLUE = "warm tan orange", "darker orange-brown", "bright lime green", "bright saturated blue"
ITEMS = {
 "tex_run_top": (STRIP, SEED, f"a long horizontal strip of flat cartoon ground surface seen from slightly above, smooth {TAN} dirt path filling the whole strip, "
                 f"a thin {LIME} grass border along the top edge only, a thick near-black outline along the top edge, very simple, almost flat color with subtle soft shading, "
                 "seamless horizontally tileable texture, fills the entire image edge to edge"),
 "tex_front": (STRIP, SEED, f"a long horizontal strip of the front side of a flat cartoon earth block, solid {BROWN} clay color filling the whole strip, "
               f"a thin {LIME} band along the bottom edge, a thick near-black outline along the bottom edge, no texture details, very simple flat color, "
               "seamless horizontally tileable texture, fills the entire image edge to edge"),
 "tex_swim_top": (STRIP, SEED, f"a long horizontal strip of flat cartoon water surface seen from slightly above, {BLUE} water filling the whole strip, "
                  "evenly spaced simple light blue wavy lines running horizontally in two or three rows, a thick near-black outline along the top edge, very simple, "
                  "seamless horizontally tileable texture, fills the entire image edge to edge"),
 "tex_column": ((384, 1536), SEED, f"a tall vertical strip of the front side of a flat cartoon earth pillar, solid {BROWN} clay color filling the whole strip, "
                "a slightly lighter vertical highlight band on the left, thick near-black outlines on the left and right edges, no texture details, very simple flat color, "
                "seamless vertically tileable texture, fills the entire image edge to edge"),
 "cap": ((1024, 1024), SEED, f"a single short flat cartoon block cap piece, the top surface of a pillar seen from slightly above, {TAN} top with a thin {LIME} rim, "
         "thick near-black outline, rounded corners, small and simple, on a plain white background, isolated, centered"),
 "tex_pool_edge": ((1024, 1024), SEED, f"a single vertical edge piece of a flat cartoon pool, where {TAN} ground meets {BLUE} water, a short {TAN} rim on the left and water on the right, "
                   "thick near-black outline, simple and flat, on a plain white background, isolated, centered"),
 "checker": ((1024, 1024), SEED, "a narrow vertical racing finish line strip, black and white checkered pattern in two columns and six rows, thick near-black outline, rounded corners, flat, "
             "on a plain white background, isolated, centered"),
}


def gen(name, tag="c", batch=4, seed=None, extra="", body=None):
    (w, h), s, b = ITEMS[name]
    seed = s if seed is None else seed
    text = STYLE + " " + (body or b) + extra
    wf = {"3": {"class_type": "KSampler", "inputs": {"cfg": G.CFG, "denoise": 1, "latent_image": ["5", 0], "model": ["4", 0], "negative": ["10", 0], "positive": ["6", 0],
                  "sampler_name": G.SAMPLER, "scheduler": G.SCHED, "seed": seed, "steps": G.STEPS}},
          "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": G.CKPT}},
          "5": {"class_type": "EmptySD3LatentImage", "inputs": {"batch_size": batch, "height": h, "width": w}},
          "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["4", 1], "text": text}},
          "7": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["4", 1], "text": ""}},
          "10": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["7", 0]}},
          "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["4", 2]}},
          "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": "mm_" + name, "images": ["8", 0]}}}
    pid = G.post("/prompt", {"prompt": wf})["prompt_id"]
    for _ in range(900):
        hist = json.load(urllib.request.urlopen(f"{G.SERVER}/history/{pid}", timeout=60))
        if pid in hist and hist[pid]["status"].get("completed"):
            break
        time.sleep(2)
    if hist[pid]["status"].get("status_str") != "success":
        raise SystemExit("failed " + name)
    for n, img in enumerate([i for o in hist[pid]["outputs"].values() for i in o.get("images", [])], 1):
        q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img["subfolder"], "type": img["type"]})
        (CAND / f"{name}_{tag}{n}.png").write_bytes(urllib.request.urlopen(f"{G.SERVER}/view?{q}", timeout=60).read())
    log = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {}
    log.setdefault(name, dict(attempts=[]))["attempts"].append(dict(checkpoint=G.CKPT, seed=seed, steps=G.STEPS, cfg=G.CFG, sampler=G.SAMPLER, scheduler=G.SCHED,
                                                                    size=f"{w}x{h}", count=batch, tag=tag, prompt=text))
    LOG.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    print("done", name, tag, flush=True)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        n, _, t = a.partition(":")
        gen(n, t or "a")
