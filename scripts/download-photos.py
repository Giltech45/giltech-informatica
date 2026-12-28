#!/usr/bin/env python3
"""Baixa as fotos dos produtos (URLs do Facebook Marketplace) e
converte para WebP em public/fotos/<id>.webp (qualidade 80)."""
import json, glob, os, subprocess, sys
from PIL import Image

BASE = os.path.expanduser("~/workspace/giltech/site-astro")
CATALOG = os.path.expanduser("~/workspace/giltech/catalog")
RAW = "/tmp/giltech-raw"
OUT = os.path.join(BASE, "public", "fotos")

prods = json.load(open(os.path.join(BASE, "src", "data", "products.json")))
imgs = {}
for f in glob.glob(os.path.join(CATALOG, "pages", "page-*.json")):
    d = json.load(open(f))
    for it in d.get("data", []):
        imgs[it["listing_id"]] = it.get("image_url")
os.makedirs(RAW, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

# 1) baixa em paralelo com curl (8 de cada vez)
lst = os.path.join(RAW, "urls.txt")
with open(lst, "w") as fh:
    for p in prods:
        fh.write(f"{imgs[p['id']]}\t{RAW}/{p['id']}\n")
dl = subprocess.run(
    ["xargs", "-a", lst, "-d", "\n", "-P", "8", "-I", "{}",
     "sh", "-c", 'u="${1%%\t*}"; f="${1##*\t}"; [ -s "$f" ] || curl -s -L --max-time 40 -o "$f" "$u"', "_", "{}"],
    capture_output=True, text=True)
print("download rc:", dl.returncode, dl.stderr[:300])

# 2) converte para WebP
ok, fail, total_bytes = 0, [], 0
for p in prods:
    src = os.path.join(RAW, p["id"])
    dst = os.path.join(OUT, p["id"] + ".webp")
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        ok += 1
        total_bytes += os.path.getsize(dst)
        continue
    try:
        im = Image.open(src)
        im.convert("RGB").save(dst, "WEBP", quality=80)
        ok += 1
        total_bytes += os.path.getsize(dst)
    except Exception as e:
        fail.append((p["id"], str(e)[:100]))
print(f"fotos prontas: {ok}/{len(prods)}, total {total_bytes/1024/1024:.2f} MB")
print("falhas:", fail)
sys.exit(0 if ok == len(prods) else 1)
