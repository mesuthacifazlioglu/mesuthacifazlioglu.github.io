#!/usr/bin/env python3
"""
Siteyi derler:  python3 build.py   (gerekli paketler: pip install markdown pyyaml pillow)

Normalde bunu çalıştırmana gerek yok: depoya her gönderimde GitHub Actions
(.github/workflows/yayinla.yml) bu betiği çalıştırıp siteyi yayımlar.

YAZI EKLEMENİN İKİ YOLU
  1) Panel: https://app.pagescms.org  ->  "Yazılar" -> yeni yazı. Kaydedince site güncellenir.
  2) Elle: icerik/ klasörüne  YYYY-AA-GG-kisa-baslik.md  dosyası ekle:

    ---
    baslik: Yazının başlığı
    kategori: Sigorta
    ozet: Ana sayfadaki kartta görünecek 1-2 cümle.
    linkedin: https://www.linkedin.com/feed/update/urn:li:activity:.../   (boş bırakılabilir)
    kapak: /resimler/gorsel.jpg     (isteğe bağlı; boşsa otomatik kapak görseli üretilir)
    sira: 1                         (isteğe bağlı: aynı gün birden fazla yazı varsa büyük sayı üstte)
    ---

    Gövde Markdown ile yazılır: boş satırla paragraf, "- " ile madde, **kalın**, ## ara başlık,
    [metin](https://...) link, ![açıklama](/resimler/dosya.jpg) resim.
    Tek başına bir satırda duran YouTube linki otomatik olarak video oynatıcıya dönüşür.

    Grafik eklemek için:
      ```grafik
      tip: bar                 # bar veya line
      baslik: Grafik başlığı
      birim: "%"               # isteğe bağlı
      kaynak: TSB, ODMD        # isteğe bağlı
      etiketler: [A, B, C]
      seriler:
        - ad: Değişim
          degerler: [10, -5, 3]
      ```

RESİMLER
  resimler/ klasörüne konur. 1600 pikselden geniş veya 400 KB'tan büyük resimler otomatik küçültülür.

DİĞER VERİLER
  veri/rakamlar.yml  : ana sayfadaki rakam kartları
  veri/ozgecmis.yml  : özgeçmiş (TR: /ozgecmis/, EN: /en/)
"""
import hashlib, html, json, math, os, re, shutil, unicodedata
import urllib.parse as up
from datetime import datetime, timezone
from email.utils import format_datetime

import markdown
import yaml
from PIL import Image, ImageDraw, ImageFont, ImageOps

SITE = "https://mesuthacifazlioglu.github.io"
YAZAR = "Mesut Hacıfazlıoğlu"
GOATCOUNTER = "https://mesuthacifazlioglu.goatcounter.com/count"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
ETIKET = {"Sigorta": "t-sigorta", "Mobilite": "t-mobilite", "Tedarik": "t-tedarik",
          "Liderlik": "t-liderlik", "Pazarlama": "t-pazarlama", "Ekonomi": "t-ekonomi",
          "Teknoloji": "t-teknoloji"}
RENK = {"Sigorta": "#3fd0a0", "Mobilite": "#a99ff0", "Tedarik": "#f5b85c", "Liderlik": "#f08aa8",
        "Pazarlama": "#7cc0f5", "Ekonomi": "#e3dd6a", "Teknoloji": "#62d6e3"}
ROOT = os.path.dirname(os.path.abspath(__file__))
CSS_V = ""

LI_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>')
X_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18.9 2H22l-7.1 8.1L23 22h-6.6l-5.2-6.8L5.3 22H2.2l7.6-8.7L1.5 2h6.7l4.7 6.2L18.9 2zm-1.2 18h1.7L7.4 3.9H5.6L17.7 20z"/></svg>'
WA_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4C2.6 15.6 2.1 13.8 2.1 12 2.1 6.5 6.5 2.1 12 2.1S21.9 6.5 21.9 12 17.5 21.8 12 21.8zM12 0C5.4 0 0 5.4 0 12c0 2.1.6 4.2 1.6 6L0 24l6.2-1.6c1.8 1 3.8 1.5 5.8 1.5 6.6 0 12-5.4 12-12S18.6 0 12 0z"/></svg>'
LINK_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/></svg>'


def e(x):
    return html.escape(str(x if x is not None else ""), quote=True)


def tarih_metni(iso):
    y, a, g = iso.split("-")
    return f"{int(g)} {AYLAR[int(a) - 1]} {y}"


# ---------------------------------------------------------------- Markdown

YT = re.compile(r"(?:https?://)?(?:www\.|m\.)?(?:youtube\.com/(?:watch\?v=|shorts/|embed/)|youtu\.be/)([\w-]{11})[^\s<\"]*")


def youtube_iframe(vid):
    return (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" '
            'title="YouTube video" loading="lazy" allow="accelerometer; autoplay; clipboard-write; '
            'encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>')


def grafik_html(kod):
    try:
        g = yaml.safe_load(html.unescape(kod)) or {}
        veri = {"tip": g.get("tip", "bar"), "etiketler": [str(x) for x in g.get("etiketler", [])],
                "birim": str(g.get("birim", "") or ""),
                "seriler": [{"ad": str(s.get("ad", "")), "degerler": [float(v) for v in s.get("degerler", [])]}
                            for s in (g.get("seriler") or [])]}
    except Exception as hata:
        return f'<p><em>Grafik okunamadı: {e(hata)}</em></p>'
    ust_baslik = f'<div class="grafik-baslik">{e(g["baslik"])}</div>' if g.get("baslik") else ""
    kaynak = f'<div class="grafik-kaynak">Kaynak: {e(g["kaynak"])}</div>' if g.get("kaynak") else ""
    return (f'<figure class="grafik">{ust_baslik}<div class="grafik-alan"><canvas data-grafik="{e(json.dumps(veri, ensure_ascii=False))}"'
            f' role="img" aria-label="{e(g.get("baslik", "Grafik"))}"></canvas></div>{kaynak}</figure>')


def md_to_html(md):
    out = markdown.markdown(md, extensions=["extra", "sane_lists"], output_format="html")
    out = re.sub(r'<pre><code class="language-grafik">(.*?)</code></pre>', lambda m: grafik_html(m.group(1)), out, flags=re.S)

    def yt(m):
        v = YT.search(m.group(0))
        return youtube_iframe(v.group(1)) if v else m.group(0)
    out = re.sub(r"<p>\s*(?:<a [^>]*>)?\s*(?:https?://)?(?:www\.|m\.)?(?:youtube\.com|youtu\.be)/[^\s<]*\s*(?:</a>)?\s*</p>", yt, out)
    out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', out)
    out = out.replace("<img ", '<img loading="lazy" ')
    return out


def duz_metin(md):
    t = re.sub(r"```.*?```", " ", md, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"[#*_>\[\]()!-]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def slugla(t):
    t = t.lower().translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


# ---------------------------------------------------------------- Okuma

def oku(yol):
    metin = open(yol, encoding="utf-8").read().replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", metin, re.S)
    if not m:
        raise SystemExit(f"Ön bilgi (---) bulunamadı: {yol}")
    meta = yaml.safe_load(m.group(1)) or {}
    meta = {k: ("" if v is None else v) for k, v in meta.items()}
    for k in ("baslik", "kategori", "ozet", "linkedin", "kapak"):
        meta[k] = str(meta.get(k, "")).strip()
    ad = os.path.basename(yol)[:-3]
    if not re.match(r"\d{4}-\d{2}-\d{2}-", ad):
        raise SystemExit(f"Dosya adı YYYY-AA-GG-... ile başlamalı: {yol}")
    meta["tarih"] = ad[:10]
    meta["slug"] = slugla(ad[11:]) or slugla(meta["baslik"])
    meta["govde"] = m.group(2)
    for k in ("baslik", "kategori", "ozet"):
        if not meta.get(k):
            raise SystemExit(f"'{k}' eksik: {yol}")
    meta["dakika"] = max(1, math.ceil(len(duz_metin(meta["govde"]).split()) / 200))
    meta["url"] = f"/yazilar/{meta['slug']}/"
    return meta


# ---------------------------------------------------------------- Resimler

def resimleri_kucult():
    klasor = os.path.join(ROOT, "resimler")
    if not os.path.isdir(klasor):
        return
    for ad in os.listdir(klasor):
        yol = os.path.join(klasor, ad)
        uz = ad.lower().rsplit(".", 1)[-1]
        if uz not in ("jpg", "jpeg", "png", "webp") or not os.path.isfile(yol):
            continue
        try:
            im = ImageOps.exif_transpose(Image.open(yol))
        except Exception as hata:
            print(f"Resim okunamadı, atlandı: {ad} ({hata})")
            continue
        if im.width <= 1600 and os.path.getsize(yol) <= 400_000:
            continue
        if im.width > 1600:
            im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        if uz in ("jpg", "jpeg"):
            im.convert("RGB").save(yol, "JPEG", quality=82, optimize=True, progressive=True)
        elif uz == "webp":
            im.save(yol, "WEBP", quality=82)
        else:
            im.save(yol, "PNG", optimize=True)
        print(f"Küçültüldü: {ad} -> {os.path.getsize(yol) // 1024} KB")


def font(ad, boyut):
    return ImageFont.truetype(os.path.join(ROOT, "araclar", "fonts", ad), boyut)


def satirlara_bol(ciz, metin, f, genislik):
    satirlar, satir = [], ""
    for k in metin.split():
        dene = (satir + " " + k).strip()
        if ciz.textlength(dene, font=f) <= genislik:
            satir = dene
        else:
            if satir:
                satirlar.append(satir)
            satir = k
    if satir:
        satirlar.append(satir)
    return satirlar


def kapak_uret(y):
    """1200x627 otomatik kapak görseli (LinkedIn / sosyal medya önizlemesi)."""
    W, H = 1200, 627
    im = Image.new("RGB", (W, H), "#06223f")
    d = ImageDraw.Draw(im)
    renk = RENK.get(y["kategori"], "#3fd0a0")
    d.ellipse([W - 330, -170, W + 170, 330], fill="#0a3260")
    d.ellipse([W - 220, H - 160, W + 120, H + 180], fill="#0a3260")
    d.rectangle([0, 0, W, 12], fill=renk)
    kat = y["kategori"].replace("i", "İ").upper()
    fk = font("Inter-SemiBold.otf", 24)
    kw = d.textlength(kat, font=fk)
    d.rounded_rectangle([72, 70, 72 + kw + 36, 114], radius=10, fill=renk)
    d.text((90, 78), kat, font=fk, fill="#06223f")
    boyut = 66
    while True:
        fb = font("Inter-Bold.otf", boyut)
        satirlar = satirlara_bol(d, y["baslik"], fb, W - 170)
        if len(satirlar) <= 3 or boyut <= 44:
            break
        boyut -= 4
    yy = 150
    for s in satirlar[:4]:
        d.text((72, yy), s, font=fb, fill="#e8f1fb")
        yy += int(boyut * 1.2)
    if len(satirlar) <= 2:
        fo = font("Inter-Regular.otf", 28)
        oz = satirlara_bol(d, y["ozet"], fo, W - 260)
        if len(oz) > 3:
            oz = oz[:3]
            oz[-1] = oz[-1].rstrip(".,;: ") + "…"
        yy += 14
        for s in oz:
            d.text((72, yy), s, font=fo, fill="#9cbde3")
            yy += 40
    try:
        foto = Image.open(os.path.join(ROOT, "assets", "mesut.jpg")).convert("RGB").resize((64, 64), Image.LANCZOS)
        maske = Image.new("L", (64, 64), 0)
        ImageDraw.Draw(maske).ellipse([0, 0, 63, 63], fill=255)
        im.paste(foto, (72, H - 100), maske)
        ad_x = 152
    except Exception:
        ad_x = 72
    d.line([72, H - 122, W - 72, H - 122], fill="#1a4d86", width=2)
    d.text((ad_x, H - 92), YAZAR, font=font("Inter-SemiBold.otf", 30), fill="#e8f1fb")
    ft = font("Inter-Regular.otf", 24)
    alt_yazi = f"{tarih_metni(y['tarih'])}  ·  mesuthacifazlioglu.github.io"
    d.text((W - 72 - d.textlength(alt_yazi, font=ft), H - 86), alt_yazi, font=ft, fill="#9cbde3")
    klasor = os.path.join(ROOT, "assets", "kapak")
    os.makedirs(klasor, exist_ok=True)
    im.save(os.path.join(klasor, f"{y['slug']}.png"), "PNG", optimize=True)
    return f"/assets/kapak/{y['slug']}.png"


# ---------------------------------------------------------------- Şablon parçaları

def bas(baslik, aciklama, url, gorsel, tur="website", dil="tr", ek=""):
    alt_dil = ""
    if url in (f"{SITE}/", f"{SITE}/en/"):
        alt_dil = (f'<link rel="alternate" hreflang="tr" href="{SITE}/">\n'
                   f'<link rel="alternate" hreflang="en" href="{SITE}/en/">\n')
    return f"""<!DOCTYPE html>
<html lang="{dil}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(baslik)}</title>
<meta name="description" content="{e(aciklama)}">
<link rel="canonical" href="{url}">
{alt_dil}<meta property="og:type" content="{tur}">
<meta property="og:site_name" content="{YAZAR}">
<meta property="og:title" content="{e(baslik)}">
<meta property="og:description" content="{e(aciklama)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{gorsel}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta name="twitter:card" content="summary_large_image">
<meta name="author" content="{YAZAR}">
<link rel="alternate" type="application/rss+xml" title="{YAZAR}" href="/feed.xml">
<link rel="icon" href="/assets/favicon.png">
<link rel="stylesheet" href="/assets/fonts.css?v={CSS_V}">
<link rel="stylesheet" href="/assets/style.css?v={CSS_V}">
<script data-goatcounter="{GOATCOUNTER}" async src="https://gc.zgo.at/count.js"></script>
{ek}</head>
<body>
"""


def ust(dil="tr"):
    if dil == "en":
        menu = ('<a href="/en/#about">About</a><a href="/en/#experience">Experience</a>'
                '<a href="/en/#writing">Writing</a><a class="dil" href="/" hreflang="tr">TR</a>')
        logo_href = "/en/"
    else:
        menu = ('<a href="/#yazilar">Yazılar</a><a href="/ozgecmis/">Özgeçmiş</a>'
                '<a href="/#hakkimda">Hakkımda</a><a class="dil" href="/en/" hreflang="en">EN</a>')
        logo_href = "/"
    return f"""<header>
  <div class="wrap nav">
    <a href="{logo_href}" class="logo">{YAZAR}</a>
    <nav class="menu" id="menu">{menu}</nav>
    <button class="burger" id="burger" aria-label="Menu">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
    </button>
  </div>
</header>
"""


def alt(dil="tr"):
    rss_yazi = "RSS" if dil == "en" else "RSS ile takip et"
    return f"""<footer>
  <div class="wrap">
    <div>© {datetime.now().year} {YAZAR}</div>
    <div class="footer-links"><a href="/feed.xml">{rss_yazi}</a><a href="https://www.linkedin.com/in/mesuthacifazlioglu/" target="_blank" rel="noopener">LinkedIn</a></div>
  </div>
</footer>
<script>
const menu=document.getElementById("menu");
document.getElementById("burger").onclick=()=>menu.classList.toggle("open");
menu.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>menu.classList.remove("open")));
</script>
"""


GRAFIK_JS = """<script src="/assets/chart.umd.min.js"></script>
<script>
document.querySelectorAll("canvas[data-grafik]").forEach(c => {
  const g = JSON.parse(c.dataset.grafik);
  const renk = ["#3fd0a0", "#a99ff0", "#f5b85c", "#7cc0f5", "#f08aa8"];
  const fmt = v => Number(v).toLocaleString("tr-TR") + (g.birim || "");
  new Chart(c, {
    type: g.tip === "line" ? "line" : "bar",
    data: { labels: g.etiketler, datasets: g.seriler.map((s, i) => ({
      label: s.ad, data: s.degerler,
      backgroundColor: g.tip === "line" ? renk[i % 5] : s.degerler.map(v => v < 0 ? "#f08aa8" : renk[i % 5]),
      borderColor: renk[i % 5], borderWidth: g.tip === "line" ? 3 : 0, borderRadius: 6, tension: .3 })) },
    options: { responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: g.seriler.length > 1, labels: { color: "#d6e6f7" } },
                 tooltip: { callbacks: { label: ctx => " " + (ctx.dataset.label ? ctx.dataset.label + ": " : "") + fmt(ctx.parsed.y) } } },
      scales: { x: { ticks: { color: "#9cbde3" }, grid: { display: false } },
                y: { ticks: { color: "#9cbde3", callback: fmt }, grid: { color: "#1a4d86" } } } }
  });
});
</script>
"""


# ---------------------------------------------------------------- Yazı sayfası

def yazi_sayfasi(y, ilgili):
    url = f"{SITE}{y['url']}"
    kapak = y.get("kapak", "")
    gorsel = (kapak if kapak.startswith("http") else SITE + kapak) if kapak else SITE + y["oto_kapak"]
    kapak_html = f'<img class="cover-img" src="{e(kapak)}" alt="">' if kapak else ""
    govde = md_to_html(y["govde"])
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": y["baslik"],
          "description": y["ozet"], "datePublished": y["tarih"], "image": gorsel, "inLanguage": "tr",
          "author": {"@type": "Person", "name": YAZAR, "url": SITE + "/"}, "mainEntityOfPage": url}
    ek = (f'<meta property="article:published_time" content="{y["tarih"]}">\n'
          f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')
    li = ""
    if y.get("linkedin"):
        li = (f'<div class="li-box"><p>Bu yazının kısa hali LinkedIn\'de. Yorumlarını orada paylaşabilirsin.</p>'
              f'<a class="btn-li" href="{e(y["linkedin"])}" target="_blank" rel="noopener">{LI_SVG} LinkedIn\'de gör</a></div>')
    q = up.quote(url, safe="")
    qt = up.quote(y["baslik"] + " " + url, safe="")
    paylas = f"""<div class="paylas"><span>Paylaş:</span>
      <a href="https://www.linkedin.com/sharing/share-offsite/?url={q}" target="_blank" rel="noopener" aria-label="LinkedIn'de paylaş">{LI_SVG}</a>
      <a href="https://twitter.com/intent/tweet?text={qt}" target="_blank" rel="noopener" aria-label="X'te paylaş">{X_SVG}</a>
      <a href="https://wa.me/?text={qt}" target="_blank" rel="noopener" aria-label="WhatsApp ile paylaş">{WA_SVG}</a>
      <button type="button" class="kopyala" data-url="{e(url)}" aria-label="Linki kopyala">{LINK_SVG}<span>Linki kopyala</span></button>
    </div>"""
    ilgili_html = ""
    if ilgili:
        kartlar = "".join(
            f'<a class="mini" href="{x["url"]}"><span class="tag {ETIKET.get(x["kategori"], "t-sigorta")}">{e(x["kategori"])}</span>'
            f'<strong>{e(x["baslik"])}</strong><span class="mini-meta">{tarih_metni(x["tarih"])} · {x["dakika"]} dk</span></a>'
            for x in ilgili)
        ilgili_html = f'<section class="ilgili"><h2>Diğer yazılar</h2><div class="mini-grid">{kartlar}</div></section>'
    grafik = GRAFIK_JS if "data-grafik=" in govde else ""
    return (bas(f"{y['baslik']} | {YAZAR}", y["ozet"], url, gorsel, "article", "tr", ek) + ust("tr") + f"""<main>
  <article class="article">
    <a class="back" href="/#yazilar">← Tüm yazılar</a><br>
    <span class="tag {ETIKET.get(y['kategori'], 't-sigorta')}">{e(y['kategori'])}</span>
    <h1>{e(y['baslik'])}</h1>
    <div class="meta-line"><img class="yazar-foto" src="/assets/mesut.jpg" alt="" width="28" height="28"><span>{YAZAR}</span><span>{tarih_metni(y['tarih'])}</span><span>{y['dakika']} dk okuma</span></div>
    {kapak_html}
    <div class="body">
{govde}
    </div>
    {paylas}
    {li}
    {ilgili_html}
    <a class="back" href="/#yazilar" style="margin-top:18px">← Tüm yazılar</a>
  </article>
</main>
""" + alt("tr") + """<script>
document.querySelectorAll(".kopyala").forEach(b => b.addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(b.dataset.url); b.querySelector("span").textContent = "Kopyalandı"; }
  catch (err) { prompt("Linki kopyala:", b.dataset.url); }
}));
</script>
""" + grafik + "</body>\n</html>\n")


def ilgili_bul(y, yazilar):
    digerleri = [x for x in yazilar if x["slug"] != y["slug"]]
    ayni = [x for x in digerleri if x["kategori"] == y["kategori"]]
    return (ayni + [x for x in digerleri if x not in ayni])[:3]


# ---------------------------------------------------------------- Özgeçmiş

def cv_govde(cv, dil, yazilar):
    s = "_" + dil
    tr = dil == "tr"

    def T(a, b):
        return a if tr else b
    deneyim = "".join(
        f"""<div class="is"><div class="is-ust"><div><strong>{e(d['rol' + s])}</strong><span>{e(d['sirket'])}</span></div>
        <div class="is-tarih">{e(d['tarih' + s])}</div></div><ul>{''.join(f'<li>{e(m)}</li>' for m in d.get('maddeler' + s, []))}</ul></div>"""
        for d in cv.get("deneyim", []))
    egitim = "".join(
        f'<div class="is"><div class="is-ust"><div><strong>{e(o["okul" + s])}</strong><span>{e(o["bolum" + s])}</span></div>'
        f'<div class="is-tarih">{e(o["yil"])}</div></div></div>' for o in cv.get("egitim", []))
    chips = "".join(f"<span>{e(k)}</span>" for k in cv.get("yetkinlikler" + s, []))
    sert = ", ".join(e(k) for k in cv.get("sertifikalar" + s, []))
    diller = ", ".join(e(k) for k in cv.get("diller" + s, []))
    pdf = T("/assets/Mesut-Hacifazlioglu-Ozgecmis.pdf", "/assets/Mesut-Hacifazlioglu-CV.pdf")
    yazi_bolumu = ""
    if yazilar:
        yazi_bolumu = (f'<section id="writing" class="cv-bolum yazdir-gizle"><h2>{T("Son yazılar", "Writing")}</h2>'
                       + ("" if tr else '<p class="muted">I publish short, data-driven analyses on insurance, supply management and mobility (currently in Turkish).</p>')
                       + '<div class="mini-grid">'
                       + "".join(f'<a class="mini" href="{x["url"]}"><span class="tag {ETIKET.get(x["kategori"], "t-sigorta")}">{e(x["kategori"])}</span>'
                                 f'<strong>{e(x["baslik"])}</strong><span class="mini-meta">{tarih_metni(x["tarih"])}</span></a>' for x in yazilar[:3])
                       + '</div></section>')
    return f"""<main>
  <div class="wrap cv">
    <section id="about" class="cv-ust">
      <img class="avatar" src="/assets/mesut.jpg" alt="{YAZAR}" width="120" height="120">
      <div>
        <h1>{YAZAR}</h1>
        <div class="role">{e(cv['unvan' + s])}</div>
        <div class="muted">{e(cv['konum' + s])} · <a href="{e(cv['linkedin'])}">linkedin.com/in/mesuthacifazlioglu</a></div>
        <div class="cv-butonlar yazdir-gizle">
          <a class="btn" href="{pdf}" download>{T('PDF olarak indir', 'Download CV (PDF)')}</a>
          <a class="btn-li" href="{e(cv['linkedin'])}" target="_blank" rel="noopener">{LI_SVG} LinkedIn</a>
        </div>
      </div>
    </section>
    <section class="cv-bolum"><h2>{T('Özet', 'Summary')}</h2><p>{e(cv['ozet' + s])}</p></section>
    <section id="experience" class="cv-bolum"><h2>{T('Deneyim', 'Experience')}</h2>{deneyim}</section>
    <section class="cv-bolum"><h2>{T('Eğitim', 'Education')}</h2>{egitim}</section>
    <section class="cv-bolum"><h2>{T('Yetkinlikler', 'Skills')}</h2><div class="chips">{chips}</div></section>
    <section class="cv-bolum iki"><div><h2>{T('Sertifikalar', 'Certifications')}</h2><p>{sert}</p></div>
      <div><h2>{T('Diller', 'Languages')}</h2><p>{diller}</p></div></section>
    {yazi_bolumu}
  </div>
</main>
"""


def cv_sayfalari(yazilar):
    yol = os.path.join(ROOT, "veri", "ozgecmis.yml")
    if not os.path.exists(yol):
        return
    cv = yaml.safe_load(open(yol, encoding="utf-8"))
    for dil, klasor, baslik, aciklama in (
            ("tr", "ozgecmis", f"Özgeçmiş | {YAZAR}", cv.get("ozet_tr", "")),
            ("en", "en", f"{YAZAR} | {cv.get('unvan_en', '')}", cv.get("ozet_en", ""))):
        d = os.path.join(ROOT, klasor)
        os.makedirs(d, exist_ok=True)
        icerik = (bas(baslik, aciklama, f"{SITE}/{klasor}/", f"{SITE}/assets/og.png", "profile", dil)
                  + ust(dil) + cv_govde(cv, dil, yazilar) + alt(dil) + "</body>\n</html>\n")
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(icerik)


# ---------------------------------------------------------------- Ana sayfa, site haritası, RSS

def rakamlari_yaz(s):
    yol = os.path.join(ROOT, "veri", "rakamlar.yml")
    if not os.path.exists(yol):
        return s
    veri = yaml.safe_load(open(yol, encoding="utf-8")) or {}
    h = lambda x: html.escape(str(x if x is not None else ""), quote=False)
    kartlar = "".join(
        f'      <div class="stat"><div class="k">{h(k.get("baslik"))}</div><div class="v">{h(k.get("deger"))}</div>'
        f'<div class="s">{h(k.get("aciklama"))}</div></div>\n' for k in (veri.get("kartlar") or []))
    blok = ""
    if kartlar:
        blok = f'    <div class="stats">\n{kartlar}    </div>\n'
        if veri.get("kaynak"):
            blok += f'    <div class="src">Kaynak: {h(veri["kaynak"])}</div>\n'
    s, n = re.subn(r"    <!-- RAKAMLAR-BASLA -->\n.*?    <!-- RAKAMLAR-BITIS -->",
                   lambda _: "    <!-- RAKAMLAR-BASLA -->\n" + blok + "    <!-- RAKAMLAR-BITIS -->", s, flags=re.S)
    if n != 1:
        raise SystemExit("index.html içinde RAKAMLAR-BASLA / RAKAMLAR-BITIS işaretleri bulunamadı")
    return s


def ana_sayfa(yazilar):
    liste = [{"baslik": y["baslik"], "ozet": y["ozet"], "kategori": y["kategori"],
              "tarih": tarih_metni(y["tarih"]), "url": y["url"], "dakika": y["dakika"],
              "linkedin": y.get("linkedin", ""), "kapak": y.get("kapak", "")} for y in yazilar]
    blok = "const yazilar = " + json.dumps(liste, ensure_ascii=False, indent=2) + ";"
    idx = os.path.join(ROOT, "index.html")
    s = open(idx, encoding="utf-8").read()
    s, n = re.subn(r"// YAZILAR-BASLA\n.*?// YAZILAR-BITIS",
                   lambda _: "// YAZILAR-BASLA\n" + blok + "\n// YAZILAR-BITIS", s, flags=re.S)
    if n != 1:
        raise SystemExit("index.html içinde YAZILAR-BASLA / YAZILAR-BITIS işaretleri bulunamadı")
    s = rakamlari_yaz(s)
    s = re.sub(r'href="/assets/(style|fonts)\.css(\?v=\w+)?"', lambda m: f'href="/assets/{m.group(1)}.css?v={CSS_V}"', s)
    open(idx, "w", encoding="utf-8").write(s)


def site_haritasi(yazilar):
    son = max([y["tarih"] for y in yazilar] or ["2026-12-01"])
    adresler = [(f"{SITE}/", son), (f"{SITE}/ozgecmis/", son), (f"{SITE}/en/", son)]
    adresler += [(SITE + y["url"], y["tarih"]) for y in yazilar]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "".join(f"  <url><loc>{u}</loc><lastmod>{t}</lastmod></url>\n" for u, t in adresler)
    xml += "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(xml)
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")


def rss(yazilar):
    def t(iso):
        return format_datetime(datetime.strptime(iso, "%Y-%m-%d").replace(hour=9, tzinfo=timezone.utc))
    ogeler = "".join(f"""    <item>
      <title>{e(y['baslik'])}</title>
      <link>{SITE}{y['url']}</link>
      <guid>{SITE}{y['url']}</guid>
      <pubDate>{t(y['tarih'])}</pubDate>
      <category>{e(y['kategori'])}</category>
      <description>{e(y['ozet'])}</description>
    </item>
""" for y in yazilar[:30])
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{YAZAR}</title>
    <link>{SITE}/</link>
    <description>Sigorta, tedarik ve mobilite üzerine analizler</description>
    <language>tr</language>
    <atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>
{ogeler}  </channel>
</rss>
"""
    open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8").write(xml)


# ---------------------------------------------------------------- Ana akış

def main():
    global CSS_V
    h = hashlib.md5()
    for f in ("style.css", "fonts.css"):
        h.update(open(os.path.join(ROOT, "assets", f), "rb").read())
    CSS_V = h.hexdigest()[:8]
    resimleri_kucult()

    klasor = os.path.join(ROOT, "icerik")
    yazilar = sorted((oku(os.path.join(klasor, f)) for f in os.listdir(klasor) if f.endswith(".md")),
                     key=lambda y: (y["tarih"], int(y.get("sira") or 0), y["slug"]), reverse=True)

    kapak_klasoru = os.path.join(ROOT, "assets", "kapak")
    if os.path.isdir(kapak_klasoru):
        shutil.rmtree(kapak_klasoru)
    for y in yazilar:
        y["oto_kapak"] = kapak_uret(y)

    hedef = os.path.join(ROOT, "yazilar")
    if os.path.isdir(hedef):
        shutil.rmtree(hedef)
    for y in yazilar:
        d = os.path.join(hedef, y["slug"])
        os.makedirs(d)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(yazi_sayfasi(y, ilgili_bul(y, yazilar)))

    ana_sayfa(yazilar)
    cv_sayfalari(yazilar)
    site_haritasi(yazilar)
    rss(yazilar)
    print(f"{len(yazilar)} yazı derlendi.")


if __name__ == "__main__":
    main()
