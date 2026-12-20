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
PAPER, PAPER2, INK, INK2, RULE, SIGNAL = "#F2F3F0", "#E8EAE5", "#12244A", "#4F5B6E", "#CDD2D8", "#F2A541"
AD, SITE = "Mesut Hacıfazlıoğlu", "mesuthacifazlioglu.com"


def F(ad, s):
    return ImageFont.truetype(os.path.join(FONT, {
        "serif": "DMSerifDisplay-Regular.ttf", "sans": "SchibstedGrotesk-400.ttf",
        "sans-m": "SchibstedGrotesk-500.ttf", "sans-sb": "SchibstedGrotesk-600.ttf"}[ad]), s)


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
    """Sitenin yeni görünümü: kâğıt zemin, lacivert DM Serif manşet, ince çizgiler."""
    S = 2
    im = Image.new("RGB", (W * S, H * S), PAPER)
    d = ImageDraw.Draw(im)
    x0, sag = 64 * S, (W - 64) * S

    # üst bar: logo + site adresi, altında ince çizgi (sitenin başlığı gibi)
    d.text((x0, 40 * S), AD, font=F("serif", 34 * S), fill=INK)
    f_u = F("sans-m", 19 * S)
    d.text((sag - d.textlength(SITE, font=f_u), 50 * S), SITE, font=f_u, fill=INK2)
    d.line([x0, 102 * S, sag, 102 * S], fill=RULE, width=2 * S)

    # fotoğraf: sağda, köşeleri hafif yuvarlak dikdörtgen
    FW, FH = 300 * S, 380 * S
    fx, fy = sag - FW, 150 * S
    foto = ImageOps.fit(Image.open(FOTO).convert("RGB"), (FW, FH), Image.LANCZOS, centering=(0.5, 0.35))
    maske = Image.new("L", (FW, FH), 0)
    ImageDraw.Draw(maske).rounded_rectangle([0, 0, FW, FH], radius=18 * S, fill=255)
    d.rounded_rectangle([fx + 12 * S, fy + 12 * S, fx + FW + 12 * S, fy + FH + 12 * S], radius=18 * S, fill=PAPER2)
    im.paste(foto, (fx, fy), maske)

    gen = fx - x0 - 56 * S
    # rol satırı: "Ad. rol" (sitedeki gibi)
    f_rb, f_r = F("sans-sb", 20 * S), F("sans", 20 * S)
    y = 150 * S
    d.text((x0, y), AD + ".", font=f_rb, fill=INK)
    rx = x0 + d.textlength(AD + ". ", font=f_rb)
    rs = sar(d, rol, f_r, gen - (rx - x0))
    d.text((rx, y), rs[0], font=f_r, fill=INK2)
    for s in rs[1:]:
        y += 30 * S; d.text((x0, y), s, font=f_r, fill=INK2)

    # manşet: DM Serif, alana sığana kadar küçült
    alt, ust = 500 * S, y + 50 * S
    for boy in (58, 54, 50, 46, 42, 38):
        f_h = F("serif", boy * S)
        hs = sar(d, h1, f_h, gen)
        ara = int(boy * 1.08) * S
        if ust + len(hs) * ara <= alt:
            break
    y = ust
    for s in hs:
        d.text((x0, y), s, font=f_h, fill=INK)
        y += ara

    # alt: turuncu sinyal çizgisi + konu başlıkları
    d.rectangle([x0, 548 * S, x0 + 56 * S, 553 * S], fill=SIGNAL)
    f_e = F("sans-sb", 16 * S)
    x, y = x0, 568 * S
    for ch in tr_upper(eyebrow, dil):
        d.text((x, y), ch, font=f_e, fill=INK2)
        x += d.textlength(ch, font=f_e) + 1.4 * S

    im = im.resize((W, H), Image.LANCZOS)
    im.save(cikti)
    print("yazıldı:", cikti)


if __name__ == "__main__":
    import build
    for dil, ad in (("tr", "og.png"), ("en", "og-en.png")):
        t = build.L[dil]
        uret(dil, t["eyebrow"], t["h1"], t["rol"], os.path.join(ROOT, "assets", ad))
