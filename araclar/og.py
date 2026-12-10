#!/usr/bin/env python3
"""
Sitenin paylaşım (Open Graph) görselini üretir: 1200x627 — LinkedIn Öne Çıkanlar,
LinkedIn/WhatsApp/X link önizlemeleri bu görseli kullanır.

Kullanım:  python3 araclar/og.py           -> assets/og.png (TR) ve assets/og-en.png (EN)

Metinler build.py'deki L sözlüğünden (eyebrow, h1, rol) okunur; manşet değişince
bu betiği yeniden çalıştırıp build.py'deki ?v= sürümünü artırmak yeterli.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
FONT = os.path.join(ROOT, "araclar", "fonts")
FOTO = os.path.join(ROOT, "assets", "mesut.jpg")
W, H = 1200, 627
BG = "#06223f"
BEYAZ, SOLUK, MAVI, VURGU = "#f2f6fb", "#a9c3e3", "#7fb2ec", "#3f8ae0"
AD, SITE = "Mesut Hacıfazlıoğlu", "mesuthacifazlioglu.com"


def F(ad, s):
    return ImageFont.truetype(os.path.join(FONT, {
        "imza": "GreatVibes-Regular.ttf", "sans": "Inter-Regular.otf",
        "sans-b": "Inter-Bold.otf", "sans-sb": "Inter-SemiBold.otf"}[ad]), s)


def tr_upper(s, dil):
    return (s.replace("i", "İ").replace("ı", "I") if dil == "tr" else s).upper()


def sar(d, metin, f, gen):
    satirlar, su = [], ""
    for k in metin.split():
        dene = (su + " " + k).strip()
        if d.textlength(dene, font=f) <= gen:
            su = dene
        else:
            satirlar.append(su); su = k
    satirlar.append(su)
    return satirlar


def uret(dil, eyebrow, h1, rol, cikti):
    S = 2  # iki kat çözünürlükte çiz, sonra küçült (keskin kenarlar)
    im = Image.new("RGB", (W * S, H * S), BG)
    d = ImageDraw.Draw(im)
    # arka plan: sağda yumuşak daireler + üst ince şerit
    d.ellipse([760 * S, -260 * S, 1360 * S, 340 * S], fill="#0a3260")
    d.ellipse([880 * S, 400 * S, 1400 * S, 920 * S], fill="#0a3260")
    d.rectangle([0, 0, W * S, 8 * S], fill=VURGU)

    x0, gen = 72 * S, 640 * S
    # eyebrow
    f_ey = F("sans-sb", 19 * S)
    x, y = x0, 92 * S
    for ch in tr_upper(eyebrow, dil):
        d.text((x, y), ch, font=f_ey, fill=MAVI)
        x += d.textlength(ch, font=f_ey) + 1.2 * S
    # isim: sitedeki logo gibi lacivert kart içinde Great Vibes
    f_ad = F("imza", 84 * S)
    bb = d.textbbox((0, 0), AD, font=f_ad)
    kw, kh = bb[2] - bb[0] + 64 * S, 120 * S
    ky = 138 * S
    d.rounded_rectangle([x0, ky, x0 + kw, ky + kh], radius=22 * S, fill="#13305a", outline="#2b4d7c", width=2 * S)
    d.text((x0 + 32 * S - bb[0], ky + (kh - (bb[3] - bb[1])) / 2 - bb[1] + 4 * S), AD, font=f_ad, fill=BEYAZ)
    # manşet (3 satıra sığana kadar küçült)
    for boy in (34, 32, 30, 28, 26):
        f_h = F("sans-b", boy * S)
        hs = sar(d, h1, f_h, gen + 40 * S)
        if len(hs) <= 3:
            break
    y = ky + kh + 38 * S
    for s in hs:
        d.text((x0, y), s, font=f_h, fill=BEYAZ)
        y += int(boy * 1.35) * S
    # rol
    f_r = F("sans", 19 * S)
    y += 14 * S
    for s in sar(d, rol, f_r, gen + 80 * S):
        d.text((x0, y), s, font=f_r, fill=SOLUK)
        y += 28 * S
    # site hapı
    f_s = F("sans-sb", 22 * S)
    sw = d.textlength(SITE, font=f_s)
    py = 520 * S
    d.rounded_rectangle([x0, py, x0 + sw + 44 * S, py + 52 * S], radius=12 * S, fill="#123a6b", outline="#2b5a92", width=2 * S)
    d.text((x0 + 22 * S, py + 12 * S), SITE, font=f_s, fill=BEYAZ)

    # fotoğraf
    R = 250 * S
    cx, cy = 958 * S, 318 * S
    foto = ImageOps.fit(Image.open(FOTO).convert("RGB"), (R, R), Image.LANCZOS, centering=(0.5, 0.4))
    maske = Image.new("L", (R, R), 0)
    ImageDraw.Draw(maske).ellipse([0, 0, R, R], fill=255)
    halka = 10 * S
    d.ellipse([cx - R / 2 - halka, cy - R / 2 - halka, cx + R / 2 + halka, cy + R / 2 + halka], fill=VURGU)
    d.ellipse([cx - R / 2 - 3 * S, cy - R / 2 - 3 * S, cx + R / 2 + 3 * S, cy + R / 2 + 3 * S], fill=BG)
    im.paste(foto, (int(cx - R / 2), int(cy - R / 2)), maske)

    im = im.resize((W, H), Image.LANCZOS)
    im.save(cikti, optimize=True)
    print("yazıldı:", cikti)


if __name__ == "__main__":
    import build
    for dil, ad in (("tr", "og.png"), ("en", "og-en.png")):
        t = build.L[dil]
        uret(dil, t["eyebrow"], t["h1"], t["rol"], os.path.join(ROOT, "assets", ad))
