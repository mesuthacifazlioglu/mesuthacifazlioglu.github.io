#!/usr/bin/env python3
"""
LinkedIn gönderi görseli üretici (1080x1350, 4:5). Mesut'un seçtiği stil:
lacivert zemin, DM Serif Display başlık, turuncu vurgu, italik serif alt başlık,
yuvarlak köşeli veri kartları, altta turuncu çerçeveli fotoğraf + el yazısı imza + site adresi.

Kullanım:  python3 araclar/gorsel.py spec.yml cikti.png

Spec (YAML) alanları:
  sablon:   kapak | rakamlar | maddeler | alinti
  ust:      küçük üst etiket (ör. "Sigorta · Veri"); otomatik büyük harfe çevrilir
  baslik:   ana başlık. Turuncu yazılacak kısmı süslü paranteze al: "Sektör 10 ayda {1,22 trilyon TL} prim üretti."
  alt:      italik alt başlık / yorum (isteğe bağlı; satır kırmak için \\n)
  kartlar:  (rakamlar) 2 veya 4 kart: [{etiket, deger, alt, ton: turuncu|beyaz}]  alt: tek satır ya da \\n ile iki satır
  genis:    (rakamlar, isteğe bağlı) tam genişlik karşılaştırma kartı:
            {etiket, alt, once: "373.733", sonra: "506.372"}  veya  {etiket, alt, deger}
  maddeler: (maddeler) 3-5 madde: [{baslik, metin}]
  sonuc:    (rakamlar/maddeler, isteğe bağlı) kartların altındaki italik vurgu cümlesi
  kaynak:   sağ alttaki kaynak notu (isteğe bağlı; satır kırmak için \\n)
Kapak şablonunda altta büyük fotoğraf, diğerlerinde küçük fotoğraf + imza + kaynak bulunur.

SİTE KAPAĞI (Mesut, 11 Aralık 2026): sitede LinkedIn görseli yazının içine konmaz; aynı spec'ten
fotoğrafsız, imzasız, yatay bir kapak üretilir ve yazının ön bilgisine kapak: olarak yazılır.
  python3 araclar/gorsel.py --site spec.yml resimler/<slug>-kapak.jpg
Yalnızca ust, baslik ve alt kullanılır (her şablonun spec'i çalışır). 1600x900; metin, ana sayfadaki
21:9 öne çıkan kartta da kesilmeyecek şekilde dikey ortalanır. İngilizce kapak için spec'e "dil": "en" ekle.
Spec'ler araclar/kapak-spec/<slug>.yml (Türkçe) ve <slug>.en.yml (İngilizce) olarak saklanır.

YENİ SİTE KAPAĞI (21 Aralık 2026): spec'te "gorsel" alanı varsa kapak başlığı tekrar etmez; yazının ana rakamını,
küçük bir grafiği ya da konu çizimini gösterir. Türler ve alanlar araclar/kapak.py içinde. Yeni yazılarda bunu kullan.
"""
import os, re, sys
import yaml
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "araclar", "fonts")
FOTO = os.path.join(ROOT, "assets", "mesut.jpg")
W, H = 1080, 1350
M = 96
BG, KART = "#12244a", "#1b315e"
BEYAZ, SOLUK, TURUNCU, CIZGI = "#f6f8fc", "#b3c3df", "#f2a541", "#2b4373"
AD, SITE = "Mesut Hacıfazlıoğlu", "mesuthacifazlioglu.com"


def F(ad, s):
    dosya = {"serif": "DMSerifDisplay-Regular.ttf", "serif-i": "DMSerifDisplay-Italic.ttf",
             "imza": "GreatVibes-Regular.ttf", "sans": "Inter-Regular.otf",
             "sans-b": "Inter-Bold.otf", "sans-sb": "Inter-SemiBold.otf"}[ad]
    return ImageFont.truetype(os.path.join(FONT, dosya), s)


def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def aralikli(d, xy, metin, f, renk, aralik):
    x, y = xy
    for ch in metin:
        d.text((x, y), ch, font=f, fill=renk)
        x += d.textlength(ch, font=f) + aralik
    return x


def jetonlar(metin):
    """'a {b c} d' -> [('a', False), ('b', True), ('c', True), ('d', False)]"""
    out = []
    for parca in re.split(r"(\{[^}]*\})", str(metin)):
        vurgu = parca.startswith("{")
        for k in parca.strip("{}").split():
            out.append((k, vurgu))
    return out


def zengin_sar(d, metin, f, gen):
    satirlar, s, sw = [], [], 0
    bosluk = d.textlength(" ", font=f)
    for k, v in jetonlar(metin):
        kw = d.textlength(k, font=f)
        if s and sw + bosluk + kw > gen:
            satirlar.append(s); s, sw = [], 0
        if s:
            sw += bosluk
        s.append((k, v)); sw += kw
    if s:
        satirlar.append(s)
    return satirlar


def zengin_yaz(d, x, y, metin, ad, buyuk, kucuk, gen, en_cok, renk=BEYAZ, ara=1.13):
    for b in range(buyuk, kucuk - 1, -2):
        f = F(ad, b)
        sat = zengin_sar(d, metin, f, gen)
        if len(sat) <= en_cok:
            break
    bosluk = d.textlength(" ", font=f)
    for s in sat:
        xx = x
        for k, v in s:
            d.text((xx, y), k, font=f, fill=TURUNCU if v else renk)
            xx += d.textlength(k, font=f) + bosluk
        y += int(f.size * ara)
    return y


def satirlar_yaz(d, x, y, metin, f, renk, gen, ara=1.32):
    for paragraf in str(metin).split("\n"):
        for s in zengin_sar(d, paragraf, f, gen):
            d.text((x, y), " ".join(k for k, _ in s), font=f, fill=renk)
            y += int(f.size * ara)
    return y


def yuvarlak_foto(cap, halka):
    foto = ImageOps.fit(Image.open(FOTO).convert("RGB"), (cap, cap), Image.LANCZOS)
    maske = Image.new("L", (cap * 4, cap * 4), 0)
    ImageDraw.Draw(maske).ellipse((0, 0, cap * 4 - 1, cap * 4 - 1), fill=255)
    maske = maske.resize((cap, cap), Image.LANCZOS)
    dis = cap + 2 * halka
    tuval = Image.new("RGBA", (dis, dis), (0, 0, 0, 0))
    hm = Image.new("L", (dis * 4, dis * 4), 0)
    ImageDraw.Draw(hm).ellipse((0, 0, dis * 4 - 1, dis * 4 - 1), fill=255)
    tuval.paste(Image.new("RGBA", (dis, dis), TURUNCU), (0, 0), hm.resize((dis, dis), Image.LANCZOS))
    tuval.paste(foto, (halka, halka), maske)
    return tuval


def imza(d, x, y, buyuk=False):
    fi = F("imza", 66 if buyuk else 52)
    d.text((x, y), AD, font=fi, fill=BEYAZ)
    aralikli(d, (x + 2, y + (92 if buyuk else 74)), SITE, F("sans-sb", 21 if buyuk else 18), SOLUK, 1.6)


def uret(spec, cikti):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    gen = W - 2 * M
    sablon = spec.get("sablon", "kapak")
    y = 104

    if spec.get("ust"):
        d.line((M, y + 13, M + 56, y + 13), fill=TURUNCU, width=4)
        aralikli(d, (M + 76, y), tr_upper(str(spec["ust"])), F("sans-b", 21), BEYAZ, 3.4)
        y += 76

    if sablon == "kapak":
        y = zengin_yaz(d, M, y, spec.get("baslik", ""), "serif", 118, 70, gen, 4, ara=1.08)
    elif sablon == "alinti":
        d.text((M - 8, y - 30), "“", font=F("serif", 240), fill=TURUNCU)
        y = zengin_yaz(d, M, y + 150, spec.get("baslik", ""), "serif", 96, 60, gen, 6, ara=1.12)
    else:
        y = zengin_yaz(d, M, y, spec.get("baslik", ""), "serif", 84, 56, gen, 3, ara=1.1)

    if spec.get("alt"):
        y += 30
        fa = F("serif-i", 42 if sablon in ("kapak", "alinti") else 36)
        y = satirlar_yaz(d, M, y, spec["alt"], fa, BEYAZ, gen, 1.28)
    y += 56

    if sablon == "rakamlar":
        kartlar = spec.get("kartlar", [])
        bosluk = 26
        kw = (gen - bosluk) // 2
        for sira in range(0, len(kartlar), 2):
            kh = 0
            olcu = []
            for k in kartlar[sira:sira + 2]:
                alt_sat = len(str(k.get("alt", "")).split("\n")) if k.get("alt") else 0
                olcu.append(alt_sat)
            kh = 72 + 124 + max(olcu) * 32 + 26
            for j, k in enumerate(kartlar[sira:sira + 2]):
                cx = M + j * (kw + bosluk)
                d.rounded_rectangle((cx, y, cx + kw, y + kh), radius=26, fill=KART)
                aralikli(d, (cx + 40, y + 40), tr_upper(str(k.get("etiket", ""))), F("sans-b", 19), BEYAZ, 2.2)
                ton = BEYAZ if k.get("ton") == "beyaz" else TURUNCU
                deger = str(k.get("deger", ""))
                for b in range(96, 50, -4):
                    fd = F("serif", b)
                    if d.textlength(deger, font=fd) <= kw - 80:
                        break
                d.text((cx + 36, y + 68 + (96 - b) // 2), deger, font=fd, fill=ton)
                if k.get("alt"):
                    sat = str(k["alt"]).split("\n")
                    yy = y + 72 + 124
                    for i, s in enumerate(sat):
                        d.text((cx + 40, yy), s, font=F("sans-sb" if i == 0 else "sans", 23),
                               fill=BEYAZ if i == 0 else SOLUK)
                        yy += 32
            y += kh + bosluk
        g = spec.get("genis")
        if g:
            gh = 150
            d.rounded_rectangle((M, y, W - M, y + gh), radius=26, fill=KART)
            aralikli(d, (M + 40, y + 46), tr_upper(str(g.get("etiket", ""))), F("sans-b", 19), BEYAZ, 2.2)
            if g.get("alt"):
                d.text((M + 40, y + 80), str(g["alt"]), font=F("sans", 21), fill=SOLUK)
            fs = F("serif", 56)
            if g.get("once") is not None:
                sonra, once = str(g["sonra"]), str(g["once"])
                x2 = W - M - 40 - d.textlength(sonra, font=fs)
                d.text((x2, y + 40), sonra, font=fs, fill=BEYAZ)
                ok = "→"
                fo = F("sans", 40)
                xo = x2 - 22 - d.textlength(ok, font=fo)
                d.text((xo, y + 52), ok, font=fo, fill=SOLUK)
                d.text((xo - 22 - d.textlength(once, font=fs), y + 40), once, font=fs, fill=SOLUK)
            elif g.get("deger"):
                dv = str(g["deger"])
                d.text((W - M - 40 - d.textlength(dv, font=fs), y + 40), dv, font=fs, fill=TURUNCU)
            y += gh + bosluk

    elif sablon == "maddeler":
        maddeler = spec.get("maddeler", [])
        bosluk = 22
        alan = (H - 250) - y - (110 if spec.get("sonuc") else 0)
        mh = min(170, (alan - bosluk * (len(maddeler) - 1)) // max(len(maddeler), 1))
        for i, m in enumerate(maddeler):
            d.rounded_rectangle((M, y, W - M, y + mh), radius=24, fill=KART)
            d.text((M + 36, y + mh // 2 - 44), f"{i + 1:02d}", font=F("serif", 62), fill=TURUNCU)
            tx = M + 150
            fb = F("serif", 40)
            mt = str(m.get("metin", ""))
            ft = F("sans", 24)
            sat = zengin_sar(d, mt, ft, W - M - 36 - tx)[:2] if mt else []
            blok = 48 + len(sat) * 32
            yy = y + (mh - blok) // 2 - 4
            d.text((tx, yy), str(m.get("baslik", "")), font=fb, fill=BEYAZ)
            yy += 52
            for s in sat:
                d.text((tx, yy), " ".join(k for k, _ in s), font=ft, fill=SOLUK)
                yy += 32
            y += mh + bosluk
        y += 8

    if spec.get("sonuc") and sablon in ("rakamlar", "maddeler"):
        y += 14
        satirlar_yaz(d, M, y, spec["sonuc"], F("serif-i", 36), BEYAZ, gen, 1.3)

    if sablon == "kapak" or sablon == "alinti":
        cap = 330 if sablon == "kapak" else 200
        foto = yuvarlak_foto(cap, 9)
        fx, fy = W - M - foto.width + 20, H - 110 - foto.height
        im.paste(foto, (fx, fy), foto)
        d.line((M, H - 238, M + 56, H - 238), fill=TURUNCU, width=4)
        imza(d, M, H - 220, buyuk=True)
    else:
        d.line((M, H - 196, W - M, H - 196), fill=CIZGI, width=2)
        foto = yuvarlak_foto(96, 5)
        im.paste(foto, (M, H - 158), foto)
        imza(d, M + 126, H - 156)
        if spec.get("kaynak"):
            fk = F("sans", 19)
            sat = str(spec["kaynak"]).split("\n")
            yy = H - 130 + (2 - len(sat)) * 13
            for s in sat:
                d.text((W - M - d.textlength(s, font=fk), yy), s, font=fk, fill=SOLUK)
                yy += 27
    im.save(cikti, optimize=True)


def site_kapak(spec, cikti):
    SW, SH, SM = 1600, 900, 130
    gen = SW - 2 * SM
    buyut = (lambda t: t.upper()) if spec.get("dil") == "en" else tr_upper

    def ciz(d, y0):
        y = y0
        if spec.get("ust"):
            d.line((SM, y + 15, SM + 64, y + 15), fill=TURUNCU, width=4)
            aralikli(d, (SM + 86, y), buyut(str(spec["ust"])), F("sans-b", 24), BEYAZ, 3.8)
            y += 84
        y = zengin_yaz(d, SM, y, spec.get("baslik", ""), "serif", 116, 70, gen, 3, ara=1.08)
        if spec.get("alt"):
            y += 40
            y = satirlar_yaz(d, SM, y, " ".join(str(spec["alt"]).split()), F("serif-i", 44), BEYAZ, gen * 0.8, 1.28)
        return y

    olcu = Image.new("RGB", (SW, SH * 2), BG)
    yukseklik = ciz(ImageDraw.Draw(olcu), 0)
    im = Image.new("RGB", (SW, SH), BG)
    ciz(ImageDraw.Draw(im), max(60, (SH - yukseklik) // 2 + 8))
    if cikti.lower().endswith((".jpg", ".jpeg")):
        im.save(cikti, quality=90, optimize=True)
    else:
        im.save(cikti, optimize=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    site = "--site" in args
    args = [a for a in args if a != "--site"]
    spec = yaml.safe_load(open(args[0], encoding="utf-8"))
    if site and spec.get("gorsel"):
        import kapak
        kapak.uret(spec, args[1])
    else:
        (site_kapak if site else uret)(spec, args[1])
    print(args[1])
