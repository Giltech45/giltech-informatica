#!/usr/bin/env python3
"""Prepara o catálogo do site Astro a partir de ~/workspace/giltech/catalog/.

- Carrega products.json + image_url de pages/page-*.json.
- Consolida pares de duplicatas do mesmo produto.
- Sanitiza títulos (remove 'pronta-entrega' e variações).
- Atribui uma das 8 categorias do site atual.
- Grava src/data/products.json: id, name, price (reais int), category,
  condition, image (/fotos/<id>.webp), featured.
"""
import json, glob, re, os, sys

CATALOG = os.path.expanduser("~/workspace/giltech/catalog")
OUT = os.path.expanduser("~/workspace/giltech/site-astro/src/data/products.json")

TARGETS = {"cpu": 18, "storage": 18, "cooling": 38, "gamer": 28,
           "cables": 29, "power": 24, "tools": 22, "other": 9}

# 13 destaques da loja (por fragmento de título)
FEATURED_FRAGS = [
    "ryzen 7 7800x3d", "ryzen 7 9700x", "ryzen 7 7700",
    "placa mãe am5 a620am-b", "ssd lexar nq100", "ssd patriot burst elite",
    "water cooler kalkan aura lite 360mm",
    "controle dualsense ps5 midnight preto novo e lacrado",
    "controle sony dualsense ps5",
    "kit starlink mini internet via satélite novo e lacrado",
    "mouse gamer sem fio smailwolf m3",
    "notebook samsung", "combo gamer superframe magnus",
]

# observação opcional por produto (fragmento -> texto)
NOTES = {
    "mini extensão reforçada": "Suporta até 10A",
}

# (título a manter, título a descartar, nome consolidado ou None p/ manter o 1º)
# O par do Hayate X2 saiu em 28/12/2026: o X2 ARGB e o X2 preto são
# DUAS versões diferentes do mesmo modelo (o dono vende as duas) — não
# são duplicatas. Antes o merge descartava o preto e renomeava o ARGB
# para "X2" sem o ARGB no título, por isso o site mostrava só um X2.
MERGE_PAIRS = [
    ("Filtro de Linha DPS ICLAMPER Energia 5 Tomadas, 127/220 volts, LCF, 1M, Black, Bivolt",
     "Filtro de Linha DPS ICLAMPER Energia 5 Tomadas, 127/220 volts, LCF, 1M, Transparente, Bivolt",
     "Filtro de Linha DPS ICLAMPER Energia 5 Tomadas, 127/220 volts, LCF, 1M, Bivolt"),
    ("Filtro de Linha DPS ICLAMPER Energia 8 Tomadas, 127/220 volts, LCF, 1,3M, Black, Bivolt",
     "Filtro de Linha DPS ICLAMPER Energia 8 Tomadas, 127/220 volts, LCF, 1,3M, Transparente, Bivolt",
     "Filtro de Linha DPS ICLAMPER Energia 8 Tomadas, 127/220 volts, LCF, 1,3M, Bivolt"),
    ("Protetor CLAMPER Pocket LCF, 3 Pinos, 10 Amperes, Bivolt, Black",
     "Protetor CLAMPER Pocket LCF, 3 Pinos, 10 Amperes, Bivolt, Transparente",
     "Protetor CLAMPER Pocket LCF, 3 Pinos, 10 Amperes, Bivolt"),
    ("Protetor CLAMPER Pocket LCF, 3 Pinos, 20 Amperes, Bivolt, Black",
     "Protetor CLAMPER Pocket LCF, 3 Pinos, 20 Amperes, Bivolt, Transparente",
     "Protetor CLAMPER Pocket LCF, 3 Pinos, 20 Amperes, Bivolt"),
    ("Pilha Alcalina Elgin AA 4 Unidades Alta Durabilidade",
     "Pila Alcalina Elgin AA 4 unidades",
     "Pilha Alcalina Elgin AA 4 Unidades"),
    ("Adaptador Bluetooth 5.0 Novo para Computador",
     "Adaptador Bluetooth 5.3 Novo para Computador",
     "Adaptador Bluetooth Novo para Computador"),
]

FORBIDDEN = re.compile(r"\s*(à|a)?\s*pronta[\s\-]?entrega\s*!*", re.IGNORECASE)

def sanitize(title):
    t = title
    t = FORBIDDEN.sub("", t)
    # limpa sobras: " e" no fim, "!!!" duplicado, espaços duplos
    t = re.sub(r"\s+e\s*$", "", t)
    t = re.sub(r"\s+Produto\s*$", "", t)
    t = re.sub(r"!{2,}", "!", t)
    t = re.sub(r"\s+", " ", t).strip(" ,")
    return t

# ajustes manuais (fragmento minúsculo do título -> categoria) para fechar
# as contagens exatas do site atual: cpu 18, storage 18, cooling 37,
# gamer 28, cables 29, power 24, tools 22, other 9.
OVERRIDES = [
    ("adaptador de memória ram ddr4 notebook", "cables"),
    ("notebook samsung", "gamer"),
    ("kit 3 fans aigo", "cooling"),
    ("controladora gamer para cooler teucer", "gamer"),
    ("controladora gamer para cooler rise mode", "gamer"),
    ("soprador mini turbo jet", "cooling"),
    ("soprador de folhas turbo", "cooling"),
    ("adaptador de tomada", "power"),
    ("cabo de alimentação para fonte", "power"),
    ("carregador veicular", "power"),
    ("chuveiro lorenzetti", "power"),
    ("pilha alcalina de 12v", "power"),
    ("suporte magnético celular", "cables"),
    ("suporte de celular para moto", "cables"),
    ("cabo splitter argb", "cooling"),
    ("soquete e27", "other"),
    ("luz noturna de led", "other"),
]

def categorize(title):
    t = title.lower()
    for frag, cat in OVERRIDES:
        if frag in t:
            return cat
    # ordem importa: refrigeração antes de processadores (coolers contêm
    # "processador intel" no título); gamer antes de cpu (controles e
    # notebook); energia antes de cabos (filtro de linha com "cabo").
    if any(k in t for k in [
        "air cooler", "cooler para processador", "water cooler",
        "fan cooler", "ventoinha", "ventoinhas", "pasta térmica",
        "metal líquido", "suporte de fivela de correção am5",
    ]):
        return "cooling"
    if any(k in t for k in [
        "mouse", "mousepad", "headset", "fone de ouvido",
        "controle", "adaptador 8bitdo", "base de carregamento duplo",
        "combo gamer", "monitor portátil",
    ]):
        return "gamer"
    if any(k in t for k in [
        "processador", "placa mãe", "memória ram ddr",
        "dissipador de memória ram", "base suporte para cooler",
        "suporte traseiro am4", "suporte para placa de vídeo",
        "speaker para placa-mãe", "blister para processador",
    ]):
        return "cpu"
    if any(k in t for k in [
        "ssd ", "ssd nvme", "hd 1tb", "case para disco", "case usb",
        "pendrive", "cartão de memória", "dissipador para ssd",
        "parafuso para ssd", "parafuso para fixação de nvme", "cabo sata",
    ]):
        return "storage"
    if any(k in t for k in [
        "fonte tgt", "filtro de linha", "protetor clamper",
        "plug ", "mini extensão",
        "bateria 3v", "pilha alcalina", "pila alcalina",
    ]):
        return "power"
    if any(k in t for k in [
        "adaptador", "cabo ", "conversor", "hub usb", "hub usb-c",
        "splitter", "conector rj45", "receptor bluetooth áudio",
    ]):
        return "cables"
    if any(k in t for k in [
        "alicate", "broca", "jogo de ponteiro", "jogo ferramentas",
        "maleta com 115", "chave de fenda", "limpa contatos",
        "álcool isopropílico", "óleo desengripante", "super cola",
        "fita dupla face", "abraçadeiras", "suporte universal veicular",
        "espelho 5cm", "rejunte", "reparo de abas", "microscópio",
        "afiador",
    ]):
        return "tools"
    return "other"

def main():
    prods = json.load(open(os.path.join(CATALOG, "products.json")))
    imgs = {}
    for f in glob.glob(os.path.join(CATALOG, "pages", "page-*.json")):
        d = json.load(open(f))
        for it in d.get("data", []):
            imgs[it["listing_id"]] = it.get("image_url")
    # Todas as fotos de cada anúncio (fetch-listing-photos.py):
    # {listing_id: [url, ...]}. A foto 1 é a mesma do image_url acima
    # e vira /fotos/<id>.webp (como antes); as demais viram
    # /fotos/<id>-2.webp, /fotos/<id>-3.webp... Se o mapa não existir
    # (ou o anúncio não estiver nele), o produto fica só com a foto 1.
    photos = {}
    photos_file = os.path.join(CATALOG, "listing-photos.json")
    if os.path.exists(photos_file):
        photos = json.load(open(photos_file))
    by_title = {p["title"]: p for p in prods}
    drop, rename = set(), {}
    for keep_t, drop_t, new_name in MERGE_PAIRS:
        if keep_t not in by_title or drop_t not in by_title:
            print("AVISO: par de merge ignorado (título fora do catálogo):",
                  keep_t, "|", drop_t)
            continue
        assert by_title[keep_t]["price_cents"] == by_title[drop_t]["price_cents"], (keep_t, drop_t)
        drop.add(by_title[drop_t]["id"])
        rename[by_title[keep_t]["id"]] = new_name or keep_t
    kept = [p for p in prods if p["id"] not in drop]
    print("total após merges:", len(kept))
    assert len(kept) > 0, "catálogo vazio após merges"

    out, counts = [], {}
    missing_img = []
    for p in kept:
        name = sanitize(rename.get(p["id"], p["title"]))
        assert "pronta" not in name.lower() and "encomenda" not in name.lower(), name
        cat = categorize(name)
        counts[cat] = counts.get(cat, 0) + 1
        if not imgs.get(p["id"]):
            missing_img.append(p["id"])
        low = name.lower()
        note = next((v for k, v in NOTES.items() if k in low), None)
        item = {
            "id": p["id"],
            "name": name,
            "price": p["price_cents"],
            "category": cat,
            "condition": p["condition"],
            "image": f"/fotos/{p['id']}.webp",
            "images": [f"/fotos/{p['id']}.webp"]
            + [f"/fotos/{p['id']}-{n}.webp"
               for n in range(2, len(photos.get(p["id"], [])) + 1)],
            "featured": any(f in low for f in FEATURED_FRAGS),
        }
        if note:
            item["note"] = note
        out.append(item)
    print("contagens:", counts)
    print("alvos:    ", TARGETS)
    bad = {k: (counts.get(k, 0), v) for k, v in TARGETS.items()
           if counts.get(k, 0) != v}
    if bad:
        # Aviso apenas: as contagens mudam quando produtos entram/saem
        # do Marketplace; não bloqueiam a atualização do site.
        print("DIVERGENTES (só aviso):", bad)
    print("sem imagem:", missing_img)
    print("destaques:", sum(1 for i in out if i["featured"]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("gravado:", OUT)
    return out, counts

if __name__ == "__main__":
    main()
