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
    kapak: /resimler/gorsel.jpg     (isteğe bağlı kapak görseli)
    sira: 1                         (isteğe bağlı: aynı gün birden fazla yazı varsa büyük sayı üstte)
    ---

    Gövde Markdown ile yazılır: boş satırla paragraf, "- " ile madde, **kalın**, ## ara başlık,
    [metin](https://...) link, ![açıklama](/resimler/dosya.jpg) resim.
    Tek başına bir satırda duran YouTube linki otomatik olarak video oynatıcıya dönüşür.

RESİMLER
  resimler/ klasörüne konur. Derleme sırasında 1600 pikselden geniş veya 400 KB'tan büyük
  resimler otomatik küçültülür.
"""
import hashlib, html, json, os, re, shutil, unicodedata

import markdown
import yaml
from PIL import Image, ImageOps

SITE = "https://mesuthacifazlioglu.github.io"
YAZAR = "Mesut Hacıfazlıoğlu"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
ETIKET = {"Sigorta": "t-sigorta", "Mobilite": "t-mobilite", "Tedarik": "t-tedarik",
          "Liderlik": "t-liderlik", "Pazarlama": "t-pazarlama", "Ekonomi": "t-ekonomi",
          "Teknoloji": "t-teknoloji"}
ROOT = os.path.dirname(os.path.abspath(__file__))

LI_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>')


def tarih_metni(iso):
    y, a, g = iso.split("-")
    return f"{int(g)} {AYLAR[int(a) - 1]} {y}"


YT = re.compile(r"(?:https?://)?(?:www\.|m\.)?(?:youtube\.com/(?:watch\?v=|shorts/|embed/)|youtu\.be/)([\w-]{11})[^\s<\"]*")


def youtube_iframe(vid):
    return (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" '
            'title="YouTube video" loading="lazy" allow="accelerometer; autoplay; clipboard-write; '
            'encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>')


def md_to_html(md):
    out = markdown.markdown(md, extensions=["extra", "sane_lists"], output_format="html")
    # Tek başına paragraf olan YouTube linklerini video oynatıcıya çevir
    def yt(m):
        v = YT.search(m.group(0))
        return youtube_iframe(v.group(1)) if v else m.group(0)
    out = re.sub(r"<p>\s*(?:<a [^>]*>)?\s*(?:https?://)?(?:www\.|m\.)?(?:youtube\.com|youtu\.be)/[^\s<]*\s*(?:</a>)?\s*</p>", yt, out)
    # Dış linkler yeni sekmede açılsın
    out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', out)
    out = out.replace("<img ", '<img loading="lazy" ')
    return out


def slugla(t):
    t = t.lower().translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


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
    return meta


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
            im = Image.open(yol)
            im = ImageOps.exif_transpose(im)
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


def css_surumu():
    return hashlib.md5(open(os.path.join(ROOT, "assets", "style.css"), "rb").read()).hexdigest()[:8]


CSS_V = ""


def sayfa(y):
    e = lambda x: html.escape(x, quote=True)
    url = f"{SITE}/yazilar/{y['slug']}/"
    kapak = y.get("kapak", "")
    gorsel = (kapak if kapak.startswith("http") else SITE + kapak) if kapak else f"{SITE}/assets/og.png"
    kapak_html = f'<img class="cover-img" src="{e(kapak)}" alt="">' if kapak else ""
    li = ""
    if y.get("linkedin"):
        li = (f'<div class="li-box"><p>Bu yazının kısa hali LinkedIn\'de. Yorumlarını orada paylaşabilirsin.</p>'
              f'<a class="btn-li" href="{e(y["linkedin"])}" target="_blank" rel="noopener">{LI_SVG} LinkedIn\'de gör</a></div>')
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(y['baslik'])} | {YAZAR}</title>
<meta name="description" content="{e(y['ozet'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{YAZAR}">
<meta property="og:title" content="{e(y['baslik'])}">
<meta property="og:description" content="{e(y['ozet'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{gorsel}">
<meta property="article:published_time" content="{y['tarih']}">
<meta name="author" content="{YAZAR}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Allura&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={CSS_V}">
</head>
<body>
<header>
  <div class="wrap nav">
    <a href="/" class="logo">{YAZAR}</a>
    <nav class="menu" id="menu">
      <a href="/#yazilar">Yazılar</a>
      <a href="/#hakkimda">Hakkımda</a>
    </nav>
    <button class="burger" id="burger" aria-label="Menüyü aç">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
    </button>
  </div>
</header>
<main>
  <article class="article">
    <a class="back" href="/#yazilar">← Tüm yazılar</a><br>
    <span class="tag {ETIKET.get(y['kategori'], 't-sigorta')}">{e(y['kategori'])}</span>
    <h1>{e(y['baslik'])}</h1>
    <div class="meta-line"><span>{tarih_metni(y['tarih'])}</span><span>{YAZAR}</span></div>
    {kapak_html}
    <div class="body">
{md_to_html(y['govde'])}
    </div>
    {li}
    <a class="back" href="/#yazilar" style="margin-top:18px">← Tüm yazılar</a>
  </article>
</main>
<footer>
  <div class="wrap">
    <div>© {y['tarih'][:4]} {YAZAR}</div>
    <div><a href="https://www.linkedin.com/in/mesuthacifazlioglu/" target="_blank" rel="noopener">LinkedIn</a></div>
  </div>
</footer>
<script>
const menu=document.getElementById("menu");
document.getElementById("burger").onclick=()=>menu.classList.toggle("open");
</script>
</body>
</html>
"""


def rakamlari_yaz(s):
    yol = os.path.join(ROOT, "veri", "rakamlar.yml")
    if not os.path.exists(yol):
        return s
    veri = yaml.safe_load(open(yol, encoding="utf-8")) or {}
    e = lambda x: html.escape(str(x if x is not None else ""), quote=False)
    kartlar = "".join(
        f'      <div class="stat"><div class="k">{e(k.get("baslik"))}</div><div class="v">{e(k.get("deger"))}</div>'
        f'<div class="s">{e(k.get("aciklama"))}</div></div>\n' for k in (veri.get("kartlar") or []))
    blok = ""
    if kartlar:
        blok = f'    <div class="stats">\n{kartlar}    </div>\n'
        if veri.get("kaynak"):
            blok += f'    <div class="src">Kaynak: {e(veri["kaynak"])}</div>\n'
    s, n = re.subn(r"    <!-- RAKAMLAR-BASLA -->\n.*?    <!-- RAKAMLAR-BITIS -->",
                   lambda _: "    <!-- RAKAMLAR-BASLA -->\n" + blok + "    <!-- RAKAMLAR-BITIS -->", s, flags=re.S)
    if n != 1:
        raise SystemExit("index.html içinde RAKAMLAR-BASLA / RAKAMLAR-BITIS işaretleri bulunamadı")
    return s


def main():
    global CSS_V
    CSS_V = css_surumu()
    resimleri_kucult()
    klasor = os.path.join(ROOT, "icerik")
    yazilar = sorted((oku(os.path.join(klasor, f)) for f in os.listdir(klasor) if f.endswith(".md")),
                     key=lambda y: (y["tarih"], int(y.get("sira") or 0), y["slug"]), reverse=True)
    hedef = os.path.join(ROOT, "yazilar")
    if os.path.isdir(hedef):
        shutil.rmtree(hedef)
    for y in yazilar:
        d = os.path.join(hedef, y["slug"])
        os.makedirs(d)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(sayfa(y))

    liste = [{"baslik": y["baslik"], "ozet": y["ozet"], "kategori": y["kategori"],
              "tarih": tarih_metni(y["tarih"]), "url": f"/yazilar/{y['slug']}/",
              "linkedin": y.get("linkedin", ""), "kapak": y.get("kapak", "")} for y in yazilar]
    blok = "const yazilar = " + json.dumps(liste, ensure_ascii=False, indent=2) + ";"
    idx = os.path.join(ROOT, "index.html")
    s = open(idx, encoding="utf-8").read()
    s, n = re.subn(r"// YAZILAR-BASLA\n.*?// YAZILAR-BITIS",
                   lambda _: "// YAZILAR-BASLA\n" + blok + "\n// YAZILAR-BITIS", s, flags=re.S)
    if n != 1:
        raise SystemExit("index.html içinde YAZILAR-BASLA / YAZILAR-BITIS işaretleri bulunamadı")
    s = rakamlari_yaz(s)
    s = re.sub(r'href="/assets/style\.css(\?v=\w+)?"', f'href="/assets/style.css?v={CSS_V}"', s)
    open(idx, "w", encoding="utf-8").write(s)
    print(f"{len(yazilar)} yazı derlendi.")


if __name__ == "__main__":
    main()
