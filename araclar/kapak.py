#!/usr/bin/env python3
"""
Site kapağı: yazının ana rakamı, küçük bir grafik ya da konu çizimi (1600x900).

Kapak yazının başlığını tekrar etmez; başlık kartta zaten kapağın altında durur.
Kullanım:  python3 araclar/gorsel.py --site araclar/kapak-spec/<slug>.yml resimler/<slug>-kapak.jpg
           python3 araclar/kapak.py            (gorsel: alanı olan bütün spec'leri yeniden üretir)

Spec alanları (ust/baslik/alt alanlarının yanına eklenir):
  gorsel:   cubuk | kareler | noktalar | halka | pay | cizelge | sozler | kisiler | belge | tablo | ag
  zemin:    gece | kagit | sigorta | otomotiv | tedarik | servis-agi | liderlik | teknoloji
  rakam:    büyük rakam ("%69"); boşsa yalnızca çizim ve açıklama
  aciklama: rakamın altındaki tek cümle
  veri:     çizimin verisi:
    cubuk    [{ad, deger, yazi, vurgu}]   yatay çubuklar; eksi değer sıfırın soluna gider
    kareler / noktalar  0-100 arası tam sayı (100 birimden kaçı dolu)
    halka / pay         0-100 arası sayı
    cizelge  [{ad, alt, vurgu}]           zaman çizelgesi
    sozler   ["Veri", "Güven"]            kısa liste
    kisiler  [toplam, vurgulu]
    belge    satır sayısı
    tablo    [sütun başlığı, sütun başlığı]
    ag       (veri istemez)
"""
import glob
import os

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "araclar", "fonts")
S = 2  # çizim iki kat büyük yapılır, kenarlar yumuşasın diye küçültülür
W, H, M = 1600, 900, 110
AMBER = "#F2A541"
# zemin: (arka plan, ana yazı, ikincil yazı, vurgu, sönük çizim)
ZEMIN = {
    "gece": ("#12244A", "#EEF1F6", "#A9B8D2", AMBER, "#2F4777"),
    "kagit": ("#E8EAE5", "#12244A", "#4F5B6E", "#C97A12", "#BFC6CE"),
    "sigorta": ("#1F4E6B", "#F2F3F0", "#BDD2DF", AMBER, "#3F7291"),
    "otomotiv": ("#74300F", "#F6EFEA", "#E6C3B1", AMBER, "#A05A38"),
    "tedarik": ("#514009", "#F5F1E2", "#D8CB9B", AMBER, "#7D6823"),
    "servis-agi": ("#1D4A40", "#EFF5F2", "#B5D3C9", AMBER, "#3E7264"),
    "liderlik": ("#4A3058", "#F3EEF6", "#CFBBDA", AMBER, "#73557F"),
    "teknoloji": ("#2C3B68", "#EEF1F6", "#B9C4E2", AMBER, "#52649A"),
}


def F(ad, boyut):
    dosya = {"serif": "DMSerifDisplay-Regular.ttf", "sans": "SchibstedGrotesk-400.ttf",
             "orta": "SchibstedGrotesk-500.ttf", "kalin": "SchibstedGrotesk-600.ttf"}[ad]
    return ImageFont.truetype(os.path.join(FONT, dosya), int(boyut * S))


class Tuval:
    """1600x900 koordinatlarıyla çizer; içeride S kat büyük çalışır."""

    def __init__(self, zemin):
        self.bg, self.ink, self.ink2, self.vurgu, self.sonuk = ZEMIN[zemin]
        self.im = Image.new("RGB", (W * S, H * S), self.bg)
        self.d = ImageDraw.Draw(self.im)

    def kutu(self, x1, y1, x2, y2, renk=None, cizgi=None, kalin=4):
        self.d.rectangle([x1 * S, y1 * S, x2 * S, y2 * S], fill=renk, outline=cizgi, width=kalin * S)

    def daire(self, x, y, r, renk=None, cizgi=None, kalin=4):
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=renk, outline=cizgi, width=kalin * S)

    def kesik_daire(self, x, y, r, renk, kalin=5, parca=14):
        for i in range(parca):
            a = 360 / parca * i
            self.d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], a, a + 200 / parca, fill=renk, width=kalin * S)

    def cizgi(self, noktalar, renk, kalin=4):
        self.d.line([(x * S, y * S) for x, y in noktalar], fill=renk, width=kalin * S, joint="curve")

    def gen(self, metin, f):
        return self.d.textlength(metin, font=f) / S

    def yaz(self, x, y, metin, f, renk, hiza="ls"):
        self.d.text((x * S, y * S), metin, font=f, fill=renk, anchor=hiza)

    def sar(self, metin, f, genislik):
        satirlar, s = [], ""
        for k in str(metin).split():
            dene = (s + " " + k).strip()
            if s and self.gen(dene, f) > genislik:
                satirlar.append(s)
                s = k
            else:
                s = dene
        return satirlar + [s] if s else satirlar

    def sigdir(self, metin, ad, buyuk, kucuk, genislik):
        while buyuk > kucuk and self.gen(metin, F(ad, buyuk)) > genislik:
            buyuk -= 4
        return buyuk


def metin_blogu(t, spec, x, genislik):
    """Solda büyük rakam ve açıklama; dikey ortalı."""
    rakam, aciklama = str(spec.get("rakam") or ""), spec.get("aciklama", "")
    b = t.sigdir(rakam, "serif", 270, 90, genislik) if rakam else 0
    boy = 54 if rakam else 68
    fa = F("orta" if rakam else "serif", boy)
    sat = t.sar(aciklama, fa, genislik)
    ara = boy * 1.22
    toplam = (b * 0.78 + 56 if rakam else 0) + len(sat) * ara
    y = (H - toplam) / 2
    if rakam:
        t.yaz(x, y + b * 0.76, rakam, F("serif", b), t.vurgu)
        y += b * 0.78 + 56
    for s in sat:
        t.yaz(x, y + boy * 0.8, s, fa, t.ink)
        y += ara


def cubuk(t, spec):
    veri = spec["veri"]
    fa, fs = F("orta", 50), F("serif", 104)
    metin = spec.get("aciklama", "")
    fb = F("orta", 48)
    ust = t.sar(metin, fb, W - 2 * M)
    n = len(veri)
    satir = min(230, (H - 2 * 90 - len(ust) * 60 - (40 if ust else 0)) / n)
    y = (H - (len(ust) * 60 + (40 if ust else 0) + satir * n)) / 2
    for s in ust:
        t.yaz(M, y + 40, s, fb, t.ink2)
        y += 60
    y += 40 if ust else 0
    yazi_gen = max(t.gen(v["yazi"], fs) for v in veri) + 36
    en_az, en_cok = min(0, *(v["deger"] for v in veri)), max(0, *(v["deger"] for v in veri))
    sol = M + (yazi_gen if en_az < 0 else 0)
    sag = W - M - (yazi_gen if en_cok > 0 else 0)
    olc = (sag - sol) / (en_cok - en_az)
    sifir = sol - en_az * olc
    for v in veri:
        renk = t.vurgu if v.get("vurgu") else t.sonuk
        h = satir - 62 - 38
        ad_y, by = y + 40, y + 62
        x = sifir + v["deger"] * olc
        if en_az < 0:
            t.yaz(M, ad_y, v["ad"], fa, t.ink)
        else:
            t.yaz(sifir, ad_y, v["ad"], fa, t.ink)
        t.kutu(min(sifir, x), by, max(sifir, x), by + h, renk)
        boy = F("serif", min(104, h * 1.05))
        if v["deger"] < 0:
            t.yaz(x - 24, by + h / 2, v["yazi"], boy, t.ink, "rm")
        else:
            t.yaz(x + 24, by + h / 2, v["yazi"], boy, t.ink, "lm")
        y += satir
    if en_az < 0:
        t.cizgi([(sifir, y - satir * n + 50), (sifir, y - 10)], t.ink2, 3)


def izgara(t, spec, yuvarlak):
    dolu, adim = int(spec["veri"]), 62
    x0, y0 = W - M - 10 * adim + 8, (H - 10 * adim + 8) / 2
    for i in range(100):
        x, y = x0 + i % 10 * adim, y0 + i // 10 * adim
        renk = t.vurgu if i < dolu else t.sonuk
        if yuvarlak:
            t.daire(x + 27, y + 27, 23, renk)
        else:
            t.kutu(x, y, x + 53, y + 53, renk)
    metin_blogu(t, spec, M, x0 - M - 70)


def halka(t, spec):
    r, kalin = 300, 96
    cx, cy = W - M - r, H / 2
    k = [(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S]
    t.d.arc(k, 0, 360, fill=t.sonuk, width=kalin * S)
    t.d.arc(k, -90, -90 + 3.6 * float(spec["veri"]), fill=t.vurgu, width=kalin * S)
    metin_blogu(t, spec, M, W - 2 * M - 2 * r - 80)


def pay(t, spec):
    """Tam genişlik tek çubuk: bütünün içindeki pay."""
    p = float(spec["veri"])
    b = 250
    t.yaz(M, 330, spec["rakam"], F("serif", b), t.vurgu)
    fa = F("orta", 54)
    y = 445
    for s in t.sar(spec.get("aciklama", ""), fa, W - 2 * M):
        t.yaz(M, y, s, fa, t.ink)
        y += 66
    x = M + (W - 2 * M) * p / 100
    t.kutu(M, 600, x - 5, 770, t.vurgu)
    t.kutu(x + 5, 600, W - M, 770, t.sonuk)


def cizelge(t, spec):
    veri = spec["veri"]
    adim = (W - 2 * M) / len(veri)
    ust, y = spec.get("rakam"), 560
    if ust:
        t.yaz(M, 290, ust, F("serif", t.sigdir(ust, "serif", 210, 90, W - 2 * M)), t.vurgu)
    boy = 54 if ust else 80
    fa = F("orta" if ust else "serif", boy)
    yy = 390 if ust else 250
    for s in t.sar(spec.get("aciklama", ""), fa, W - 2 * M):
        t.yaz(M, yy, s, fa, t.ink)
        yy += boy * 1.22
    t.cizgi([(M + 40, y), (M + 40 + adim * (len(veri) - 1), y)], t.sonuk, 10)
    for i, v in enumerate(veri):
        x = M + adim * i
        t.daire(x + 40, y, 40 if v.get("vurgu") else 28, t.vurgu if v.get("vurgu") else t.ink)
        if v.get("vurgu") == "?":
            t.yaz(x + 40, y + 1, "?", F("kalin", 54), t.bg, "mm")
        t.yaz(x, y + 130, str(v["ad"]), F("serif", 72), t.ink)
        yy = y + 196
        for s in t.sar(v.get("alt", ""), F("sans", 44), adim - 40):
            t.yaz(x, yy, s, F("sans", 44), t.ink2)
            yy += 54


def sozler(t, spec):
    """Sağda kısa liste, solda açıklama."""
    veri = spec["veri"]
    b = min(t.sigdir(s, "serif", 124, 60, 700) for s in veri)
    satir = min(170, (H - 200) / len(veri))
    y, x = (H - satir * len(veri)) / 2, 800
    for i, s in enumerate(veri):
        t.cizgi([(x, y), (W - M, y)], t.sonuk, 3)
        t.yaz(x, y + satir / 2, s, F("serif", b), t.vurgu if i == spec.get("vurgu", -1) else t.ink, "lm")
        y += satir
    t.cizgi([(x, y), (W - M, y)], t.sonuk, 3)
    metin_blogu(t, spec, M, x - M - 80)


def kisi(t, x, y, o, renk, bos=False):
    if bos:
        t.kesik_daire(x, y - 100 * o, 58 * o, renk, 6)
        t.d.arc([(x - 105 * o) * S, (y - 15 * o) * S, (x + 105 * o) * S, (y + 195 * o) * S], 180, 360, fill=renk, width=6 * S)
    else:
        t.daire(x, y - 100 * o, 58 * o, renk)
        t.d.pieslice([(x - 105 * o) * S, (y - 15 * o) * S, (x + 105 * o) * S, (y + 195 * o) * S], 180, 360, fill=renk)


def kisiler(t, spec):
    toplam, vurgulu = spec["veri"]
    x0 = W - M - 105 - (toplam - 1) * 245
    for i in range(toplam):
        bos = i >= toplam - vurgulu
        kisi(t, x0 + i * 245, H / 2 + 40, 1.05, t.vurgu if bos else t.sonuk, bos)
    metin_blogu(t, spec, M, x0 - 105 - M - 60)


def belge(t, spec):
    n = int(spec["veri"])
    x, y, g, h = W - M - 480, 90, 480, H - 180
    t.kutu(x, y, x + g, y + h, t.ink)
    ara = (h - 110) / (n - 1)
    uzun = [1, .92, .97, .7, 1, .88, .55]
    for i in range(n):
        yy = y + 55 + i * ara
        t.cizgi([(x + 50, yy), (x + 50 + (g - 100) * uzun[i % 7], yy)], t.vurgu if i in spec.get("vurgu", []) else t.sonuk, 9)
    metin_blogu(t, spec, M, x - M - 80)


def tablo(t, spec):
    x, y, g, satir = 740, 130, W - M - 740, 128
    f = F("orta", 44)
    t.yaz(x, y + 30, spec["veri"][0], f, t.ink2)
    t.yaz(x + g - 70, y + 30, spec["veri"][1], f, t.ink2, "ms")
    for i, u in enumerate((.95, .62, .8, .45)):
        yy = y + 70 + i * (satir + 16)
        t.cizgi([(x, yy), (x + g, yy)], t.sonuk, 3)
        t.kutu(x, yy + 50, x + (g - 220) * u, yy + 94, t.ink if i != 1 else t.vurgu)
        t.kesik_daire(x + g - 70, yy + 72, 42, t.vurgu if i == 1 else t.ink2, 6)
        if i == 1:
            t.yaz(x + g - 70, yy + 73, "?", F("kalin", 50), t.vurgu, "mm")
    metin_blogu(t, spec, M, x - M - 70)


def ag(t, spec):
    """Kuruluş şeması ve şemanın dışından herkese bağlanan bir kişi."""
    cx = 1120
    ust, orta = (cx, 170), [(cx - 250, 420), (cx, 420), (cx + 250, 420)]
    alt = [(cx - 330, 690), (cx - 170, 690), (cx, 690), (cx + 170, 690), (cx + 330, 690)]
    disari = (cx + 330, 180)
    for o in orta:
        t.cizgi([ust, o], t.sonuk, 6)
    for o, l in ((0, (0, 1)), (1, (2,)), (2, (3, 4))):
        for a in l:
            t.cizgi([orta[o], alt[a]], t.sonuk, 6)
    for h in (orta[1], orta[2], alt[1], alt[2], alt[3], alt[4]):
        t.cizgi([disari, h], t.vurgu, 5)
    for p in [ust] + orta + alt:
        t.daire(*p, 34, t.ink)
    t.daire(*disari, 48, t.vurgu)
    metin_blogu(t, spec, M, 560)


CIZIM = {"cubuk": cubuk, "kareler": lambda t, s: izgara(t, s, False), "noktalar": lambda t, s: izgara(t, s, True),
         "halka": halka, "pay": pay, "cizelge": cizelge, "sozler": sozler, "kisiler": kisiler,
         "belge": belge, "tablo": tablo, "ag": ag}


def uret(spec, cikti):
    t = Tuval(spec.get("zemin", "gece"))
    CIZIM[spec["gorsel"]](t, spec)
    im = t.im.resize((W, H), Image.LANCZOS)
    im.save(cikti, quality=90, optimize=True)


if __name__ == "__main__":
    for yol in sorted(glob.glob(os.path.join(ROOT, "araclar", "kapak-spec", "*.yml"))):
        s = yaml.safe_load(open(yol, encoding="utf-8"))
        if s.get("gorsel"):
            slug = os.path.basename(yol)[:-4]
            ad = slug[:-3] + "-kapak-en.jpg" if slug.endswith(".en") else slug + "-kapak.jpg"
            uret(s, os.path.join(ROOT, "resimler", ad))
            print(ad)
