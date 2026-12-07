#!/usr/bin/env python3
"""
LinkedIn gönderi görseli üretici (1080x1350, sitedeki infografiklerle aynı dil).

Kullanım:  python3 araclar/gorsel.py spec.yml cikti.png
           python3 araclar/gorsel.py spec.yml cikti.png --en   (spec'te *_en alanları varsa İngilizce)

Spec (YAML) alanları:
  sablon:  baslik | rakamlar | maddeler | alinti
  renk:    vurgu rengi (kategori rengi; ör. Sigorta #3fd0a0, Otomotiv #a99ff0, Tedarik #f5b85c,
           Liderlik #f08aa8, Pazarlama #7cc0f5, Ekonomi #e3dd6a, Teknoloji #62d6e3)
  ust:     küçük üst etiket (ör. "SİGORTA · ARALIK 2026")
  baslik:  ana başlığın beyaz kısmı
  vurgu:   ana başlığın renkli ikinci kısmı (isteğe bağlı)
  alt:     başlık altı kısa açıklama (isteğe bağlı)
  kartlar: (rakamlar) [{etiket, deger, aciklama, ton: vurgu|beyaz|kirmizi}]  2-4 adet
  maddeler:(maddeler) [{baslik, metin}]  3-5 adet
  sonuc:   alttaki çerçeveli tek cümle (isteğe bağlı)
  kaynak:  alt satırdaki kaynak notu (isteğe bağlı)
  imza:    varsayılan "Mesut Hacıfazlıoğlu"
"""
import os, sys
import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1350
M = 72
BG, KART, CIZGI = "#0f1b2e", "#18273f", "#2a3b57"
BEYAZ, SOLUK, KIRMIZI = "#f2f6fb", "#9fb1c9", "#ff8a7a"


def F(ad, s):
    return ImageFont.truetype(os.path.join(ROOT, "araclar", "fonts", f"Inter-{ad}.otf"), s)


def sar(d, metin, f, gen):
    satirlar, s = [], ""
    for k in str(metin).split():
        dene = (s + " " + k).strip()
        if d.textlength(dene, font=f) <= gen or not s:
            s = dene
        else:
            satirlar.append(s); s = k
    if s:
        satirlar.append(s)
    return satirlar


def sigdir(d, metin, ad, buyuk, kucuk, gen, en_cok):
    for b in range(buyuk, kucuk - 1, -2):
        f = F(ad, b)
        s = sar(d, metin, f, gen)
        if len(s) <= en_cok:
            return f, s
    f = F(ad, kucuk)
    return f, sar(d, metin, f, gen)


def yaz(d, x, y, satirlar, f, renk, ara=1.18):
    for s in satirlar:
        d.text((x, y), s, font=f, fill=renk)
        y += int(f.size * ara)
    return y


def kutu(d, xy, dolgu=KART, kenar=None, r=28):
    d.rounded_rectangle(xy, radius=r, fill=dolgu, outline=kenar, width=3 if kenar else 0)


def uret(spec, cikti):
    renk = spec.get("renk", "#3fd0a0")
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    gen = W - 2 * M
    sablon = spec.get("sablon", "baslik")
    y = 92

    if spec.get("ust"):
        f = F("SemiBold", 24)
        x = M
        ust = str(spec["ust"])
        if not spec.get("_en"):
            ust = ust.replace("i", "İ").replace("ı", "I")
        for ch in ust.upper():
            d.text((x, y), ch, font=f, fill=renk)
            x += d.textlength(ch, font=f) + 3.2
        y += 62

    # Başlık
    buyuk = {"baslik": 104, "alinti": 84}.get(sablon, 68)
    satir_sinir = {"baslik": 5, "alinti": 6}.get(sablon, 3)
    bloklar = []
    for parca, rk in ((spec.get("baslik"), BEYAZ), (spec.get("vurgu"), renk)):
        if parca:
            f, s = sigdir(d, parca, "Bold", buyuk, 44, gen, satir_sinir)
            bloklar.append((s, f, rk, 1.12, 0))
    if spec.get("alt"):
        f, s = sigdir(d, spec["alt"], "Regular", 36, 26, gen, 4)
        bloklar.append((s, f, SOLUK, 1.35, 28))
    blok_h = sum(len(s) * int(f.size * a) + b for s, f, _, a, b in bloklar)
    if sablon == "alinti":
        blok_h += 150
    if sablon in ("baslik", "alinti"):
        # başlığı üst etiket ile sonuç kutusu arasında dikeyde ortala
        sonuc_tahmini = 230 if spec.get("sonuc") else 0
        bos = (H - 150 - sonuc_tahmini) - y - blok_h
        y += max(0, int(bos * 0.42))
    if sablon == "alinti":
        d.text((M - 6, y - 30), "“", font=F("Bold", 220), fill=renk)
        y += 150
    for s, f, rk, a, b in bloklar:
        y = yaz(d, M, y + b, s, f, rk, a)
    y += 48

    alt_sinir = H - 150  # imza alanı
    sonuc_h = 0
    if spec.get("sonuc"):
        fs, ss = sigdir(d, spec["sonuc"], "SemiBold", 36, 26, gen - 88, 3)
        sonuc_h = len(ss) * int(fs.size * 1.3) + 80
    icerik_alt = alt_sinir - (sonuc_h + 32 if sonuc_h else 0)

    if sablon == "rakamlar":
        kartlar = spec.get("kartlar", [])
        n = len(kartlar)
        sutun = 2 if n >= 3 else 1
        satir = (n + sutun - 1) // sutun
        bosluk = 26
        kh = min(400, (icerik_alt - y - bosluk * (satir - 1)) // max(satir, 1))
        kw = (gen - bosluk * (sutun - 1)) // sutun
        for i, k in enumerate(kartlar):
            cx = M + (i % sutun) * (kw + bosluk)
            cy = y + (i // sutun) * (kh + bosluk)
            kutu(d, (cx, cy, cx + kw, cy + kh))
            iy = cy + 34
            fe, se = sigdir(d, k.get("etiket", ""), "Regular", 28, 22, kw - 68, 2)
            iy = yaz(d, cx + 34, iy, se, fe, SOLUK, 1.25) + 10
            ton = {"kirmizi": KIRMIZI, "beyaz": BEYAZ}.get(k.get("ton"), renk)
            fd, sd = sigdir(d, k.get("deger", ""), "Bold", 84 if sutun == 2 else 96, 44, kw - 68, 1)
            iy = yaz(d, cx + 34, iy, sd, fd, ton, 1.12) + 6
            if k.get("aciklama"):
                fa, sa = sigdir(d, k["aciklama"], "Regular", 26, 20, kw - 68, 3)
                yaz(d, cx + 34, iy, sa, fa, BEYAZ, 1.3)
        y += satir * kh + (satir - 1) * bosluk + 32

    elif sablon == "maddeler":
        maddeler = spec.get("maddeler", [])
        n = max(len(maddeler), 1)
        bosluk = 20
        mh = min(230, (icerik_alt - y - bosluk * (n - 1)) // n)
        for i, m in enumerate(maddeler):
            cy = y + i * (mh + bosluk)
            kutu(d, (M, cy, W - M, cy + mh), r=24)
            d.rounded_rectangle((M, cy, M + 10, cy + mh), radius=5, fill=renk)
            fb, sb = sigdir(d, m.get("baslik", ""), "Bold", 40, 28, gen - 80, 1)
            ic_h = int(fb.size * 1.18) + 4 + (int(28 * 1.3) * 2 if m.get("metin") else 0)
            iy = yaz(d, M + 44, cy + max(26, (mh - ic_h) // 2), sb, fb, BEYAZ) + 4
            if m.get("metin"):
                bos = cy + mh - 22 - iy
                fm, sm = sigdir(d, m["metin"], "Regular", 28, 20, gen - 80, max(1, bos // 30))
                yaz(d, M + 44, iy, sm, fm, SOLUK, 1.3)
        y += n * mh + (n - 1) * bosluk + 32

    if spec.get("sonuc"):
        sy = icerik_alt + 32 if sablon in ("rakamlar", "maddeler") else max(y, icerik_alt - 20)
        kutu(d, (M, sy, W - M, sy + sonuc_h), dolgu=BG, kenar=CIZGI)
        yaz(d, M + 44, sy + 40, ss, fs, BEYAZ, 1.3)

    # Alt imza
    d.line((M, H - 118, W - M, H - 118), fill=CIZGI, width=2)
    if spec.get("kaynak"):
        fk, sk = sigdir(d, spec["kaynak"], "Regular", 22, 17, gen - 360, 2)
        yaz(d, M, H - 92, sk, fk, "#7f90a8", 1.3)
    fi = F("Bold", 30)
    imza = spec.get("imza", "Mesut Hacıfazlıoğlu")
    d.text((W - M - d.textlength(imza, font=fi), H - 92), imza, font=fi, fill=BEYAZ)
    im.save(cikti, optimize=True)


if __name__ == "__main__":
    spec = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
    if "--en" in sys.argv:
        spec = {k[:-3] if k.endswith("_en") else k: v for k, v in spec.items()
                if k.endswith("_en") or k + "_en" not in spec}
        spec["_en"] = True
    uret(spec, sys.argv[2])
    print(sys.argv[2])
