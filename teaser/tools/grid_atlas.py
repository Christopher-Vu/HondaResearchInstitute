"""Pack the 738 pool drives into 26 x 29 atlases (16:9, so the last stage fills the frame), one per moment, for the grid scene.

Usage: python3 tools/grid_atlas.py <frames dir from Savio> <h1-features.npz> public/grid
Each atlas shows every drive at the same fraction of its run, so the wall of drives moves together.
"""
import json
import os
import random
import sys

import numpy as np
from PIL import Image

frames_dir, features, out = sys.argv[1:4]
COLS, ROWS, TW, TH, GAP, STEPS = 26, 29, 224, 112, 6, 12
BG = (0, 38, 118)

f = np.load(features)
ids, failed = [str(i) for i in f["ids"]], [bool(x) for x in f["failed"]]
order = list(range(len(ids)))
random.Random(4).shuffle(order)
# Open on the blacked-out drive the film follows, among its neighbours in the pool.
first = ids.index("2640632") if "2640632" in ids else order[0]
order.remove(first)
order.insert(5, first)

os.makedirs(out, exist_ok=True)
W, H = COLS * (TW + GAP) - GAP, ROWS * (TH + GAP) - GAP
cache = {i: sorted(os.listdir(f"{frames_dir}/{ids[i]}")) if os.path.isdir(f"{frames_dir}/{ids[i]}") else [] for i in order}
for step in range(STEPS):
    atlas = Image.new("RGB", (W, H), BG)
    for slot, i in enumerate(order):
        files = cache[i]
        if not files:
            continue
        pick = files[round(step * (len(files) - 1) / (STEPS - 1))]
        tile = Image.open(f"{frames_dir}/{ids[i]}/{pick}").resize((TW, TH))
        atlas.paste(tile, ((slot % COLS) * (TW + GAP), (slot // COLS) * (TH + GAP)))
    atlas.save(f"{out}/atlas-{step:02d}.jpg", quality=80)
manifest = {"cols": COLS, "rows": ROWS, "tile": [TW, TH], "gap": GAP, "steps": STEPS, "failed": [failed[i] for i in order]}
json.dump(manifest, open(f"{out}/manifest.json", "w"))
print("drives without frames:", sum(1 for i in order if not cache[i]))
