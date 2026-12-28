#!/usr/bin/env python3
"""Baixa as fotos dos produtos (URLs do Facebook Marketplace) e
converte para WebP em public/fotos/<id>.webp (qualidade 80).

A foto 1 é a de sempre (/fotos/<id>.webp). As demais fotos de cada
anúncio (fetch-listing-photos.py -> catalog/listing-photos.json)
viram /fotos/<id>-2.webp, /fotos/<id>-3.webp... — o site mostra todas
na galeria da foto ampliada.
"""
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
photos = {}
photos_file = os.path.join(CATALOG, "listing-photos.json")
if os.path.exists(photos_file):
    photos = json.load(open(photos_file))
os.makedirs(RAW, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

# 1) baixa em paralelo com curl (8 de cada vez): foto 1 de cada produto
# + fotos 2..N (só quando o mapa de fotos existe para o anúncio).
lst = os.path.join(RAW, "urls.txt")
with open(lst, "w") as fh:
    for p in prods:
        fh.write(f"{imgs[p['id']]}\t{RAW}/{p['id']}\n")
        for n in range(2, len(photos.get(p["id"], [])) + 1):
            fh.write(f"{photos[p['id']][n - 1]}\t{RAW}/{p['id']}-{n}\n")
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
    else:
        try:
            im = Image.open(src)
            im.convert("RGB").save(dst, "WEBP", quality=80)
            ok += 1
            total_bytes += os.path.getsize(dst)
        except Exception as e:
            fail.append((p["id"], str(e)[:100]))
    # fotos 2..N do mesmo produto
    for n in range(2, len(photos.get(p["id"], [])) + 1):
        src_n = os.path.join(RAW, f"{p['id']}-{n}")
        dst_n = os.path.join(OUT, f"{p['id']}-{n}.webp")
        if os.path.exists(dst_n) and os.path.getsize(dst_n) > 0:
            ok += 1
            total_bytes += os.path.getsize(dst_n)
            continue
        try:
            im = Image.open(src_n)
            im.convert("RGB").save(dst_n, "WEBP", quality=80)
            ok += 1
            total_bytes += os.path.getsize(dst_n)
        except Exception as e:
            fail.append((f"{p['id']}-{n}", str(e)[:100]))
expected = sum(max(1, len(photos.get(p["id"], []))) for p in prods)
print(f"fotos prontas: {ok}/{expected}, total {total_bytes/1024/1024:.2f} MB")
print("falhas:", fail)
sys.exit(0 if ok == expected else 1)
