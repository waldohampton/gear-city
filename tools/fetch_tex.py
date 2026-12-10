#!/usr/bin/env python3
"""Fetch CC0 Poly Haven textures, downscale, and emit base64 JSON for a single-file build."""
import base64, io, json, os, urllib.request
import numpy as np
from PIL import Image

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) gearcity/1.0"}
OUT = os.path.join(os.path.dirname(__file__), "..", "tex.json")
CACHE = "/tmp/phcache"
os.makedirs(CACHE, exist_ok=True)

ASSETS = [
    # key, poly haven id, tile metres, metal albedo target (None = leave the scan alone)
    ("steel", "metal_plate_02", 2.0, (0.50, 0.70)),
    ("iron", "rusty_metal_05", 1.25, (0.40, 0.80)),
    ("brick", "brick_wall_09", 2.01, None),
    ("deck", "metal_plate", 0.5, (0.42, 0.80)),
]
MAPS = [("map", "Diffuse", 1024, 82), ("normal", "nor_gl", 1024, 88), ("rough", "Rough", 512, 70)]


def retarget_albedo(im, base, contrast):
    """Metal scans are photographed plates, far too dark to use as a metal base colour.
    Lift them toward a plausible reflectance while keeping the stain contrast."""
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    mean = lin.mean()
    lin = np.clip(base + (lin - mean) * contrast, 0.02, 0.95)
    srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    return Image.fromarray((np.clip(srgb, 0, 1) * 255).astype(np.uint8))


def get(url, path):
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=90) as r, open(path, "wb") as f:
            f.write(r.read())
    return path


def enc(path, px, q, grey=False, retarget=None):
    im = Image.open(path)
    if grey:
        im = im.convert("L")
    else:
        im = im.convert("RGB")
    if max(im.size) > px:
        im = im.resize((px, px), Image.LANCZOS)
    if retarget:
        im = retarget_albedo(im, *retarget)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=q, optimize=True)
    raw = b.getvalue()
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode(), len(raw)


out = {}
total = 0
for key, rid, tile, bright in ASSETS:
    fj = os.path.join(CACHE, rid + ".json")
    get("https://api.polyhaven.com/files/" + rid, fj)
    files = json.load(open(fj))
    entry = {"tile": tile}
    for slot, ph, px, q in MAPS:
        url = files[ph]["1k"]["jpg"]["url"]
        local = os.path.join(CACHE, os.path.basename(url))
        get(url, local)
        data, n = enc(local, px, q, grey=(slot == "rough"), retarget=bright if slot == "map" else None)
        entry[slot] = data
        total += n
        print(f"{key:6s} {slot:7s} {n/1024:7.1f} KB")
    out[key] = entry

json.dump(out, open(OUT, "w"))
print("raw jpg total %.2f MB, json %.2f MB" % (total / 1e6, os.path.getsize(OUT) / 1e6))
