#!/usr/bin/env python3
"""
Siteyi derler:  python3 build.py   (gerekli paketler: pip install markdown pyyaml pillow)

Normalde bunu çalıştırmana gerek yok: depoya her gönderimde GitHub Actions
(.github/workflows/yayinla.yml) bu betiği çalıştırıp siteyi yayımlar.

SİTE İKİ DİLLİDİR
  Türkçe : /            yazılar /yazilar/<slug>/     özgeçmiş /ozgecmis/
  English: /en/         posts   /en/posts/<slug>/    CV       /en/cv/
  Diğer diller için menüdeki dil seçici sayfayı Google Çeviri ile açar.

YAZI EKLEMENİN İKİ YOLU
  1) Panel: https://app.pagescms.org  ->  "Yazılar" (Türkçe) veya "Posts (English)".
  2) Elle: icerik/ klasörüne  YYYY-AA-GG-kisa-baslik.md  dosyası ekle:

    ---
    baslik: Yazının başlığı
    kategori: Sigorta               (Sigorta, Otomotiv, Tedarik, Liderlik, Pazarlama, Ekonomi, Teknoloji)
    ozet: Ana sayfadaki kartta görünecek 1-2 cümle.
    linkedin: https://www.linkedin.com/feed/update/urn:li:activity:.../   (boş bırakılabilir)
    kapak: /resimler/gorsel.jpg     (isteğe bağlı; kartta ve paylaşım önizlemesinde bu görsel kullanılır)
    rakam: "+%43,8"                 (isteğe bağlı; kartın görselinde büyük puntoyla görünen anahtar rakam)
    rakam_aciklama: Kısa açıklama   (isteğe bağlı; rakamın altındaki tek satırlık açıklama)
    sira: 1                         (isteğe bağlı: aynı gün birden fazla yazı varsa büyük sayı üstte)
    konular: [servis-agi]           (isteğe bağlı: kategori dışında görüneceği konu sayfaları; KONULAR listesine bak)
    ---

    İngilizce çevirisi icerik/en/ klasörüne AYNI DOSYA ADIYLA konur (kategori Türkçe anahtar olarak
    kalır, sitede İngilizce gösterilir). Çevirisi olmayan yazılar yalnızca Türkçe sitede görünür.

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
  veri/rakamlar.yml  : ana sayfadaki rakam kartları (Türkçe ve _en alanları)
  veri/ozgecmis.yml  : özgeçmiş (Türkçe ve İngilizce)
"""
import hashlib, html, json, math, os, re, shutil, unicodedata
import urllib.parse as up
from datetime import datetime, timezone
from email.utils import format_datetime

import markdown
import yaml
from PIL import Image, ImageDraw, ImageFont, ImageOps

SITE = "https://mesuthacifazlioglu.com"
CEVIRI_HOST = "https://mesuthacifazlioglu-com.translate.goog"
YAZAR = "Mesut Hacıfazlıoğlu"
LINKEDIN = "https://www.linkedin.com/in/mesuthacifazlioglu/"
EPOSTA = "mesut@mesuthacifazlioglu.com"
# Basit botların adresi toplamasını zorlaştırmak için HTML karakter kodlarıyla yazılır
EPOSTA_KODLU = "".join(f"&#{ord(c)};" for c in EPOSTA)
CF_ANALYTICS_TOKEN = "9f554fee25284f44ae4c21429319a567"  # Cloudflare Web Analytics
ROOT = os.path.dirname(os.path.abspath(__file__))
CSS_V = ""

ETIKET = {"Sigorta": "t-sigorta", "Otomotiv": "t-mobilite", "Tedarik": "t-tedarik",
          "Liderlik": "t-liderlik", "Pazarlama": "t-pazarlama", "Ekonomi": "t-ekonomi",
          "Teknoloji": "t-teknoloji"}
RENK = {"Sigorta": "#3fd0a0", "Otomotiv": "#a99ff0", "Tedarik": "#f5b85c", "Liderlik": "#f08aa8",
        "Pazarlama": "#7cc0f5", "Ekonomi": "#e3dd6a", "Teknoloji": "#62d6e3"}
KATEGORI_EN = {"Sigorta": "Insurance", "Otomotiv": "Automotive", "Tedarik": "Vendor Management",
               "Liderlik": "Leadership", "Pazarlama": "Marketing", "Ekonomi": "Economy",
               "Teknoloji": "Technology"}
DIGER_DILLER = [("de", "Deutsch"), ("fr", "Français"), ("es", "Español"), ("it", "Italiano"),
                ("nl", "Nederlands"), ("ar", "العربية"), ("ru", "Русский"), ("zh-CN", "中文")]

L = {
    "tr": {
        "aylar": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"],
        "ana": "/", "yazi_kok": "/yazilar/", "cv": "/ozgecmis/", "hk": "/hakkimda/", "feed": "/feed.xml",
        "menu_yazilar": "Yazılar", "menu_cv": "Özgeçmiş", "menu_hakkimda": "Hakkımda", "dil_menu": "Dil",
        "diger_diller": "Diğer diller (Google Çeviri)", "tema": "Açık/koyu tema", "one_cikan": "Öne çıkan",
        "eyebrow": "Tedarik Yönetimi · Otomotiv · Sigorta · Liderlik", "h1": "Otomotiv ve sigorta verilerini, sahada tedarikçi ağı yöneten birinin gözüyle okuyorum.",
        "lead": "Tedarik yönetimi, otomotiv ve sigorta kesişiminde gördüklerimi, öğrendiklerimi ve çıkardığım dersleri burada topluyorum.",
        "hero_lead": "Sigorta ve otomotiv verilerini, sahada tedarikçi ağı yöneten birinin gözüyle okuyorum.",
        "son": "Son analizler", "tumu": "Tümü", "devam": "Devamını oku →", "dk": "dk okuma", "dk_kisa": "dk",
        "kaynak": "Kaynak", "tum_yazilar": "← Tüm yazılar", "paylas": "Paylaş:", "kopyala": "Linki kopyala",
        "kopyalandi": "Kopyalandı", "diger": "Diğer yazılar",
        "li_kutu": "Bu yazının kısa hali LinkedIn'de. Yorumlarını orada paylaşabilirsin.", "li_gor": "LinkedIn'de gör",
        "rol": "Tedarik ve Hizmet Ağı Yönetimi · Operasyonel Dönüşüm",
        "hakkinda1": "9 yılı aşkın süredir hasar ve servis ağları odağında tedarikçi yönetimi, performans yönetişimi ve operasyonel süreç tasarımı üzerine çalışıyorum.",
        "hakkinda2": "Bu sayfada tedarik yönetimini merkeze alarak otomotiv pazarındaki değişimleri ve sigorta verilerini kendi penceremden yorumladığım kısa notlar paylaşıyorum. Buradaki görüşler kişiseldir ve çalıştığım kurumu temsil etmez.",
        "chips": ["Tedarik Yönetimi", "Hizmet Ağı Optimizasyonu", "Performans Yönetişimi", "Otomotiv Pazarı", "Sigorta Operasyonları"],
        "li_baglan": "LinkedIn'de bağlantı kur →", "cv_gor": "Özgeçmişimi gör", "rss": "RSS ile takip et",
        "site_baslik": f"{YAZAR} | Tedarik, Otomotiv, Sigorta, Liderlik",
        "site_aciklama": "Tedarik yönetimi, otomotiv, sigorta ve liderlik üzerine veriye dayalı analizler ve notlar.",
        "rss_aciklama": "Tedarik yönetimi, otomotiv, sigorta ve liderlik üzerine analizler", "sayi": "tr-TR",
    },
    "en": {
        "aylar": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
        "ana": "/en/", "yazi_kok": "/en/posts/", "cv": "/en/cv/", "hk": "/en/about/", "feed": "/en/feed.xml",
        "menu_yazilar": "Posts", "menu_cv": "CV", "menu_hakkimda": "About", "dil_menu": "Language",
        "diger_diller": "Other languages (Google Translate)", "tema": "Light/dark theme", "one_cikan": "Featured",
        "eyebrow": "Vendor Management · Automotive · Insurance · Leadership", "h1": "Reading automotive and insurance data through the eyes of someone who manages a vendor network in the field.",
        "lead": "This is where I collect what I see, learn and take away at the intersection of vendor management, automotive and insurance.",
        "hero_lead": "Reading insurance and automotive data through the eyes of someone who manages a vendor network in the field.",
        "son": "Latest analyses", "tumu": "All", "devam": "Read more →", "dk": "min read", "dk_kisa": "min",
        "kaynak": "Source", "tum_yazilar": "← All posts", "paylas": "Share:", "kopyala": "Copy link",
        "kopyalandi": "Copied", "diger": "More posts",
        "li_kutu": "A shorter version of this post is on LinkedIn (in Turkish). Join the conversation there.", "li_gor": "View on LinkedIn",
        "rol": "Vendor & Service Network Management · Operational Transformation",
        "hakkinda1": "For 9+ years I have worked on vendor management, performance governance and operational process design, focused on claims and service networks.",
        "hakkinda2": "Here I share short notes, with vendor management at the centre, interpreting shifts in the automotive market and insurance data from my own vantage point. Views are my own and do not represent my employer.",
        "chips": ["Vendor Management", "Service Network Optimization", "Performance Governance", "Automotive Market", "Insurance Operations"],
        "li_baglan": "Connect on LinkedIn →", "cv_gor": "View my CV", "rss": "RSS feed",
        "site_baslik": f"{YAZAR} | Vendor Management, Automotive, Insurance, Leadership",
        "site_aciklama": "Data-driven analyses and notes on vendor management, automotive, insurance and leadership.",
        "rss_aciklama": "Analyses on vendor management, automotive, insurance and leadership", "sayi": "en-US",
    },
}

LI_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>')
X_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18.9 2H22l-7.1 8.1L23 22h-6.6l-5.2-6.8L5.3 22H2.2l7.6-8.7L1.5 2h6.7l4.7 6.2L18.9 2zm-1.2 18h1.7L7.4 3.9H5.6L17.7 20z"/></svg>'
WA_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4C2.6 15.6 2.1 13.8 2.1 12 2.1 6.5 6.5 2.1 12 2.1S21.9 6.5 21.9 12 17.5 21.8 12 21.8zM12 0C5.4 0 0 5.4 0 12c0 2.1.6 4.2 1.6 6L0 24l6.2-1.6c1.8 1 3.8 1.5 5.8 1.5 6.6 0 12-5.4 12-12S18.6 0 12 0z"/></svg>'
LINK_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/></svg>'
AY_SVG = '<svg class="i-ay" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'
GUNES_SVG = '<svg class="i-gunes" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
# Kategori ikonları (kart görselinde rakam yoksa kullanılır)
IKON = {
    "Sigorta": '<path d="M12 2.5l8 3v6c0 5-3.4 8.6-8 10-4.6-1.4-8-5-8-10v-6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "Otomotiv": '<path d="M5 16.5h14M3.5 16.5v-4l2-5h13l2 5v4"/><circle cx="7.5" cy="17" r="2"/><circle cx="16.5" cy="17" r="2"/><path d="M5 12h14"/>',
    "Tedarik": '<circle cx="12" cy="5" r="2.3"/><circle cx="5" cy="18" r="2.3"/><circle cx="19" cy="18" r="2.3"/><circle cx="12" cy="13" r="2.3"/><path d="M12 7.3v3.4M10.3 14.6l-3.6 2M13.7 14.6l3.6 2"/>',
    "Liderlik": '<path d="M5 21V4"/><path d="M5 4h11l-2 4 2 4H5"/>',
    "Pazarlama": '<path d="M3 10v4h3l7 4V6l-7 4z"/><path d="M17 9a4 4 0 0 1 0 6M19.5 6.5a7.5 7.5 0 0 1 0 11"/>',
    "Ekonomi": '<path d="M3 20h18"/><path d="M4 16l5-5 4 3 7-7"/><path d="M15 7h5v5"/>',
    "Teknoloji": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
}
GLOBE_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>'


def e(x):
    return html.escape(str(x if x is not None else ""), quote=True)


def tarih_metni(iso, dil="tr"):
    y, a, g = iso.split("-")
    ay = L[dil]["aylar"][int(a) - 1]
    return f"{int(g)} {ay} {y}" if dil == "tr" else f"{ay} {int(g)}, {y}"


def kategori_adi(k, dil):
    return KATEGORI_EN.get(k, k) if dil == "en" else k


# ---------------------------------------------------------------- Markdown

YT = re.compile(r"(?:https?://)?(?:www\.|m\.)?(?:youtube\.com/(?:watch\?v=|shorts/|embed/)|youtu\.be/)([\w-]{11})[^\s<\"]*")


def youtube_iframe(vid):
    return (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" '
            'title="YouTube video" loading="lazy" allow="accelerometer; autoplay; clipboard-write; '
            'encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>')


def grafik_html(kod, dil):
    try:
        g = yaml.safe_load(html.unescape(kod)) or {}
        veri = {"tip": g.get("tip", "bar"), "etiketler": [str(x) for x in g.get("etiketler", [])],
                "birim": str(g.get("birim", "") or ""), "sayi": L[dil]["sayi"],
                "seriler": [{"ad": str(s.get("ad", "")), "degerler": [float(v) for v in s.get("degerler", [])]}
                            for s in (g.get("seriler") or [])]}
    except Exception as hata:
        return f'<p><em>Grafik okunamadı / chart error: {e(hata)}</em></p>'
    ust_baslik = f'<div class="grafik-baslik">{e(g["baslik"])}</div>' if g.get("baslik") else ""
    kaynak = f'<div class="grafik-kaynak">{L[dil]["kaynak"]}: {e(g["kaynak"])}</div>' if g.get("kaynak") else ""
    return (f'<figure class="grafik">{ust_baslik}<div class="grafik-alan"><canvas data-grafik="{e(json.dumps(veri, ensure_ascii=False))}"'
            f' role="img" aria-label="{e(g.get("baslik", "Grafik"))}"></canvas></div>{kaynak}</figure>')


def md_to_html(md, dil="tr"):
    out = markdown.markdown(md, extensions=["extra", "sane_lists"], output_format="html")
    out = re.sub(r'<pre><code class="language-grafik">(.*?)</code></pre>', lambda m: grafik_html(m.group(1), dil), out, flags=re.S)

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

def oku(yol, dil):
    metin = open(yol, encoding="utf-8").read().replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", metin, re.S)
    if not m:
        raise SystemExit(f"Ön bilgi (---) bulunamadı: {yol}")
    meta = yaml.safe_load(m.group(1)) or {}
    meta = {k: ("" if v is None else v) for k, v in meta.items()}
    for k in ("baslik", "kategori", "ozet", "linkedin", "kapak", "rakam", "rakam_aciklama"):
        meta[k] = str(meta.get(k, "")).strip()
    if meta["kategori"] in ("Mobilite", "Mobility"):  # eski kategori adı: Otomotiv'e çevrilir
        meta["kategori"] = "Otomotiv"
    ad = os.path.basename(yol)[:-3]
    if not re.match(r"\d{4}-\d{2}-\d{2}-", ad):
        raise SystemExit(f"Dosya adı YYYY-AA-GG-... ile başlamalı: {yol}")
    kon = meta.get("konular") or []
    meta["konular"] = [str(k).strip() for k in (kon if isinstance(kon, list) else str(kon).split(",")) if str(k).strip()]
    meta["dosya"] = ad
    meta["dil"] = dil
    meta["tarih"] = ad[:10]
    meta["slug"] = slugla(ad[11:]) or slugla(meta["baslik"])
    meta["govde"] = m.group(2)
    for k in ("baslik", "kategori", "ozet"):
        if not meta.get(k):
            raise SystemExit(f"'{k}' eksik: {yol}")
    meta["dakika"] = max(1, math.ceil(len(duz_metin(meta["govde"]).split()) / 200))
    meta["url"] = f"{L[dil]['yazi_kok']}{meta['slug']}/"
    return meta


def yazilari_oku(klasor, dil):
    if not os.path.isdir(klasor):
        return []
    return sorted((oku(os.path.join(klasor, f), dil) for f in os.listdir(klasor) if f.endswith(".md")),
                  key=lambda y: (y["tarih"], int(y.get("sira") or 0), y["slug"]), reverse=True)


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
    dil = y["dil"]
    W, H = 1200, 627
    im = Image.new("RGB", (W, H), "#12244A")
    d = ImageDraw.Draw(im)
    renk = "#F2A541"
    d.rectangle([0, 0, W, 10], fill=renk)
    kat = kategori_adi(y["kategori"], dil)
    kat = kat.replace("i", "İ").upper() if dil == "tr" else kat.upper()
    fk = font("Inter-SemiBold.otf", 24)
    kw = d.textlength(kat, font=fk)
    d.rectangle([72, 84, 86, 98], fill=renk)
    d.text((98, 76), kat, font=fk, fill="#F2A541")
    boyut = 66
    while True:
        fb = font("DMSerifDisplay-Regular.ttf", boyut)
        satirlar = satirlara_bol(d, y["baslik"], fb, W - 170)
        if len(satirlar) <= 3 or boyut <= 44:
            break
        boyut -= 4
    yy = 150
    for s in satirlar[:4]:
        d.text((72, yy), s, font=fb, fill="#EEF1F6")
        yy += int(boyut * 1.2)
    if len(satirlar) <= 2:
        fo = font("Inter-Regular.otf", 28)
        oz = satirlara_bol(d, y["ozet"], fo, W - 260)
        if len(oz) > 3:
            oz = oz[:3]
            oz[-1] = oz[-1].rstrip(".,;: ") + "…"
        yy += 14
        for s in oz:
            d.text((72, yy), s, font=fo, fill="#A9B8D2")
            yy += 40
    try:
        foto = Image.open(os.path.join(ROOT, "assets", "mesut.jpg")).convert("RGB").resize((64, 64), Image.LANCZOS)
        maske = Image.new("L", (64, 64), 0)
        ImageDraw.Draw(maske).ellipse([0, 0, 63, 63], fill=255)
        im.paste(foto, (72, H - 100), maske)
        ad_x = 152
    except Exception:
        ad_x = 72
    d.line([72, H - 122, W - 72, H - 122], fill="#2A4170", width=2)
    d.text((ad_x, H - 92), YAZAR, font=font("Inter-SemiBold.otf", 30), fill="#EEF1F6")
    ft = font("Inter-Regular.otf", 24)
    alt_yazi = f"{tarih_metni(y['tarih'], dil)}  ·  mesuthacifazlioglu.com"
    d.text((W - 72 - d.textlength(alt_yazi, font=ft), H - 86), alt_yazi, font=ft, fill="#A9B8D2")
    alt_klasor = "kapak" if dil == "tr" else os.path.join("kapak", "en")
    klasor = os.path.join(ROOT, "assets", alt_klasor)
    os.makedirs(klasor, exist_ok=True)
    im.save(os.path.join(klasor, f"{y['slug']}.png"), "PNG", optimize=True)
    return f"/assets/{alt_klasor.replace(os.sep, '/')}/{y['slug']}.png"


# ---------------------------------------------------------------- Konular (ana sayfa, konu sayfaları)
# Her konu bir veya birden fazla kategoriyi ve/veya ön bilgideki "konular:" etiketini kapsar.
KONULAR = [
    {"id": "sigorta", "en": "insurance", "kat": ["Sigorta"],
     "ad_tr": "Sigorta sektörü", "ad_en": "Insurance industry",
     "acik_tr": "Prim üretimi, hasar maliyetleri ve düzenlemeler: sektör verilerinin operasyona ne söylediği.",
     "acik_en": "Premium production, claims costs and regulation, and what the sector's data means for operations."},
    {"id": "otomotiv", "en": "automotive", "kat": ["Otomotiv"],
     "ad_tr": "Otomotiv pazarı", "ad_en": "Automotive market",
     "acik_tr": "Satış verileri, vergi ve elektrifikasyon: pazardaki değişimin servis ve hasar tarafına yansıması.",
     "acik_en": "Sales data, taxation and electrification, and how market shifts reach repair and claims."},
    {"id": "tedarik", "en": "procurement", "kat": ["Tedarik"],
     "ad_tr": "Satın alma ve tedarikçi yönetimi", "ad_en": "Procurement and supplier management",
     "acik_tr": "Tedarikçi seçimi, maliyet baskısı, sözleşme ve kıyaslama: satın almanın masadaki gerçekleri.",
     "acik_en": "Supplier selection, cost pressure, contracts and benchmarks: procurement as it happens at the table."},
    {"id": "servis-agi", "en": "service-networks", "kat": [],
     "ad_tr": "Hizmet ağı optimizasyonu", "ad_en": "Service network optimization",
     "acik_tr": "Anlaşmalı servis ve hizmet sağlayıcı ağlarının kapasitesi, standardı ve performansı.",
     "acik_en": "Capacity, standards and performance of contracted repair and service-provider networks."},
    {"id": "liderlik", "en": "leadership", "kat": ["Liderlik", "Pazarlama", "Ekonomi"],
     "ad_tr": "İş dünyası ve liderlik", "ad_en": "Business and leadership",
     "acik_tr": "Ekip, gösterge sahipliği, halef planlaması ve şirketlerin değişime hazırlığı.",
     "acik_en": "Teams, KPI ownership, succession and how ready companies are for change."},
    {"id": "teknoloji", "en": "technology", "kat": ["Teknoloji"],
     "ad_tr": "Teknoloji ve yapay zekâ", "ad_en": "Technology and AI",
     "acik_tr": "Yapay zekânın işe, zamana ve değere etkisi: teknolojiyi operasyon gözüyle okumak.",
     "acik_en": "How AI changes work, time and value, read from an operations perspective."},
]
KAT_KONU = {"Sigorta": "sigorta", "Otomotiv": "otomotiv", "Tedarik": "tedarik", "Liderlik": "liderlik",
            "Pazarlama": "liderlik", "Ekonomi": "liderlik", "Teknoloji": "teknoloji"}


def konu_url(k, dil):
    return f"/yazilar/konu/{k['id']}/" if dil == "tr" else f"/en/posts/topic/{k['en']}/"


def konu_ad(k, dil):
    return k["ad_" + dil]


def konu_yazilari(k, yazilar):
    return [y for y in yazilar if y["kategori"] in k["kat"] or k["id"] in y.get("konular", [])]


def yazi_konulari(y):
    """Yazının ait olduğu konu id'leri (filtre için, boşlukla ayrılmış)."""
    return " ".join(k["id"] for k in KONULAR if y["kategori"] in k["kat"] or k["id"] in y.get("konular", []))


def _motif_ic(kid):
    if kid == "sigorta":
        return ''.join(f'<path class="ciz" pathLength="100" d="M10 {y} L48 {y + 16} L86 {y} L48 {y - 16}Z"/>' for y in (66, 48, 30))
    if kid == "otomotiv":
        ticks = ""
        for i in range(9):
            a = math.radians(210 - i * 30)
            x1, y1 = 48 + 34 * math.cos(a), 58 - 34 * math.sin(a)
            x2, y2 = 48 + 27 * math.cos(a), 58 - 27 * math.sin(a)
            ticks += f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}"/>'
        return (f'<path class="ciz" pathLength="100" d="M18.6 75 A34 34 0 1 1 77.4 75"/>{ticks}'
                '<path class="ciz" pathLength="100" d="M48 58 L68 36"/><circle class="dolu" cx="48" cy="58" r="4"/>')
    if kid == "tedarik":
        s = '<circle class="dolu" cx="48" cy="48" r="6"/>'
        for i in range(6):
            a = math.radians(90 + i * 60)
            x, y = 48 + 34 * math.cos(a), 48 - 34 * math.sin(a)
            s += f'<path class="ciz" pathLength="100" d="M48 48 L{x:.1f} {y:.1f}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="5"/>'
        return s
    if kid == "servis-agi":
        s = "".join(f'<circle class="dolu" cx="{12 + c * 18}" cy="{12 + r * 18}" r="2"/>' for r in range(5) for c in range(5))
        return s + '<path class="ciz" pathLength="100" d="M12 84 L30 66 L48 66 L48 48 L66 30 L84 30 L84 12"/><circle cx="12" cy="84" r="5"/><circle cx="84" cy="12" r="5"/>'
    if kid == "liderlik":
        return '<path d="M8 88 H88"/><path class="ciz" pathLength="100" d="M8 80 H28 V62 H46 V44 H64 V26 H84 V10"/>'
    if kid == "teknoloji":
        lit = {1, 4, 6, 7, 9, 14}
        return "".join(f'<rect class="{"dolu" if (r * 4 + c) in lit else ""}" x="{8 + c * 21}" y="{8 + r * 21}" width="17" height="17"/>'
                       for r in range(4) for c in range(4))
    return ""


def motif(kid):
    return f'<svg class="motif" viewBox="0 0 96 96" aria-hidden="true" focusable="false">{_motif_ic(kid)}</svg>'


# ---------------------------------------------------------------- Arayüz metinleri (yeni tasarım)
M = {
    "tr": {
        "atla": "İçeriğe geç", "menu": "Menü", "m_analiz": "Analizler", "m_konu": "Konular", "m_veri": "Veriler",
        "analizler": "Analizler", "tum_analizler": "Tüm analizler", "dizin": "Tüm yazılar", "hepsi": "Hepsi",
        "bos": "Bu konuda henüz yazı yok.", "son_yazilar": "Son yazılar", "veri_yol": "/veriler/", "veri_tumu": "Tüm sektör verileri",
        "veri_ozet": "Aylık resmi bültenler ve canlı piyasa verisi. Ayrıntı, hesaplama ve kaynaklar veriler sayfasında.",
        "endeks": "Bu ayın rakamları", "endeks_alt": "Kaynaklar ve hesaplama", "veriler": "Sektör verileri",
        "veri_acik": "Sigorta ve otomotiv derneklerinin aylık bültenleri, TÜİK enflasyonu ve canlı piyasa verisi. Her rakamın kaynağı ve dönemi yanında.",
        "canli": "Canlı: sayfa açıldığında alınır", "aylik": "Aylık: resmi bültenden, elle güncellenir",
        "konular": "Konular", "konu_acik": "Altı alan, tek bakış açısı: sahada tedarikçi ve hizmet ağı yöneten birinin gözü.",
        "yazi_sayisi": "{n} yazı", "son": "Son yazı", "hakkinda": "Hakkımda",
        "linkedin": "LinkedIn profili", "cv_sayfa": "Özgeçmiş", "cv_pdf": "Özgeçmiş (PDF)",
        "bulten_h": "Yeni analizleri e‑postayla alın.",
        "paylas": "Paylaş", "kopyala": "Linki kopyala", "kopyalandi": "Kopyalandı",
        "ilgili": "Bunları da okuyun", "yazar_acik": "Sigorta operasyonları, tedarikçi ve hizmet ağı yönetimi üzerine çalışıyor. Buradaki görüşler kişiseldir.",
        "dk": "dk okuma", "yazan": "Yazan", "diger_dil": "Read in English",
        "alt_acik": "Sigorta, otomotiv ve tedarik verileri üzerine bağımsız analizler. Görüşler kişiseldir ve çalıştığım kurumu temsil etmez.",
        "alt_site": "Site", "alt_takip": "Takip", "alt_dil": "Dil", "eposta": "E-posta", "rss": "RSS",
        "piyasa": "Piyasa", "piyasa_yukleniyor": "Canlı veri yükleniyor…",
        "piyasa_canli": "Canlı veri, son güncelleme {saat}",
        "piyasa_hata": "Canlı veri şu an alınamadı. Gösterilen değerler sitenin son derlemesine ait.",
        "kaynaklar": "Veri kaynakları", "adim": ["Nominal", "Enflasyon", "Reel"],
        "liste_acik": "Sigorta, otomotiv, tedarik ve liderlik üzerine bütün yazılar, en yenisi üstte.",
    },
    "en": {
        "atla": "Skip to content", "menu": "Menu", "m_analiz": "Analyses", "m_konu": "Topics", "m_veri": "Data",
        "analizler": "Analyses", "tum_analizler": "All analyses", "dizin": "All posts", "hepsi": "All",
        "bos": "No posts on this topic yet.", "son_yazilar": "Recent posts", "veri_yol": "/en/data/", "veri_tumu": "All sector data",
        "veri_ozet": "Monthly official releases and live market data. Details, method and sources are on the data page.",
        "endeks": "This month's figures", "endeks_alt": "Sources and method", "veriler": "Sector data",
        "veri_acik": "Monthly releases from Turkey's insurance and automotive associations, TurkStat inflation and live market data. Every figure carries its source and period.",
        "canli": "Live: fetched when the page opens", "aylik": "Monthly: from the official release, updated by hand",
        "konular": "Topics", "konu_acik": "Six fields, one vantage point: someone who runs supplier and service networks in the field.",
        "yazi_sayisi": "{n} posts", "son": "Latest", "hakkinda": "About",
        "linkedin": "LinkedIn profile", "cv_sayfa": "CV", "cv_pdf": "CV (PDF)",
        "bulten_h": "Get new analyses by email.",
        "paylas": "Share", "kopyala": "Copy link", "kopyalandi": "Copied",
        "ilgili": "Read next", "yazar_acik": "Works on insurance operations, supplier and service network management. Views here are his own.",
        "dk": "min read", "yazan": "By", "diger_dil": "Türkçe oku",
        "alt_acik": "Independent analyses of insurance, automotive and procurement data. Views are my own and do not represent my employer.",
        "alt_site": "Site", "alt_takip": "Follow", "alt_dil": "Language", "eposta": "Email", "rss": "RSS",
        "piyasa": "Markets", "piyasa_yukleniyor": "Loading live data…",
        "piyasa_canli": "Live data, last updated {saat}",
        "piyasa_hata": "Live data is unavailable right now. Values shown are from the site's last build.",
        "kaynaklar": "Data sources", "adim": ["Nominal", "Inflation", "Real"],
        "liste_acik": "Every post on insurance, automotive, procurement and leadership, newest first.",
    },
}


def _js_url():
    return f"/assets/site.js?v={CSS_V}"


# ---------------------------------------------------------------- Şablon parçaları

def bas(baslik, aciklama, url, gorsel, dil, karsi_url=None, tur="website", ek=""):
    alt_dil = ""
    if karsi_url:
        tr_u, en_u = (url, karsi_url) if dil == "tr" else (karsi_url, url)
        alt_dil = (f'<link rel="alternate" hreflang="tr" href="{tr_u}">\n'
                   f'<link rel="alternate" hreflang="en" href="{en_u}">\n'
                   f'<link rel="alternate" hreflang="x-default" href="{tr_u}">\n')
    on_yukle = "".join(f'<link rel="preload" href="/assets/fonts/{f}" as="font" type="font/woff2" crossorigin>\n'
                       for f in ("dm-serif-display-latin-400-normal.woff2", "schibsted-grotesk-latin-400-normal.woff2"))
    return f"""<!DOCTYPE html>
<html lang="{dil}" data-tema="acik">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(baslik)}</title>
<meta name="description" content="{e(aciklama)}">
<link rel="canonical" href="{url}">
{alt_dil}<meta property="og:type" content="{tur}">
<meta property="og:site_name" content="{YAZAR}">
<meta property="og:locale" content="{'tr_TR' if dil == 'tr' else 'en_US'}">
<meta property="og:title" content="{e(baslik)}">
<meta property="og:description" content="{e(aciklama)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{gorsel}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta name="twitter:card" content="summary_large_image">
<meta name="author" content="{YAZAR}">
<meta name="theme-color" content="#F2F3F0" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0B1528" media="(prefers-color-scheme: dark)">
<link rel="alternate" type="application/rss+xml" title="{YAZAR}" href="{L[dil]['feed']}">
<link rel="icon" href="/favicon.ico?v=3" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg?v=3">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/favicon-192.png?v=3">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v=3">
{on_yukle}<link rel="stylesheet" href="/assets/fonts.css?v={CSS_V}">
<link rel="stylesheet" href="/assets/style.css?v={CSS_V}">
<script>document.documentElement.classList.add("js");try{{var t=localStorage.getItem("tema");if(t)document.documentElement.dataset.tema=t}}catch(e){{}}</script>
{ek}<script defer src="{_js_url()}"></script>
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "{CF_ANALYTICS_TOKEN}"}}'></script>
</head>
<body>
<a class="skip" href="#icerik">{M[dil]['atla']}</a>
"""


def dil_secici(dil, yol, karsi_yol):
    t = L[dil]
    ceviri = "".join(
        f'<a href="{CEVIRI_HOST}{yol}?_x_tr_sl={dil}&amp;_x_tr_tl={kod}&amp;_x_tr_hl={kod}" rel="nofollow noopener" target="_blank" lang="{kod}">{ad}</a>'
        for kod, ad in DIGER_DILLER)
    tr_link = yol if dil == "tr" else karsi_yol
    en_link = yol if dil == "en" else karsi_yol
    return f"""<details class="dil-secici">
        <summary aria-label="{t['dil_menu']}">{GLOBE_SVG}<span>{dil.upper()}</span></summary>
        <div class="dil-liste">
          <a href="{tr_link}" hreflang="tr" lang="tr" class="{'secili' if dil == 'tr' else ''}">Türkçe</a>
          <a href="{en_link}" hreflang="en" lang="en" class="{'secili' if dil == 'en' else ''}">English</a>
          <div class="dil-ayrac">{t['diger_diller']}</div>
          {ceviri}
        </div>
      </details>"""


def ust(dil, yol, karsi_yol, aktif=""):
    t, m = L[dil], M[dil]
    liste = "/yazilar/" if dil == "tr" else "/en/posts/"

    def a(href, ad, k):
        return f'<a href="{href}"{" aria-current=\"page\"" if aktif == k else ""}>{ad}</a>'
    menu = (a(liste, m["m_analiz"], "analiz") + a(f'{t["ana"]}#konular', m["m_konu"], "konu")
            + a(m["veri_yol"], m["m_veri"], "veri") + a(t["hk"], t["menu_hakkimda"], "hk") + a(t["cv"], t["menu_cv"], "cv"))
    return f"""<header class="mast">
  <div class="wrap mast-in">
    <a href="{t['ana']}" class="wordmark">{YAZAR}</a>
    <nav class="nav" id="nav" aria-label="{m['menu']}">{menu}</nav>
    <div class="araclar">
      <button class="ikon-dugme" id="tema" type="button" aria-label="{t['tema']}" title="{t['tema']}">{AY_SVG}{GUNES_SVG}</button>
      {dil_secici(dil, yol, karsi_yol)}
      <button class="ikon-dugme burger" id="burger" type="button" aria-label="{m['menu']}" aria-expanded="false" aria-controls="nav">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 8h16M4 16h16"/></svg>
      </button>
    </div>
  </div>
</header>
"""


BULTEN_METIN = {
    "tr": {"baslik": "Yeni yazılardan haberdar ol",
           "aciklama": "Haftanın yeni yazıları pazartesi sabahı tek e-postada. Yeni yazı yoksa e-posta da yok; istediğin zaman tek tıkla ayrılabilirsin.",
           "yer": "E-posta adresin", "dugme": "Abone ol", "gonderiliyor": "Gönderiliyor…",
           "tamam": "Teşekkürler! Aboneliğini onaylaman için bir e-posta gönderdim; gelen kutunu (ve spam klasörünü) kontrol et.",
           "hata": "Bir sorun oldu, lütfen tekrar dene."},
    "en": {"baslik": "Get new posts by email",
           "aciklama": "One email on Monday morning with the week's new posts, in Turkish for now. No new posts, no email. Unsubscribe in one click any time.",
           "yer": "Your email address", "dugme": "Subscribe", "gonderiliyor": "Sending…",
           "tamam": "Thanks! I've sent you an email to confirm your subscription; please check your inbox (and spam folder).",
           "hata": "Something went wrong, please try again."},
}


def bulten_ayar():
    yol = os.path.join(ROOT, "veri", "bulten.yml")
    if not os.path.exists(yol):
        return {}
    return yaml.safe_load(open(yol, encoding="utf-8")) or {}


def bulten_kutusu(dil):
    ayar = bulten_ayar()
    kullanici = (ayar.get("buttondown_kullanici") or "").strip()
    if not kullanici or ayar.get("aktif") is False:
        return ""
    b = BULTEN_METIN[dil]
    adres = f"https://buttondown.com/api/emails/embed-subscribe/{up.quote(kullanici)}"
    return f"""<section class="bulten" id="abone" aria-labelledby="bulten-h">
  <div class="wrap bulten-grid">
    <h2 id="bulten-h">{M[dil]['bulten_h']}</h2>
    <div class="bulten-sag">
      <p>{b['aciklama']}</p>
      <form class="bulten-form" action="{adres}" method="post" target="_blank" data-tamam="{e(b['tamam'])}" data-hata="{e(b['hata'])}" data-gonderiliyor="{e(b['gonderiliyor'])}">
        <label class="gizli" for="bulten-eposta-{dil}">{b['yer']}</label>
        <input id="bulten-eposta-{dil}" type="email" name="email" placeholder="{b['yer']}" autocomplete="email" required>
        <input type="hidden" name="tag" value="{dil}">
        <input type="hidden" name="embed" value="1">
        <button type="submit">{b['dugme']}</button>
      </form>
      <p class="bulten-durum" role="status" aria-live="polite"></p>
    </div>
  </div>
</section>
"""


def alt(dil, yol="/", karsi_yol=None):
    t, m = L[dil], M[dil]
    liste = "/yazilar/" if dil == "tr" else "/en/posts/"
    karsi_yol = karsi_yol or L["en" if dil == "tr" else "tr"]["ana"]
    tr_link, en_link = (yol, karsi_yol) if dil == "tr" else (karsi_yol, yol)
    konu_linkleri = "".join(f'<li><a href="{konu_url(k, dil)}">{e(konu_ad(k, dil))}</a></li>' for k in KONULAR)
    return bulten_kutusu(dil) + f"""<footer class="alt">
  <div class="wrap">
    <div class="alt-grid">
      <div class="alt-marka"><a class="wordmark" href="{t['ana']}">{YAZAR}</a><p>{m['alt_acik']}</p></div>
      <div class="alt-kol"><h2>{m['alt_site']}</h2><ul>
        <li><a href="{liste}">{m['m_analiz']}</a></li><li><a href="{m['veri_yol']}">{m['m_veri']}</a></li>
        <li><a href="{t['hk']}">{t['menu_hakkimda']}</a></li><li><a href="{t['cv']}">{t['menu_cv']}</a></li></ul></div>
      <div class="alt-kol" style="grid-column:span 3"><h2>{m['konular']}</h2><ul>{konu_linkleri}</ul></div>
      <div class="alt-kol"><h2>{m['alt_takip']}</h2><ul>
        <li><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></li>
        <li><a href="&#109;&#97;&#105;&#108;&#116;&#111;&#58;{EPOSTA_KODLU}">{m['eposta']}</a></li>
        <li><a href="{t['feed']}">{m['rss']}</a></li><li><a href="#abone">{BULTEN_METIN[dil]['dugme']}</a></li></ul></div>
      <div class="alt-kol" style="grid-column:span 1"><h2>{m['alt_dil']}</h2><ul>
        <li><a href="{tr_link}" hreflang="tr" lang="tr">Türkçe</a></li><li><a href="{en_link}" hreflang="en" lang="en">English</a></li></ul></div>
    </div>
    <div class="alt-dip"><span>© {datetime.now().year} {YAZAR}</span><span>{EPOSTA_KODLU}</span></div>
  </div>
</footer>
"""


def sayfa_sonu():
    return "</body>\n</html>\n"


# ---------------------------------------------------------------- Ortak parçalar

def kat_html(y, dil, etiket="span"):
    k = y["kategori"]
    konu = next((x for x in KONULAR if x["id"] == KAT_KONU.get(k)), None)
    if etiket == "a" and konu:
        return f'<a class="kat k-{k}" href="{konu_url(konu, dil)}">{e(kategori_adi(k, dil))}</a>'
    return f'<span class="kat k-{k}">{e(kategori_adi(k, dil))}</span>'


def gorsel_html(y, yukle="lazy", oncelik=False):
    kapak = y.get("kapak", "")
    if kapak:
        fp = ' fetchpriority="high"' if oncelik else ""
        return f'<img src="{e(kapak)}" alt="" width="1600" height="900" loading="{yukle}" decoding="async"{fp}>'
    if y.get("rakam"):
        return f'<span class="rakam-gorsel"><b>{e(y["rakam"])}</b><span>{e(y.get("rakam_aciklama", ""))}</span></span>'
    return f'<img src="{e(y["oto_kapak"])}" alt="" width="1200" height="627" loading="{yukle}" decoding="async">'


def yazi_karti(y, dil, sinif="", ozet=True, yukle="lazy", oncelik=False, h="h3"):
    m = M[dil]
    oz = f'<p class="ozet">{e(y["ozet"])}</p>' if ozet else ""
    return (f'<article class="yazi-kart {sinif}"><a class="gorsel" href="{y["url"]}" tabindex="-1" aria-hidden="true">{gorsel_html(y, yukle, oncelik)}</a>'
            f'{kat_html(y, dil, "a")}<{h}><a href="{y["url"]}">{e(y["baslik"])}</a></{h}>{oz}'
            f'<div class="meta"><time datetime="{y["tarih"]}">{tarih_metni(y["tarih"], dil)}</time><span>{y["dakika"]} {m["dk"]}</span></div></article>')


def dizin_html(yazilar, dil, kimlik="dizin-liste", baslik=None, filtre=True):
    m = M[dil]
    satirlar = "".join(
        f'<li data-k="{yazi_konulari(y)}"><time datetime="{y["tarih"]}">{tarih_metni(y["tarih"], dil)}</time>'
        f'{kat_html(y, dil, "a")}<div><h4><a href="{y["url"]}">{e(y["baslik"])}</a></h4><p>{e(y["ozet"])}</p></div>'
        f'<span class="dk">{y["dakika"]} {m["dk"]}</span></li>' for y in yazilar)
    filtre_html = ""
    if filtre:
        var = [k for k in KONULAR if konu_yazilari(k, yazilar)]
        filtre_html = (f'<div class="filtre" data-filtre="{kimlik}" role="group" aria-label="{m["konular"]}" hidden>'
                       f'<button type="button" data-k="*" aria-pressed="true">{m["hepsi"]}</button>'
                       + "".join(f'<button type="button" data-k="{k["id"]}" aria-pressed="false">{e(konu_ad(k, dil))}</button>' for k in var)
                       + '</div>')
    bas_html = f'<div class="dizin-bas"><h3>{baslik or m["dizin"]}</h3>{filtre_html}</div>'
    return f'<div class="dizin">{bas_html}<ol id="{kimlik}">{satirlar}</ol><p class="bos" hidden>{m["bos"]}</p></div>'


# ---------------------------------------------------------------- Yazı sayfası

def govde_isle(govde):
    """Kaynak satırını ve tabloları ayrı bileşenlere dönüştürür."""
    govde = re.sub(r"<p>(<em>(?:Kaynak|Kaynaklar|Source|Sources)\s*:.*?)</p>", r'<p class="kaynakca">\1</p>', govde, flags=re.S)
    govde = re.sub(r"<table>(.*?)</table>", r'<div class="tablo" tabindex="0"><table>\1</table></div>', govde, flags=re.S)
    govde = govde.replace('<figure class="grafik">', '<figure class="grafik izle">')
    return govde


def yazi_sayfasi(y, ilgili, karsi):
    dil = y["dil"]
    t, m = L[dil], M[dil]
    url = f"{SITE}{y['url']}"
    karsi_yol = karsi["url"] if karsi else L["en" if dil == "tr" else "tr"]["ana"]
    kapak = y.get("kapak", "")
    gorsel = (kapak if kapak.startswith("http") else SITE + kapak) if kapak else SITE + y["oto_kapak"]
    kapak_html = (f'<figure class="yazi-kapak"><img src="{e(kapak)}" alt="" width="1600" height="900" fetchpriority="high" decoding="async"></figure>'
                  if kapak else "")
    govde = govde_isle(md_to_html(y["govde"], dil))
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": y["baslik"],
          "description": y["ozet"], "datePublished": y["tarih"], "dateModified": y["tarih"], "image": gorsel, "inLanguage": dil,
          "articleSection": kategori_adi(y["kategori"], dil), "wordCount": len(duz_metin(y["govde"]).split()),
          "author": {"@type": "Person", "name": YAZAR, "url": SITE + "/", "sameAs": [LINKEDIN]},
          "publisher": {"@type": "Person", "name": YAZAR, "url": SITE + "/"}, "mainEntityOfPage": url}
    konu = next((x for x in KONULAR if x["id"] == KAT_KONU.get(y["kategori"])), None)
    liste = "/yazilar/" if dil == "tr" else "/en/posts/"
    kirinti = [{"@type": "ListItem", "position": 1, "name": m["analizler"], "item": SITE + liste}]
    if konu:
        kirinti.append({"@type": "ListItem", "position": 2, "name": konu_ad(konu, dil), "item": SITE + konu_url(konu, dil)})
    kirinti.append({"@type": "ListItem", "position": len(kirinti) + 1, "name": y["baslik"], "item": url})
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": kirinti}
    ek = (f'<meta property="article:published_time" content="{y["tarih"]}">\n'
          f'<meta property="article:section" content="{e(kategori_adi(y["kategori"], dil))}">\n'
          f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
          f'<script type="application/ld+json">{json.dumps(ld_bc, ensure_ascii=False)}</script>\n')
    grafik = '<script defer src="/assets/chart.umd.min.js"></script>\n' if "data-grafik=" in govde else ""
    ek += grafik
    li = ""
    if y.get("linkedin"):
        li = (f'<div class="li-kutu"><p>{e(t["li_kutu"])}</p>'
              f'<a href="{e(y["linkedin"])}" target="_blank" rel="noopener">{LI_SVG}{e(t["li_gor"])}</a></div>')
    q = up.quote(url, safe="")
    qt = up.quote(y["baslik"] + " " + url, safe="")
    paylas = f"""<div class="paylas"><span>{m['paylas']}</span>
      <a href="https://www.linkedin.com/sharing/share-offsite/?url={q}" target="_blank" rel="noopener">{LI_SVG}LinkedIn</a>
      <a href="https://twitter.com/intent/tweet?text={qt}" target="_blank" rel="noopener">{X_SVG}X</a>
      <a href="https://wa.me/?text={qt}" target="_blank" rel="noopener">{WA_SVG}WhatsApp</a>
      <button type="button" class="kopyala" data-url="{e(url)}" data-ok="{e(m['kopyalandi'])}" data-etiket="{e(m['kopyala'])}">{LINK_SVG}<span>{e(m['kopyala'])}</span></button>
    </div>"""
    ilgili_html = ""
    if ilgili:
        ilgili_html = (f'<section class="ilgili" aria-labelledby="ilgili-h"><div class="wrap"><h2 id="ilgili-h">{m["ilgili"]}</h2><div class="ilgili-grid">'
                       + "".join(yazi_karti(x, dil, ozet=False) for x in ilgili) + '</div></div></section>')
    kirinti_html = f'<a href="{liste}">{m["analizler"]}</a>'
    if konu:
        kirinti_html += f'<span aria-hidden="true">/</span><a href="{konu_url(konu, dil)}">{e(konu_ad(konu, dil))}</a>'
    diger_dil = (f'<a href="{karsi["url"]}" hreflang="{"en" if dil == "tr" else "tr"}" lang="{"en" if dil == "tr" else "tr"}">{m["diger_dil"]}</a>'
                 if karsi else "")
    return (bas(f"{y['baslik']} | {YAZAR}", y["ozet"], url, gorsel, dil, SITE + karsi["url"] if karsi else None, "article", ek)
            + '<div class="ilerleme" aria-hidden="true"><span></span></div>\n'
            + ust(dil, y["url"], karsi_yol, "analiz") + f"""<main id="icerik">
  <article>
    <header class="yazi-bas"><div class="wrap"><div class="ic">
      <nav class="iz-yolu" aria-label="breadcrumb">{kirinti_html}</nav>
      {kat_html(y, dil, "a")}
      <h1>{e(y['baslik'])}</h1>
      <p class="spot">{e(y['ozet'])}</p>
      <div class="imza">
        <a class="yazar" href="{t['hk']}"><img src="/assets/mesut.jpg" alt="" width="36" height="36"><div>{YAZAR}<span>{e(t['rol'])}</span></div></a>
        <time datetime="{y['tarih']}">{tarih_metni(y['tarih'], dil)}</time>
        <span>{y['dakika']} {m['dk']}</span>
        {diger_dil}
      </div>
    </div></div></header>
    {kapak_html}
    <div class="metin">
{govde}
    </div>
    <footer class="yazi-son">
      {paylas}
      {li}
      <div class="yazar-kutu"><img src="/assets/mesut.jpg" alt="" width="72" height="72" loading="lazy">
        <div><h2>{YAZAR}</h2><p>{m['yazar_acik']}</p>
        <div class="linkler"><a href="{t['hk']}">{t['menu_hakkimda']}</a><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a><a href="#abone">{BULTEN_METIN[dil]['dugme']}</a></div></div>
      </div>
    </footer>
  </article>
  {ilgili_html}
</main>
""" + alt(dil, y["url"], karsi_yol) + sayfa_sonu())


def ilgili_bul(y, yazilar):
    digerleri = [x for x in yazilar if x["slug"] != y["slug"]]
    ayni = [x for x in digerleri if x["kategori"] == y["kategori"]
            or set(x.get("konular", [])) & set(y.get("konular", []))]
    return (ayni + [x for x in digerleri if x not in ayni])[:3]


# ---------------------------------------------------------------- Yazı listesi ve konu sayfaları

def liste_sayfasi(yazilar, dil, karsi_n):
    m = M[dil]
    yol = "/yazilar/" if dil == "tr" else "/en/posts/"
    karsi = "/en/posts/" if dil == "tr" else "/yazilar/"
    konu_nav = "".join(f'<a class="k-{k["id"]}" href="{konu_url(k, dil)}">{e(konu_ad(k, dil))}</a>' for k in KONULAR)
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": m["analizler"], "url": SITE + yol,
          "inLanguage": dil, "hasPart": [{"@type": "Article", "headline": y["baslik"], "url": SITE + y["url"]} for y in yazilar[:30]]}
    ek = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
    govde = f"""<main id="icerik">
  <header class="sayfa-bas"><div class="wrap">
    <h1>{m['analizler']}</h1>
    <p>{m['liste_acik']}</p>
    <nav class="konu-nav" aria-label="{m['konular']}">{konu_nav}</nav>
  </div></header>
  <div class="wrap" style="padding-bottom:clamp(48px,6vw,96px)">{dizin_html(yazilar, dil, baslik=m['yazi_sayisi'].format(n=len(yazilar)))}</div>
</main>
"""
    baslik = f"{m['analizler']} | {YAZAR}"
    return (bas(baslik, m["liste_acik"], SITE + yol, f"{SITE}/assets/{'og-en' if dil == 'en' else 'og'}.png?v=6", dil,
                SITE + karsi if karsi_n else None, ek=ek)
            + ust(dil, yol, karsi, "analiz") + govde + alt(dil, yol, karsi) + sayfa_sonu())


def konu_sayfasi(k, yazilar, dil):
    m = M[dil]
    yol = konu_url(k, dil)
    karsi = konu_url(k, "en" if dil == "tr" else "tr")
    ky = konu_yazilari(k, yazilar)
    konu_nav = "".join(f'<a class="k-{x["id"]}" href="{konu_url(x, dil)}"{" aria-current=\"page\"" if x is k else ""}>{e(konu_ad(x, dil))}</a>' for x in KONULAR)
    icerik = dizin_html(ky, dil, baslik=m['yazi_sayisi'].format(n=len(ky)), filtre=False) if ky else f'<p class="bos">{m["bos"]}</p>'
    govde = f"""<main id="icerik">
  <header class="sayfa-bas k-{k['id']}"><div class="wrap">
    {motif(k['id'])}
    <h1>{e(konu_ad(k, dil))}</h1>
    <p>{e(k['acik_' + dil])}</p>
    <nav class="konu-nav" aria-label="{m['konular']}">{konu_nav}</nav>
  </div></header>
  <div class="wrap" style="padding-bottom:clamp(48px,6vw,96px)">{icerik}</div>
</main>
"""
    baslik = f"{konu_ad(k, dil)} | {YAZAR}"
    return (bas(baslik, k["acik_" + dil], SITE + yol, f"{SITE}/assets/{'og-en' if dil == 'en' else 'og'}.png?v=6", dil, SITE + karsi)
            + ust(dil, yol, karsi, "konu") + govde + alt(dil, yol, karsi) + sayfa_sonu())


# ---------------------------------------------------------------- Özgeçmiş

def cv_sayfasi(cv, dil, yazilar):
    s = "_" + dil
    t, m = L[dil], M[dil]
    tr = dil == "tr"

    def T(a, b):
        return a if tr else b
    deneyim = "".join(
        f"""<div class="is"><div class="is-ust"><div><strong>{e(d['rol' + s])}</strong><span>{e(d['sirket'])}</span></div>
        <div class="is-tarih">{e(d['tarih' + s])}</div></div><ul>{''.join(f'<li>{e(x)}</li>' for x in d.get('maddeler' + s, []))}</ul></div>"""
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
        yazi_bolumu = (f'<section id="writing" class="blok yazdir-gizle"><h2>{T("Son yazılar", "Latest posts")}</h2>'
                       + dizin_html(yazilar[:4], dil, kimlik="cv-yazilar", baslik=T("Analizler", "Analyses"), filtre=False) + '</section>')
    govde = f"""<main id="icerik">
  <header class="sayfa-bas"><div class="wrap"><h1>{YAZAR}</h1><p>{e(cv['unvan' + s])}</p></div></header>
  <div class="wrap profil">
    <aside class="profil-yan">
      <img src="/assets/mesut.jpg" alt="{YAZAR}" width="260" height="325">
      <div class="linkler yazdir-gizle">
        <a class="dugme" href="{pdf}" download>{T('PDF olarak indir', 'Download CV (PDF)')}</a>
        <a class="baglanti" href="{e(cv['linkedin'])}" target="_blank" rel="noopener">LinkedIn</a>
        <span class="uyari">{e(cv['konum' + s])}</span>
      </div>
    </aside>
    <div class="profil-ana">
      <section id="about" class="blok"><h2>{T('Özet', 'Summary')}</h2><p>{e(cv['ozet' + s])}</p></section>
      <section id="experience" class="blok"><h2>{T('Deneyim', 'Experience')}</h2>{deneyim}</section>
      <section class="blok"><h2>{T('Eğitim', 'Education')}</h2>{egitim}</section>
      <section class="blok"><h2>{T('Yetkinlikler', 'Skills')}</h2><div class="etiketler">{chips}</div></section>
      <section class="blok iki"><div><h2 style="font-size:var(--t-s);font-weight:600;color:var(--ink-2);margin-bottom:12px">{T('Sertifikalar', 'Certifications')}</h2><p>{sert}</p></div>
        <div><h2 style="font-size:var(--t-s);font-weight:600;color:var(--ink-2);margin-bottom:12px">{T('Diller', 'Languages')}</h2><p>{diller}</p></div></section>
      {yazi_bolumu}
    </div>
  </div>
</main>
"""
    baslik = T(f"Özgeçmiş | {YAZAR}", f"CV | {YAZAR}")
    karsi = L["en" if tr else "tr"]["cv"]
    ld = {"@context": "https://schema.org", "@type": "ProfilePage", "url": SITE + t["cv"],
          "mainEntity": {"@type": "Person", "name": YAZAR, "jobTitle": cv.get("unvan" + s, ""), "sameAs": [LINKEDIN],
                         "image": SITE + "/assets/mesut.jpg"}}
    ek = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
    return (bas(baslik, cv.get("ozet" + s, ""), SITE + t["cv"], f"{SITE}/assets/{'og-en' if dil == 'en' else 'og'}.png?v=6", dil, SITE + karsi, "profile", ek)
            + ust(dil, t["cv"], karsi, "cv") + govde + alt(dil, t["cv"], karsi) + sayfa_sonu())


def hakkimda_sayfasi(hk, dil, yazilar):
    s = "_" + dil
    t, m = L[dil], M[dil]
    tr = dil == "tr"

    def T(a, b):
        return a if tr else b

    def liste(k):
        return '<ul class="duz-liste">' + "".join(f"<li>{e(x)}</li>" for x in hk.get(k + s, [])) + "</ul>"
    renkler = ["k-servis-agi", "k-sigorta", "k-tedarik"]
    isler = "".join(f'<div class="{renkler[i % 3]}"><strong>{e(x["baslik" + s])}</strong><span>{e(x["metin" + s])}</span></div>'
                    for i, x in enumerate(hk.get("isler", [])))
    yazi_bolumu = ""
    if yazilar:
        yazi_bolumu = (f'<section class="blok"><h2>{T("Burada ne yazıyorum?", "What I write about")}</h2><p>{e(t["lead"])}</p>'
                       + dizin_html(yazilar[:3], dil, kimlik="hk-yazilar", baslik=T("Son yazılar", "Latest posts"), filtre=False)
                       + f'<p style="margin-top:20px"><a class="baglanti" href="{"/yazilar/" if tr else "/en/posts/"}">{m["tum_analizler"]}</a></p></section>')
    govde = f"""<main id="icerik">
  <header class="sayfa-bas"><div class="wrap"><h1>{T("Hakkımda", "About me")}</h1><p>{YAZAR}. {e(t['rol'])}</p></div></header>
  <div class="wrap profil">
    <aside class="profil-yan">
      <img src="/assets/mesut.jpg" alt="{YAZAR}" width="260" height="325">
      <div class="linkler"><a class="dugme" href="{LINKEDIN}" target="_blank" rel="noopener">{LI_SVG}LinkedIn</a>
        <a class="baglanti" href="{t['cv']}">{t['cv_gor']}</a></div>
    </aside>
    <div class="profil-ana">
      <section class="blok"><h2>{T("Kısaca", "In short")}</h2><p>{e(hk["giris" + s])}</p></section>
      <section class="blok"><h2>{T("Ne yapıyorum?", "What I do")}</h2><div class="isler">{isler}</div></section>
      <section class="blok"><h2>{T("Öne çıkanlar", "Highlights")}</h2>{liste("one_cikanlar")}</section>
      <section class="blok iki"><div><h2 style="font-size:var(--t-s);font-weight:600;color:var(--ink-2);margin-bottom:12px">{T("Uluslararası çalışma", "International work")}</h2>{liste("uluslararasi")}</div>
        <div><h2 style="font-size:var(--t-s);font-weight:600;color:var(--ink-2);margin-bottom:12px">{T("Eğitim ve gelişim", "Education & development")}</h2>{liste("gelisim")}</div></section>
      {yazi_bolumu}
      <section class="blok"><h2>{T("İletişim", "Get in touch")}</h2><p>{e(hk["iletisim" + s])}</p>
        <p class="uyari">{T("Bu sitedeki görüşler kişiseldir ve Allianz'ı temsil etmez.", "Views on this site are my own and do not represent Allianz.")}</p></section>
    </div>
  </div>
</main>
"""
    baslik = T(f"Hakkımda | {YAZAR}", f"About | {YAZAR}")
    karsi = L["en" if tr else "tr"]["hk"]
    return (bas(baslik, hk.get("giris" + s, "").strip(), SITE + t["hk"], f"{SITE}/assets/{'og-en' if dil == 'en' else 'og'}.png?v=6", dil, SITE + karsi, "profile")
            + ust(dil, t["hk"], karsi, "hk") + govde + alt(dil, t["hk"], karsi) + sayfa_sonu())


# ---------------------------------------------------------------- Ana sayfa: veri

def yml(dosya):
    yol = os.path.join(ROOT, "veri", dosya)
    if not os.path.exists(yol):
        return {}
    return yaml.safe_load(open(yol, encoding="utf-8")) or {}


def al(d, k, dil):
    v = d.get(k + "_en") if dil == "en" else None
    return str(v if v not in (None, "") else d.get(k, "") or "")


def veri_al(d, k, dil):
    """al() ile aynı; ayrıca yüzde ve eksi yazımını tek biçime getirir: tr '+27,83%' -> '+%27,83', '-29' -> '\u221229'."""
    s = al(d, k, dil)
    if dil == "tr":
        s = re.sub(r"(?<![\d%.,])(\d[\d.,]*)\s?%", r"%\1", s)
    return re.sub(r"(?<![\w%])-(?=%?\d)", "\u2212", s)


def sayi_en(s):
    """'+27.83%' -> 27.83, 'TRY 1.22 trn' -> 1.22, '977,818' -> 977818 (İngilizce biçimli alanlardan)."""
    m_ = re.search(r"([-+\u2212]?)\s*(\d[\d,]*(?:\.\d+)?)", str(s or ""))
    if not m_:
        return None
    v = float(m_.group(2).replace(",", ""))
    return -v if m_.group(1) in ("-", "\u2212") else v


def sayi_tr(s):
    m_ = re.search(r"([-+\u2212]?)\s*%?\s*(\d[\d.]*(?:,\d+)?)", str(s or ""))
    if not m_:
        return None
    v = float(m_.group(2).replace(".", "").replace(",", "."))
    return -v if m_.group(1) in ("-", "\u2212") else v


def bicim(v, dil, ond=1, yuzde=True, isaret=True):
    s = f"{abs(v):,.{ond}f}"
    if dil == "tr":
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    on = ("+" if v > 0 else "\u2212" if v < 0 else "") if isaret else ("\u2212" if v < 0 else "")
    if not yuzde:
        return on + s
    return f"{on}%{s}" if dil == "tr" else f"{on}{s}%"


def veri_topla(dil):
    """Ana sayfa veri bölümü için kartları ve türetilmiş rakamları toplar. Eksik veri olursa ilgili parça atlanır."""
    sig, oto, pia = yml("rakamlar.yml"), yml("otomotiv.yml"), yml("piyasa.yml")
    d = {"sig": sig, "oto": oto}
    for kart in sig.get("kartlar") or []:
        b = str(kart.get("baslik_en", "")).lower()
        if "growth" in b:
            d["sig_buyume_nonlife" if "non" in b else "sig_buyume"] = kart
        elif "gwp" in b or "premium" in b:
            d["sig_tutar_nonlife" if "non" in b else "sig_tutar"] = kart
    okart = oto.get("kartlar") or []
    for kart in okart:
        b = str(kart.get("baslik_en", "")).lower()
        if "electrif" in b:
            d["oto_elektrik"] = kart
        elif "jan" in b:
            d["oto_ytd"] = kart
        elif "sales" in b and "oto_ay" not in d:
            d["oto_ay"] = kart
    enf = pia.get("enflasyon") or {}
    d["enf"] = enf
    n = sayi_en(d.get("sig_buyume", {}).get("deger_en"))
    c = sayi_tr(enf.get("yillik"))
    if n is not None and c is not None:
        d["nominal"], d["tufe"] = n, c
        d["nominal_ond"] = len((re.search(r"\.(\d+)", str(d["sig_buyume"].get("deger_en"))) or [0, ""])[1])  # kaynaktaki basamak sayısı
        d["reel"] = ((1 + n / 100) / (1 + c / 100) - 1) * 100
    tt, tn = sayi_en(d.get("sig_tutar", {}).get("deger_en")), sayi_en(d.get("sig_tutar_nonlife", {}).get("deger_en"))
    if tt and tn and 0 < tn < tt:
        d["nonlife_pay"] = tn / tt * 100
    es = sayi_en(d.get("oto_elektrik", {}).get("deger_en"))
    if es is not None and 0 <= es <= 100:
        d["elektrik_pay"] = es
    return d


def hero_endeks(d, dil):
    m = M[dil]
    tr = dil == "tr"
    satirlar = []
    if d.get("sig_buyume"):
        k = d["sig_buyume"]
        satirlar.append((veri_al(k, "baslik", dil), veri_al(k, "deger", dil), f'{veri_al(k, "aciklama", dil)}, TSB'))
    if d.get("enf", {}).get("yillik"):
        enf = d["enf"]
        v = str(enf["yillik"])
        satirlar.append(("Yıllık enflasyon (TÜFE)" if tr else "Annual inflation (CPI)",
                         f"%{v}" if tr else v.replace(",", ".") + "%",
                         f'{enf.get("donem" if tr else "donem_en") or enf.get("donem", "")}, {"TÜİK" if tr else "TurkStat"}'))
    if d.get("oto_ay"):
        k = d["oto_ay"]
        satirlar.append(((("Otomobil ve hafif ticari, " if tr else "Car and LCV, ") + (veri_al(k, "baslik", dil).lower() if tr else veri_al(k, "baslik", dil))),
                         veri_al(k, "deger", dil), f'{veri_al(k, "aciklama", dil)}, ODMD'))
    if not satirlar:
        return ""
    html_ = "".join(
        f'<div class="satir"><dt>{e(a)}</dt><dd class="num{" eksi" if v.strip().startswith(("-", "\u2212")) else ""}">{e(v)}</dd><dd class="not">{e(n)}</dd></div>'
        for a, v, n in satirlar)
    return (f'<aside class="endeks" aria-labelledby="endeks-h"><h2 id="endeks-h">{m["endeks"]}</h2><dl>{html_}</dl>'
            f'<p class="endeks-alt"><a href="{m["veri_yol"]}">{m["endeks_alt"]}</a></p></aside>')


def deflator_html(d, dil, kisa=False):
    """Reel büyüme hikâyesi. kisa=True ana sayfadaki kaydırmasız özet: yalnızca sonuç ve grafik."""
    if "reel" not in d:
        return ""
    tr, m = dil == "tr", M[dil]
    n, c, r = d["nominal"], d["tufe"], d["reel"]
    no = d["nominal_ond"]
    k = d["sig_buyume"]
    donem_sig = veri_al(k, "aciklama", dil)
    enf = d["enf"]
    donem_enf = enf.get("donem" if tr else "donem_en") or enf.get("donem", "")
    tutar = veri_al(d["sig_tutar"], "deger", dil) if d.get("sig_tutar") else ""
    alt_, ust_ = min(0.0, r, n, c) - 6, max(n, c, 0) * 1.55 + 2
    olc = lambda v: (v - alt_) / (ust_ - alt_) * 100  # noqa: E731
    sifir = olc(0)

    def cubuk(sinif, ad, kucuk, v):
        sol, gen = (olc(min(0, v)), abs(olc(v) - sifir))
        neg = " negatif" if v < 0 else ""
        return (f'<div class="cubuk {sinif}{neg}"><div class="cubuk-ad">{ad}<small>{kucuk}</small></div>'
                f'<div class="iz" style="--sifir:{sifir:.2f}%;--sol:{sol:.2f}%;--gen:{gen:.2f}%"><span class="dolgu"></span>'
                f'<span class="deger num">{bicim(v, dil, {"c-nom": no, "c-enf": 2}.get(sinif, 1), isaret=sinif != "c-enf")}</span></div></div>')
    geride = r < 0  # metin veriye göre değişir; prim verisi poliçe adedi hakkında bir şey söylemez
    if tr:
        adim = [
            ("Sigorta sektörü büyüyor gibi görünüyor." if geride else "Sigorta primleri büyüyor.",
             f"Türkiye'de sigorta prim üretimi {e(donem_sig.split(',')[0])} döneminde <strong>{e(tutar)}</strong> oldu. Bir yıl öncesine göre artış <strong>{bicim(n, dil, no)}</strong>."),
            ("Ama enflasyon daha yüksek." if geride else "Bunun bir kısmı enflasyon.",
             f"Yıllık enflasyon <strong>{bicim(c, dil, 2, isaret=False)}</strong> ({e(donem_enf)}, TÜİK). "
             + ("Prim büyümesi enflasyonun gerisinde kaldı." if geride else "Prim büyümesi enflasyonun üzerinde.")),
            ("Enflasyondan arındırınca büyüme kayboluyor." if geride else "Enflasyondan arındırınca kalan büyüme.",
             f"Reel değişim yaklaşık <strong>{bicim(r, dil, 1)}</strong>. Bence fark artık hasar ve tedarik tarafında yaratılacak."),
        ]
        formul = (f"Hesap: (1 + {bicim(n, dil, no, False, False)} / 100) ÷ (1 + {bicim(c, dil, 2, False, False)} / 100) − 1. "
                  f"Kaba bir yaklaşımdır: prim büyümesi {e(donem_sig.split(',')[0])} kümülatif, enflasyon {e(donem_enf)} yıllık; dönemler birebir örtüşmez. Prim verisi poliçe adedini göstermez.")
        adlar = [("Nominal prim büyümesi", f"TSB, {donem_sig.split(',')[0]}"), ("Yıllık enflasyon", f"TÜİK, {donem_enf}"), ("Reel büyüme", "Hesaplanan, yaklaşık")]
    else:
        adim = [
            ("The insurance sector looks like it is growing." if geride else "Insurance premiums are growing.",
             f"Gross written premiums in Turkey reached <strong>{e(tutar)}</strong> in {e(donem_sig.split(',')[0])}. That is <strong>{bicim(n, dil, no)}</strong> on a year earlier."),
            ("But inflation is higher." if geride else "Part of that is inflation.",
             f"Annual inflation was <strong>{bicim(c, dil, 2, isaret=False)}</strong> ({e(donem_enf)}, TurkStat). "
             + ("Premium growth lagged behind inflation." if geride else "Premium growth outpaced inflation.")),
            ("Adjust for inflation and the growth disappears." if geride else "What is left after inflation.",
             f"Real change is roughly <strong>{bicim(r, dil, 1)}</strong>. In my view, the difference now has to be made in claims and procurement."),
        ]
        formul = (f"Method: (1 + {bicim(n, dil, no, False, False)} / 100) ÷ (1 + {bicim(c, dil, 2, False, False)} / 100) − 1. "
                  f"A rough approximation: premium growth is cumulative for {e(donem_sig.split(',')[0])}, inflation is the {e(donem_enf)} annual rate, so the periods do not match exactly. Premium data does not show the number of policies.")
        adlar = [("Nominal premium growth", f"TSB, {donem_sig.split(',')[0]}"), ("Annual inflation", f"TurkStat, {donem_enf}"), ("Real growth", "Derived, approximate")]
    adim_html = "".join(
        f'<div class="adim" data-adim="{i}"><h3>{h}</h3><p>{p}</p>{f"<p class=formul>{formul}</p>" if i == 2 else ""}</div>'
        for i, (h, p) in enumerate(adim))
    cubuklar = (cubuk("c-nom", adlar[0][0], adlar[0][1], n) + cubuk("c-enf", adlar[1][0], adlar[1][1], c)
                + cubuk("c-reel", adlar[2][0], adlar[2][1], r))
    dugmeler = "".join(f'<button type="button" data-adim="{i}" aria-pressed="{"true" if i == 0 else "false"}" hidden>{a}</button>'
                       for i, a in enumerate(m["adim"]))
    if kisa:
        h, p = adim[2]
        adim_html = (f'<div class="ozet-metin"><h3>{h}</h3><p>{adim[0][1]} {adim[1][1]}</p><p>{p}</p>'
                     f'<p><a class="baglanti" href="{m["veri_yol"]}">{m["veri_tumu"]}</a></p></div>')
        dugmeler = ""
    dugme_html = f'<div class="adim-dugmeler" role="group" aria-label="{"Adımlar" if tr else "Steps"}">{dugmeler}</div>' if dugmeler else ""
    kaynak = veri_al(d["sig"], "kaynak", dil)
    return f"""<div class="hikaye{' kisa' if kisa else ''}">
      <div class="adimlar">{adim_html}</div>
      <figure class="grafik-sahne" aria-label="{'Nominal ve reel prim büyümesi' if tr else 'Nominal and real premium growth'}">
        <div class="grafik-yapis">
          <div class="cubuklar">{cubuklar}</div>
          <figcaption class="grafik-alt">{e(kaynak)}; {'TÜİK' if tr else 'TurkStat'}. {'Reel büyüme bu sitede hesaplanmıştır.' if tr else 'Real growth is calculated on this site.'}</figcaption>
          {dugme_html}
        </div>
      </figure>
    </div>"""


def paneller_html(d, dil):
    tr = dil == "tr"
    paneller = ""
    if d.get("oto_ytd") or d.get("oto_elektrik"):
        es = d.get("elektrik_pay")
        waffle = ""
        if es is not None:
            dolu = round(es)
            waffle = ('<div class="waffle izle" role="img" aria-label="'
                      + e(f"{bicim(es, dil, 1, isaret=False)} " + ("elektrifiye" if tr else "electrified")) + '">'
                      + "".join(f'<i class="{"d" if i < dolu else ""}" style="--i:{i}"></i>' for i in range(100)) + "</div>")
        olcu = ""
        for kk in ("oto_elektrik", "oto_ytd", "oto_ay"):
            if d.get(kk):
                k = d[kk]
                v = veri_al(k, "deger", dil)
                eksi = " eksi" if v.strip().startswith(("-", "\u2212")) else ""
                olcu += f'<div><b class="num{eksi}">{e(v)}</b><span>{e(veri_al(k, "baslik", dil))}, {e(veri_al(k, "aciklama", dil))}</span></div>'
        baslik = "Pazar küçülüyor, karışım değişiyor." if tr else "The market shrinks, the mix changes."
        acik = ("Satılan araç sayısı düşerken her iki yeni otomobilden biri hibrit ya da elektrikli. Her kare, satılan 100 otomobilden birini gösterir."
                if tr else "Unit sales are falling while one in two new cars is hybrid or electric. Each square is one in every 100 cars sold.")
        paneller += (f'<div class="panel"><h3>{baslik}</h3><p>{acik}</p><div class="panel-ic">{waffle}<div class="olcu">{olcu}</div></div>'
                     f'<p class="panel-kaynak">{e(veri_al(d["oto"], "kaynak", dil))}. <a href="https://www.odmd.org.tr/" target="_blank" rel="noopener">odmd.org.tr</a></p></div>')
    if d.get("nonlife_pay") is not None:
        p = d["nonlife_pay"]
        tn, tt = d["sig_tutar_nonlife"], d["sig_tutar"]
        bn, bt = d.get("sig_buyume_nonlife"), d.get("sig_buyume")
        baslik = "Primin büyük kısmı hayat dışı branşlardan." if tr else "Most premium comes from non-life lines."
        acik = (f"Toplam {e(veri_al(tt, 'deger', dil))} prim üretiminin {e(veri_al(tn, 'deger', dil))} kadarı hayat dışı branşlardan. Hayat dışı payı yaklaşık {bicim(p, dil, 0, isaret=False)}."
                if tr else f"Of {e(veri_al(tt, 'deger', dil))} in total premiums, {e(veri_al(tn, 'deger', dil))} comes from non-life lines, a share of about {bicim(p, dil, 0, isaret=False)}.")
        buy = ""
        if bn and bt:
            buy = (f'<div class="olcu" style="margin-top:28px;grid-template-columns:1fr 1fr">'
                   f'<div><b class="num">{e(veri_al(bt, "deger", dil))}</b><span>{e(veri_al(bt, "baslik", dil))}</span></div>'
                   f'<div><b class="num">{e(veri_al(bn, "deger", dil))}</b><span>{e(veri_al(bn, "baslik", dil))}</span></div></div>')
        paneller += (f'<div class="panel"><h3>{baslik}</h3><p>{acik}</p>'
                     f'<div class="yigin izle"><div class="yigin-cubuk" role="img" aria-label="{bicim(p, dil, 0, isaret=False)}"><span class="a" style="width:{p:.1f}%"></span></div>'
                     f'<div class="yigin-etiket"><span><b class="num">{e(veri_al(tn, "deger", dil))}</b>{"Hayat dışı" if tr else "Non-life"}</span>'
                     f'<span style="text-align:right"><b class="num">{bicim(100 - p, dil, 0, isaret=False)}</b>{"Hayat (kalan)" if tr else "Life (remainder)"}</span></div></div>'
                     f'{buy}<p class="panel-kaynak">{e(veri_al(d["sig"], "kaynak", dil))}, {e(veri_al(tt, "aciklama", dil))}. '
                     f'{"Pay hesaplanmıştır." if tr else "Share is calculated."} <a href="https://www.tsb.org.tr/" target="_blank" rel="noopener">tsb.org.tr</a></p></div>')
    return f'<div class="paneller">{paneller}</div>' if paneller else ""


PIYASA_API = "https://finans.truncgil.com/v4/today.json"


def piyasa_html(dil):
    """Piyasa şeridi: kurlar, altın ve BIST sayfa açılınca canlı; enflasyon veri/piyasa.yml (aylık)."""
    m = M[dil]
    enf = yml("piyasa.yml").get("enflasyon") or {}
    tr = dil == "tr"
    anlik = {}
    try:  # derleme anındaki değerler; sayfa açılınca JS canlı değerle günceller
        import urllib.request
        with urllib.request.urlopen(PIYASA_API, timeout=8) as r:
            anlik = json.loads(r.read().decode("utf-8"))
    except Exception:
        anlik = {}

    def sayi(v, ond):
        if v in (None, ""):
            return "—"
        s = f"{float(v):,.{ond}f}"
        return s.replace(",", "X").replace(".", ",").replace("X", ".") if tr else s

    def degisim(c):
        if c in (None, ""):
            return '<span class="pd"></span>'
        c = float(c)
        yon = "up" if c > 0 else ("down" if c < 0 else "")
        return f'<span class="pd {yon}">{bicim(c, dil, 2)}</span>'
    kalemler = [("USD", "Dolar / TL", "USD/TRY", 4), ("EUR", "Euro / TL", "EUR/TRY", 4),
                ("GRA", "Gram altın, TL", "Gold (g, TRY)", 2), ("XU100", "BIST 100", "BIST 100", 0)]
    h = ""
    for k, ad_tr, ad_en, ond in kalemler:
        x = anlik.get(k) or {}
        h += (f'<div class="pk" data-k="{k}" data-o="{ond}"><div class="pa"><span class="rozet" aria-hidden="true"></span>{ad_tr if tr else ad_en}</div>'
              f'<div class="pv"><b class="num">{sayi(x.get("Selling"), ond)}</b>{degisim(x.get("Change"))}</div></div>')
    if enf:
        donem = enf.get("donem" if tr else "donem_en") or enf.get("donem", "")
        for ad_tr, ad_en, kk in (("Enflasyon, aylık", "CPI, monthly", "aylik"), ("Enflasyon, yıllık", "CPI, annual", "yillik")):
            v = str(enf.get(kk, ""))
            deger = f"%{v}" if tr else v.replace(",", ".") + "%"
            h += (f'<div class="pk"><div class="pa"><span class="rozet aylik" aria-hidden="true"></span>{ad_tr if tr else ad_en}</div>'
                  f'<div class="pv"><b class="num">{e(deger)}</b><span class="pd">{e(donem)}, {"TÜİK" if tr else "TurkStat"}</span></div></div>')
    return (f'<div class="piyasa" aria-labelledby="piyasa-h"><div class="piyasa-bas"><h3 id="piyasa-h">{m["piyasa"]}</h3>'
            f'<span class="piyasa-durum" role="status" data-metin="{e(m["piyasa_canli"])}" data-hata="{e(m["piyasa_hata"])}">{m["piyasa_yukleniyor"]}</span></div>'
            f'<div class="serit" data-canli="{PIYASA_API}">{h}</div></div>')


def kaynaklar_html(dil):
    ks = yml("kaynaklar.yml") or []
    if not isinstance(ks, list) or not ks:
        return ""
    linkler = "".join(
        f'<a href="{e(k["url"])}" target="_blank" rel="noopener">{e(k["ad"])} <span>{e(k.get("aciklama_en" if dil == "en" else "aciklama", ""))}</span></a>'
        for k in ks)
    return f'<div class="kaynaklar"><span>{M[dil]["kaynaklar"]}:</span>{linkler}</div>'


# ---------------------------------------------------------------- Aylık karne

AYLAR = {"tr": "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split(),
         "en": "January February March April May June July August September October November December".split()}


def karne_oku():
    """veri/karne.yml'deki son 12 ay, eskiden yeniye. Boş ya da okunamayan alan None olur ve boş gösterilir."""
    aylar = []
    for k in yml("karne.yml").get("aylar") or []:
        m_ = re.fullmatch(r"(\d{4})-(\d{1,2})", str(k.get("ay", "")).strip())
        if not m_ or not 1 <= int(m_.group(2)) <= 12:
            print(f"Uyarı: karne.yml içinde ay okunamadı: {k.get('ay')!r}")
            continue
        x = {"yil": int(m_.group(1)), "ay": int(m_.group(2))}
        for a in ("prim_toplam", "prim_artis", "tufe_aylik", "tufe_yillik", "arac", "arac_gecen_yil", "hibrit", "elektrikli"):
            v = k.get(a)
            x[a] = float(v) if isinstance(v, (int, float)) else sayi_tr(v)
        x["reel"] = (((1 + x["prim_artis"] / 100) / (1 + x["tufe_yillik"] / 100) - 1) * 100
                     if None not in (x["prim_artis"], x["tufe_yillik"]) else None)
        x["elektrifiye"] = x["hibrit"] + x["elektrikli"] if None not in (x["hibrit"], x["elektrikli"]) else None
        x["arac_degisim"] = (x["arac"] / x["arac_gecen_yil"] - 1) * 100 if x["arac"] and x["arac_gecen_yil"] else None
        aylar.append(x)
    return sorted(aylar, key=lambda x: (x["yil"], x["ay"]))[-12:]


def karne_html(dil):
    aylar = karne_oku()
    if len(aylar) < 2:
        return ""
    tr = dil == "tr"
    GEN, YUK, SOL, UST, ALT = 380, 210, 46, 14, 24  # çizim alanı; ekranda yaklaşık bire bir görünür
    adim = (GEN - SOL) / len(aylar)
    yuzde = lambda v, ond=1, isaret=False: "—" if v is None else bicim(v, dil, ond, isaret=isaret)  # noqa: E731
    adet = lambda v: "—" if v is None else bicim(v, dil, 0, yuzde=False, isaret=False)  # noqa: E731
    ay_ad = lambda x: f'{AYLAR[dil][x["ay"] - 1]} {x["yil"]}'  # noqa: E731
    orta = lambda i: SOL + adim * (i + .5)  # noqa: E731

    def grafik(baslik, acik, lejant, isaretler, ust_deger, alt_deger, cizgiler, cizgi_yaz, okuma, kaynak):
        y = lambda v: UST + (ust_deger - v) / (ust_deger - alt_deger) * (YUK - UST - ALT)  # noqa: E731
        s = "".join(f'<path class="kg" d="M{SOL} {y(v):.1f}H{GEN}"/><text class="kt" x="{SOL - 6}" y="{y(v) + 4:.1f}" text-anchor="end">{cizgi_yaz(v)}</text>'
                    for v in cizgiler)
        s += isaretler(y)
        for i, x in enumerate(aylar):
            s += f'<text class="kt" x="{orta(i):.1f}" y="{YUK - 6}" text-anchor="middle">{AYLAR[dil][x["ay"] - 1][:3 if len(aylar) < 12 or not tr else 1]}</text>'
            s += (f'<rect class="kh" x="{SOL + adim * i:.1f}" y="0" width="{adim:.1f}" height="{YUK}" data-ay="{e(ay_ad(x))}" data-oku="{e(okuma(x))}"/>')
        son = next((x for x in reversed(aylar) if "—" not in okuma(x)), aylar[-1])
        lej = "".join(f'<span class="{c}">{e(t_)}</span>' for c, t_ in lejant)
        return (f'<figure class="karne-g"><h4>{e(baslik)}</h4><p>{e(acik)}</p><div class="karne-lej">{lej}</div>'
                f'<div class="karne-oku" data-ay="{e(ay_ad(son))}" data-oku="{e(okuma(son))}"><b>{e(ay_ad(son))}</b><span>{e(okuma(son))}</span></div>'
                f'<svg viewBox="0 0 {GEN} {YUK}" role="img" aria-label="{e(baslik)}. {e(ay_ad(son))}: {e(okuma(son))}">{s}</svg>'
                f'<figcaption>{e(kaynak)}</figcaption></figure>')

    def cizgi(alan, sinif, y):
        parcalar, p = [], []
        for i, x in enumerate(aylar + [{alan: None}]):
            if x[alan] is None:
                if p:
                    parcalar.append(p)
                p = []
            else:
                p.append((orta(i), y(x[alan])))
        s = "".join(f'<path class="kc {sinif}" d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in q) + '"/>' for q in parcalar)
        if parcalar:
            a, b = parcalar[-1][-1]
            s += f'<circle class="kn {sinif}" cx="{a:.1f}" cy="{b:.1f}" r="4.5"/>'
        return s

    def prim(y):
        return cizgi("tufe_yillik", "k2", y) + cizgi("prim_artis", "k1", y)

    def arac(y):
        s = ""
        for i, x in enumerate(aylar):
            g = adim * .6
            if x["arac"]:
                s += f'<rect class="kb k1" x="{orta(i) - g / 2:.1f}" y="{y(x["arac"]):.1f}" width="{g:.1f}" height="{y(0) - y(x["arac"]):.1f}"/>'
            if x["arac_gecen_yil"]:
                s += f'<path class="kc k2" d="M{orta(i) - adim * .42:.1f} {y(x["arac_gecen_yil"]):.1f}h{adim * .84:.1f}"/>'
        return s

    def elektrik(y):
        s = ""
        for i, x in enumerate(aylar):
            if x["elektrifiye"] is None:
                continue
            g = adim * .6
            h_, t_ = x["hibrit"], x["elektrifiye"]
            s += (f'<rect class="kb k2" x="{orta(i) - g / 2:.1f}" y="{y(h_):.1f}" width="{g:.1f}" height="{y(0) - y(h_):.1f}"/>'
                  f'<rect class="kb k1" x="{orta(i) - g / 2:.1f}" y="{y(t_):.1f}" width="{g:.1f}" height="{y(h_) - y(t_) - 2:.1f}"/>')
        return s

    yz = lambda v: bicim(v, dil, 0, isaret=False)  # noqa: E731
    bin_ = lambda v: "0" if not v else f"{v / 1000:.0f} " + ("bin" if tr else "k")  # noqa: E731
    oranlar = [x[a] for x in aylar for a in ("prim_artis", "tufe_yillik") if x[a] is not None] or [0]
    en_az, en_cok = math.floor(min(oranlar) / 2) * 2, math.ceil(max(oranlar) / 2) * 2
    if en_cok - en_az < 4:
        en_cok = en_az + 4
    basamak = 2 if en_cok - en_az <= 12 else 10 * math.ceil((en_cok - en_az) / 50)
    satis = [x[a] for x in aylar for a in ("arac", "arac_gecen_yil") if x[a]] or [1]
    satis_ust = math.ceil(max(satis) / 50000) * 50000
    pay_ust = max(60, math.ceil(max([x["elektrifiye"] or 0 for x in aylar]) / 20) * 20)
    farklar = [x["reel"] for x in aylar if x["reel"] is not None]
    geride = bool(farklar) and max(farklar) < 0
    ilk, son = ay_ad(aylar[0]), ay_ad(aylar[-1])
    if tr:
        h, p = "Ay ay sektör karnesi", f"{ilk} ile {son} arası. Bir ayın değerini görmek için grafikte üzerine gelin ya da dokunun."
        g1 = ("Prim artışı enflasyonun altında kaldı" if geride else "Prim artışı ve enflasyon", "Yılbaşından o ay sonuna kadarki prim artışı ile yıllık enflasyon.",
              [("k1 c", "Prim artışı"), ("k2 c", "Yıllık enflasyon")])
        g2 = ("Her ay kaç araç satıldı?", "Otomobil ve hafif ticari araç, geçen yılın aynı ayıyla.", [("k1", "Bu yıl"), ("k2 c", "Geçen yılın aynı ayı")])
        g3 = ("Elektrifiye otomobil payı", "Yılbaşından o ay sonuna kadar satılan otomobiller içinde.", [("k1", "Elektrikli"), ("k2", "Hibrit")])
        o1 = lambda x: f'Prim {yuzde(x["prim_artis"], 1, True)}, enflasyon {yuzde(x["tufe_yillik"], 2)}, reel {yuzde(x["reel"], 1, True)}'  # noqa: E731
        o2 = lambda x: f'{adet(x["arac"])} adet, geçen yıl {adet(x["arac_gecen_yil"])} ({yuzde(x["arac_degisim"], 1, True)})'  # noqa: E731
        o3 = lambda x: f'Toplam {yuzde(x["elektrifiye"])}: elektrikli {yuzde(x["elektrikli"])}, hibrit {yuzde(x["hibrit"])}'  # noqa: E731
        k1, k3 = "TSB, TÜİK. Eksen sıfırdan başlamaz.", "ODMD"
        sutun = ["Ay", "Prim üretimi, yılbaşından (milyar TL)", "Prim artışı", "Aylık enflasyon", "Yıllık enflasyon", "Reel prim değişimi", "Araç satışı", "Geçen yıla göre", "Elektrifiye payı, yılbaşından"]
        ac = "Bütün rakamları tablo olarak göster"
        dip = "Kaynak: TSB (basında yer alan aylık bültenler), TÜİK, ODMD aylık bültenleri. Prim ve elektrifiye payı yılbaşından itibaren birikimlidir; enflasyon ve araç satışı aylıktır. Reel değişim ve geçen yıla göre araç değişimi bu sitede hesaplanmıştır."
    else:
        h, p = "The sector, month by month", f"{ilk} to {son}. Hover over or tap a month to see its figures."
        g1 = ("Premium growth stayed below inflation" if geride else "Premium growth and inflation", "Year-to-date premium growth against annual inflation.",
              [("k1 c", "Premium growth"), ("k2 c", "Annual inflation")])
        g2 = ("How many vehicles were sold?", "Cars and light commercial vehicles, with the same month a year earlier.", [("k1", "This year"), ("k2 c", "Same month last year")])
        g3 = ("Electrified share of new cars", "Year to date, among cars sold.", [("k1", "Electric"), ("k2", "Hybrid")])
        o1 = lambda x: f'Premiums {yuzde(x["prim_artis"], 1, True)}, inflation {yuzde(x["tufe_yillik"], 2)}, real {yuzde(x["reel"], 1, True)}'  # noqa: E731
        o2 = lambda x: f'{adet(x["arac"])} units, last year {adet(x["arac_gecen_yil"])} ({yuzde(x["arac_degisim"], 1, True)})'  # noqa: E731
        o3 = lambda x: f'Total {yuzde(x["elektrifiye"])}: electric {yuzde(x["elektrikli"])}, hybrid {yuzde(x["hibrit"])}'  # noqa: E731
        k1, k3 = "TSB, TurkStat. The axis does not start at zero.", "ODMD"
        sutun = ["Month", "Premiums, year to date (TRY bn)", "Premium growth", "Monthly inflation", "Annual inflation", "Real premium change", "Vehicle sales", "Against last year", "Electrified share, year to date"]
        ac = "Show all figures as a table"
        dip = "Source: TSB (monthly releases as reported in the press), TurkStat, ODMD monthly releases. Premiums and the electrified share are cumulative from January; inflation and vehicle sales are monthly. Real change and the change in vehicle sales are calculated on this site."
    grafikler = (
        grafik(*g1, prim, en_cok, en_az, range(en_az, en_cok + 1, basamak), yz, o1, k1)
        + grafik(*g2, arac, satis_ust, 0, range(0, satis_ust + 1, 50000), bin_, o2, k3)
        + grafik(*g3, elektrik, pay_ust, 0, range(0, pay_ust + 1, 20), yz, o3, k3))
    satirlar = "".join(
        f'<tr><th scope="row">{e(ay_ad(x))}</th>' + "".join(f"<td>{v}</td>" for v in (
            "—" if x["prim_toplam"] is None else bicim(x["prim_toplam"], dil, 1, yuzde=False, isaret=False), yuzde(x["prim_artis"], 1, True),
            yuzde(x["tufe_aylik"], 2), yuzde(x["tufe_yillik"], 2), yuzde(x["reel"], 1, True),
            adet(x["arac"]), yuzde(x["arac_degisim"], 1, True), yuzde(x["elektrifiye"]))) + "</tr>"
        for x in reversed(aylar))
    basliklar = "".join(f'<th scope="col">{e(x)}</th>' for x in sutun)
    return f"""<section class="karne" aria-labelledby="karne-h">
        <h3 id="karne-h">{h}</h3>
        <p class="karne-acik">{e(p)}</p>
        <div class="karne-grid">{grafikler}</div>
        <details class="karne-tablo"><summary>{ac}</summary>
          <div class="kaydir" tabindex="0" role="region" aria-label="{h}"><table><thead><tr>{basliklar}</tr></thead><tbody>{satirlar}</tbody></table></div>
        </details>
        <p class="panel-kaynak">{dip}</p>
      </section>"""


# ---------------------------------------------------------------- Veriler sayfası

def veriler_sayfasi(dil):
    m, yol = M[dil], M[dil]["veri_yol"]
    karsi = M["en" if dil == "tr" else "tr"]["veri_yol"]
    d = veri_topla(dil)
    govde = f"""<main id="icerik">
  <header class="sayfa-bas"><div class="wrap">
    <h1>{m['veriler']}</h1>
    <p>{m['veri_acik']}</p>
  </div></header>
  <section class="sec gece" aria-label="{m['veriler']}">
    <div class="wrap">
      <div class="veri-not"><span class="rozet">{m['canli']}</span><span class="rozet aylik">{m['aylik']}</span></div>
      {deflator_html(d, dil)}
      {karne_html(dil)}
      {paneller_html(d, dil)}
      {piyasa_html(dil)}
      {kaynaklar_html(dil)}
    </div>
  </section>
</main>
"""
    return (bas(f"{m['veriler']} | {YAZAR}", m["veri_acik"], SITE + yol, f"{SITE}/assets/{'og-en' if dil == 'en' else 'og'}.png?v=6", dil, SITE + karsi)
            + ust(dil, yol, karsi, "veri") + govde + alt(dil, yol, karsi) + sayfa_sonu())


# ---------------------------------------------------------------- Ana sayfa

def ana_sayfa(yazilar, dil):
    t, m = L[dil], M[dil]
    karsi = L["en" if dil == "tr" else "tr"]["ana"]
    liste = "/yazilar/" if dil == "tr" else "/en/posts/"
    d = veri_topla(dil)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + t["ana"], "name": YAZAR,
         "description": t["site_aciklama"], "inLanguage": "tr-TR" if dil == "tr" else "en-US",
         "publisher": {"@id": SITE + "/#person"}},
        {"@type": "Person", "@id": SITE + "/#person", "name": YAZAR, "url": SITE + "/",
         "image": SITE + "/assets/mesut.jpg", "jobTitle": t["rol"], "sameAs": [LINKEDIN],
         "knowsAbout": list(t["chips"])}]}
    ek = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
    if yazilar and yazilar[0].get("kapak"):
        ek += f'<link rel="preload" as="image" href="{e(yazilar[0]["kapak"])}">\n'

    hero = f"""<section class="hero" aria-labelledby="hero-h">
    <div class="wrap">
      <div class="hero-grid">
        <img class="hero-foto" src="/assets/mesut.jpg" alt="{YAZAR}" width="480" height="480">
        <p class="hero-kim">{e(t['rol'])}</p>
        <div class="hero-ana">
          <h1 id="hero-h"{' class="uzun"' if len(t['h1']) > 90 else ''}>{e(t['h1'])}</h1>
          <p class="hero-lead">{e(t['lead'])}</p>
        </div>
      </div>
      {hero_endeks(d, dil)}
    </div>
  </section>"""

    veri = f"""<section class="sec gece" id="veri" aria-labelledby="veri-h">
    <div class="wrap">
      <div class="sec-bas"><h2 id="veri-h">{m['veriler']}</h2><p>{m['veri_ozet']}</p></div>
      {deflator_html(d, dil, kisa=True)}
      {piyasa_html(dil)}
    </div>
  </section>"""

    manset = ""
    if yazilar:
        bas_y, yan = yazilar[0], yazilar[1:3]
        manset = (f'<div class="manset">{yazi_karti(bas_y, dil, "bas-yazi", yukle="eager", oncelik=False)}'
                  f'<div class="yan-yazilar">{"".join(yazi_karti(x, dil) for x in yan)}</div></div>'
                  + (dizin_html(yazilar[3:8], dil, kimlik="ana-dizin", baslik=m["son_yazilar"], filtre=False) if len(yazilar) > 3 else ""))
    analizler = f"""<section class="sec" id="yazilar" aria-labelledby="yazilar-h">
    <div class="wrap">
      <div class="sec-bas"><h2 id="yazilar-h">{m['analizler']}</h2><span class="sag"><a class="baglanti" href="{liste}">{m['tum_analizler']} ({len(yazilar)})</a></span></div>
      {manset}
    </div>
  </section>"""

    konular = ""
    for k in KONULAR:
        ky = konu_yazilari(k, yazilar)
        son_y = (f'{m["son"]}<b>{e(ky[0]["baslik"])}</b>' if ky else m["bos"])
        konular += (f'<a class="konu k-{k["id"]}" href="{konu_url(k, dil)}">{motif(k["id"])}<h3>{e(konu_ad(k, dil))}</h3>'
                    f'<p>{e(k["acik_" + dil])}</p><div class="konu-alt">{m["yazi_sayisi"].format(n=len(ky))}. {son_y}</div></a>')
    konu_bolum = f"""<section class="sec" id="konular" aria-labelledby="konular-h">
    <div class="wrap">
      <div class="sec-bas"><h2 id="konular-h">{m['konular']}</h2><p>{m['konu_acik']}</p></div>
      <div class="konular">{konular}</div>
    </div>
  </section>"""

    uzm = "".join(f"<li>{e(c)}</li>" for c in t["chips"])
    pdf = "/assets/Mesut-Hacifazlioglu-Ozgecmis.pdf" if dil == "tr" else "/assets/Mesut-Hacifazlioglu-CV.pdf"
    hakkinda = f"""<section class="sec hakkinda" id="hakkimda" aria-labelledby="hk-h">
    <div class="wrap hk-grid">
      <div class="hk-bas"><h2 id="hk-h">{m['hakkinda']}</h2><p class="hk-rol">{e(t['rol'])}</p></div>
      <div class="hk-metin">
        <div class="hk-kolon"><p>{e(t['hakkinda1'])}</p><p>{e(t['hakkinda2'])}</p></div>
        <ul class="uzmanlik">{uzm}</ul>
        <div class="hk-linkler"><a class="baglanti" href="{LINKEDIN}" target="_blank" rel="noopener">{m['linkedin']}</a>
          <a class="baglanti" href="{t['cv']}">{m['cv_sayfa']}</a><a class="baglanti" href="{pdf}" download>{m['cv_pdf']}</a>
          <a class="baglanti" href="{t['hk']}">{t['menu_hakkimda']}</a></div>
      </div>
    </div>
  </section>"""

    govde = f'<main id="icerik">\n  {hero}\n  {analizler}\n  {veri}\n  {konu_bolum}\n  {hakkinda}\n</main>\n'
    sayfa = (bas(t["site_baslik"], t["site_aciklama"], SITE + t["ana"], f"{SITE}/assets/{'og-en' if dil == 'en' else 'og'}.png?v=6", dil, SITE + karsi, ek=ek)
             + ust(dil, t["ana"], karsi) + govde + alt(dil, t["ana"], karsi) + sayfa_sonu())
    hedef = os.path.join(ROOT, t["ana"].strip("/"), "index.html") if dil == "en" else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(hedef), exist_ok=True)
    open(hedef, "w", encoding="utf-8").write(sayfa)


# ---------------------------------------------------------------- Site haritası, RSS

def site_haritasi(tr, en, en_esle):
    son = max([y["tarih"] for y in tr + en] or ["2026-12-01"])

    def url_xml(u, t, alt_tr=None, alt_en=None):
        alt = ""
        if alt_tr and alt_en:
            alt = (f'<xhtml:link rel="alternate" hreflang="tr" href="{alt_tr}"/>'
                   f'<xhtml:link rel="alternate" hreflang="en" href="{alt_en}"/>')
        return f"  <url><loc>{u}</loc><lastmod>{t}</lastmod>{alt}</url>\n"
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n')
    for a, b in (("/", "/en/"), ("/ozgecmis/", "/en/cv/"), ("/hakkimda/", "/en/about/"), ("/veriler/", "/en/data/")):
        xml += url_xml(SITE + a, son, SITE + a, SITE + b) + url_xml(SITE + b, son, SITE + a, SITE + b)
    xml += url_xml(SITE + "/yazilar/", son, SITE + "/yazilar/", SITE + "/en/posts/") + url_xml(SITE + "/en/posts/", son, SITE + "/yazilar/", SITE + "/en/posts/")
    for k in KONULAR:
        a, b = SITE + konu_url(k, "tr"), SITE + konu_url(k, "en")
        xml += url_xml(a, son, a, b) + url_xml(b, son, a, b)
    for y in tr:
        k = en_esle.get(y["dosya"])
        xml += url_xml(SITE + y["url"], y["tarih"], SITE + y["url"] if k else None, SITE + k["url"] if k else None)
    for y in en:
        k = next((x for x in tr if x["dosya"] == y["dosya"]), None)
        xml += url_xml(SITE + y["url"], y["tarih"], SITE + k["url"] if k else None, SITE + y["url"] if k else None)
    xml += "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(xml)
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")


def rss(yazilar, dil):
    t = L[dil]

    def zaman(iso):
        return format_datetime(datetime.strptime(iso, "%Y-%m-%d").replace(hour=9, tzinfo=timezone.utc))
    ogeler = "".join(f"""    <item>
      <title>{e(y['baslik'])}</title>
      <link>{SITE}{y['url']}</link>
      <guid>{SITE}{y['url']}</guid>
      <pubDate>{zaman(y['tarih'])}</pubDate>
      <category>{e(kategori_adi(y['kategori'], dil))}</category>
      <description>{e(y['ozet'])}</description>
    </item>
""" for y in yazilar[:30])
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{YAZAR}</title>
    <link>{SITE}{t['ana']}</link>
    <description>{t['rss_aciklama']}</description>
    <language>{dil}</language>
    <atom:link href="{SITE}{t['feed']}" rel="self" type="application/rss+xml"/>
{ogeler}  </channel>
</rss>
"""
    hedef = os.path.join(ROOT, t["feed"].lstrip("/"))
    os.makedirs(os.path.dirname(hedef) or ROOT, exist_ok=True)
    open(hedef, "w", encoding="utf-8").write(xml)


# ---------------------------------------------------------------- Ana akış

def main():
    global CSS_V
    h = hashlib.md5()
    for f in ("style.css", "fonts.css", "site.js"):
        h.update(open(os.path.join(ROOT, "assets", f), "rb").read())
    CSS_V = h.hexdigest()[:8]
    resimleri_kucult()

    tr = yazilari_oku(os.path.join(ROOT, "icerik"), "tr")
    en = yazilari_oku(os.path.join(ROOT, "icerik", "en"), "en")
    tr_dosyalar = {y["dosya"] for y in tr}
    for y in en:
        if y["dosya"] not in tr_dosyalar:
            print(f"Uyarı: İngilizce yazının Türkçe karşılığı yok: {y['dosya']}")
        if y["kategori"] not in ETIKET:
            ters = {v: k for k, v in KATEGORI_EN.items()}
            y["kategori"] = ters.get(y["kategori"], y["kategori"])
    en_esle = {y["dosya"]: y for y in en}
    tr_esle = {y["dosya"]: y for y in tr}

    kapak_klasoru = os.path.join(ROOT, "assets", "kapak")
    if os.path.isdir(kapak_klasoru):
        shutil.rmtree(kapak_klasoru)
    for y in tr + en:
        y["oto_kapak"] = kapak_uret(y)

    for klasor in ("yazilar", os.path.join("en", "posts")):
        hedef = os.path.join(ROOT, klasor)
        if os.path.isdir(hedef):
            shutil.rmtree(hedef)
    for liste, esle in ((tr, en_esle), (en, tr_esle)):
        for y in liste:
            d = os.path.join(ROOT, y["url"].strip("/"))
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
                yazi_sayfasi(y, ilgili_bul(y, liste), esle.get(y["dosya"])))

    ana_sayfa(tr, "tr")
    ana_sayfa(en, "en")
    for liste, dil in ((tr, "tr"), (en, "en")):
        kok = os.path.join(ROOT, "yazilar" if dil == "tr" else os.path.join("en", "posts"))
        open(os.path.join(kok, "index.html"), "w", encoding="utf-8").write(liste_sayfasi(liste, dil, True))
        for k in KONULAR:
            d = os.path.join(ROOT, konu_url(k, dil).strip("/"))
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(konu_sayfasi(k, liste, dil))

    cv_yol = os.path.join(ROOT, "veri", "ozgecmis.yml")
    if os.path.exists(cv_yol):
        cv = yaml.safe_load(open(cv_yol, encoding="utf-8"))
        for dil, liste in (("tr", tr), ("en", en)):
            d = os.path.join(ROOT, L[dil]["cv"].strip("/"))
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(cv_sayfasi(cv, dil, liste))

    hk_yol = os.path.join(ROOT, "veri", "hakkimda.yml")
    if os.path.exists(hk_yol):
        hk = yaml.safe_load(open(hk_yol, encoding="utf-8"))
        for dil, liste in (("tr", tr), ("en", en)):
            d = os.path.join(ROOT, L[dil]["hk"].strip("/"))
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(hakkimda_sayfasi(hk, dil, liste))

    for dil in ("tr", "en"):
        d = os.path.join(ROOT, M[dil]["veri_yol"].strip("/"))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(veriler_sayfasi(dil))

    site_haritasi(tr, en, en_esle)
    rss(tr, "tr")
    rss(en, "en")
    eksik = [y["dosya"] for y in tr if y["dosya"] not in en_esle]
    print(f"{len(tr)} Türkçe, {len(en)} İngilizce yazı derlendi." + (f" Çevirisi eksik: {', '.join(eksik)}" if eksik else ""))


if __name__ == "__main__":
    main()
