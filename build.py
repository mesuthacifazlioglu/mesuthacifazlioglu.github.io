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
    im = Image.new("RGB", (W, H), "#06223f")
    d = ImageDraw.Draw(im)
    renk = RENK.get(y["kategori"], "#3fd0a0")
    d.ellipse([W - 330, -170, W + 170, 330], fill="#0a3260")
    d.ellipse([W - 220, H - 160, W + 120, H + 180], fill="#0a3260")
    d.rectangle([0, 0, W, 12], fill=renk)
    kat = kategori_adi(y["kategori"], dil)
    kat = kat.replace("i", "İ").upper() if dil == "tr" else kat.upper()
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
    alt_yazi = f"{tarih_metni(y['tarih'], dil)}  ·  mesuthacifazlioglu.com"
    d.text((W - 72 - d.textlength(alt_yazi, font=ft), H - 86), alt_yazi, font=ft, fill="#9cbde3")
    alt_klasor = "kapak" if dil == "tr" else os.path.join("kapak", "en")
    klasor = os.path.join(ROOT, "assets", alt_klasor)
    os.makedirs(klasor, exist_ok=True)
    im.save(os.path.join(klasor, f"{y['slug']}.png"), "PNG", optimize=True)
    return f"/assets/{alt_klasor.replace(os.sep, '/')}/{y['slug']}.png"


# ---------------------------------------------------------------- Şablon parçaları

def bas(baslik, aciklama, url, gorsel, dil, karsi_url=None, tur="website", ek=""):
    alt_dil = ""
    if karsi_url:
        tr_u, en_u = (url, karsi_url) if dil == "tr" else (karsi_url, url)
        alt_dil = (f'<link rel="alternate" hreflang="tr" href="{tr_u}">\n'
                   f'<link rel="alternate" hreflang="en" href="{en_u}">\n'
                   f'<link rel="alternate" hreflang="x-default" href="{tr_u}">\n')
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
<link rel="alternate" type="application/rss+xml" title="{YAZAR}" href="{L[dil]['feed']}">
<link rel="icon" href="/favicon.ico?v=3" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg?v=3">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/favicon-192.png?v=3">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v=3">
<link rel="stylesheet" href="/assets/fonts.css?v={CSS_V}">
<link rel="stylesheet" href="/assets/style.css?v={CSS_V}">
<script>try{{var t=localStorage.getItem("tema");if(t)document.documentElement.dataset.tema=t}}catch(e){{}}</script>
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "{CF_ANALYTICS_TOKEN}"}}'></script>
{ek}</head>
<body>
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


def ust(dil, yol, karsi_yol):
    t = L[dil]
    menu = (f'<a href="{t["ana"]}#yazilar">{t["menu_yazilar"]}</a><a href="{t["cv"]}">{t["menu_cv"]}</a>'
            f'<a href="{t["hk"]}">{t["menu_hakkimda"]}</a>')
    return f"""<header>
  <div class="wrap nav">
    <a href="{t['ana']}" class="logo">{YAZAR}</a>
    <div class="nav-sag">
      <nav class="menu" id="menu">{menu}</nav>
      <button class="tema-dugme" id="tema" aria-label="{t['tema']}" title="{t['tema']}">{AY_SVG}{GUNES_SVG}</button>
      {dil_secici(dil, yol, karsi_yol)}
      <button class="burger" id="burger" aria-label="Menu">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
      </button>
    </div>
  </div>
</header>
"""


BULTEN_METIN = {
    "tr": {"baslik": "Yeni yazılardan haberdar ol",
           "aciklama": "Yeni bir analiz yayımladığımda e-posta ile haber vereyim. Spam yok, istediğin zaman tek tıkla ayrılabilirsin.",
           "yer": "E-posta adresin", "dugme": "Abone ol", "gonderiliyor": "Gönderiliyor…",
           "tamam": "Teşekkürler! Aboneliğini onaylaman için bir e-posta gönderdim; gelen kutunu (ve spam klasörünü) kontrol et.",
           "hata": "Bir sorun oldu, lütfen tekrar dene."},
    "en": {"baslik": "Get new posts by email",
           "aciklama": "I'll email you when I publish a new analysis. No spam, unsubscribe in one click any time.",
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
    return f"""<section class="bulten" id="abone">
  <div class="wrap">
    <div class="bulten-kutu">
      <div class="bulten-metin">
        <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6l8.5 7 8.5-7"/></svg>
        <div><h2>{b['baslik']}</h2><p>{b['aciklama']}</p></div>
      </div>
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
<script>
document.querySelectorAll(".bulten-form").forEach(f=>f.addEventListener("submit",ev=>{{
  if(!window.fetch)return;ev.preventDefault();
  const d=f.parentElement.querySelector(".bulten-durum"),btn=f.querySelector("button"),eski=btn.textContent;
  btn.disabled=true;btn.textContent=f.dataset.gonderiliyor;
  fetch(f.action,{{method:"POST",body:new FormData(f),mode:"no-cors"}})
    .then(()=>{{f.style.display="none";d.textContent=f.dataset.tamam;d.classList.add("ok")}})
    .catch(()=>{{d.textContent=f.dataset.hata;btn.disabled=false;btn.textContent=eski}});
}}));
</script>
"""


def alt(dil):
    t = L[dil]
    return bulten_kutusu(dil) + f"""<footer>
  <div class="wrap">
    <div>© {datetime.now().year} {YAZAR}</div>
    <div class="footer-links"><a href="&#109;&#97;&#105;&#108;&#116;&#111;&#58;{EPOSTA_KODLU}">{EPOSTA_KODLU}</a><a href="{t['feed']}">{t['rss']}</a><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></div>
  </div>
</footer>
<script>
const menu=document.getElementById("menu");
document.getElementById("burger").onclick=()=>menu.classList.toggle("open");
document.getElementById("tema").onclick=()=>{{const r=document.documentElement;const y=r.dataset.tema==="acik"?"koyu":"acik";r.dataset.tema=y;try{{localStorage.setItem("tema",y)}}catch(e){{}}}};
menu.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>menu.classList.remove("open")));
document.addEventListener("click",ev=>{{document.querySelectorAll("details.dil-secici[open]").forEach(d=>{{if(!d.contains(ev.target))d.removeAttribute("open")}})}});
</script>
"""


GRAFIK_JS = """<script src="/assets/chart.umd.min.js"></script>
<script>
document.querySelectorAll("canvas[data-grafik]").forEach(c => {
  const g = JSON.parse(c.dataset.grafik);
  const renk = ["#3fd0a0", "#a99ff0", "#f5b85c", "#7cc0f5", "#f08aa8"];
  const cs = getComputedStyle(document.documentElement), cv = n => cs.getPropertyValue(n).trim();
  const fmt = v => Number(v).toLocaleString(g.sayi || "tr-TR") + (g.birim || "");
  new Chart(c, {
    type: g.tip === "line" ? "line" : "bar",
    data: { labels: g.etiketler, datasets: g.seriler.map((s, i) => ({
      label: s.ad, data: s.degerler,
      backgroundColor: g.tip === "line" ? renk[i % 5] : s.degerler.map(v => v < 0 ? "#f08aa8" : renk[i % 5]),
      borderColor: renk[i % 5], borderWidth: g.tip === "line" ? 3 : 0, borderRadius: 6, tension: .3 })) },
    options: { responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: g.seriler.length > 1, labels: { color: cv("--text") } },
                 tooltip: { callbacks: { label: ctx => " " + (ctx.dataset.label ? ctx.dataset.label + ": " : "") + fmt(ctx.parsed.y) } } },
      scales: { x: { ticks: { color: cv("--muted") }, grid: { display: false } },
                y: { ticks: { color: cv("--muted"), callback: fmt }, grid: { color: cv("--line") } } } }
  });
});
</script>
"""


# ---------------------------------------------------------------- Yazı sayfası

def yazi_sayfasi(y, ilgili, karsi):
    dil = y["dil"]
    t = L[dil]
    url = f"{SITE}{y['url']}"
    karsi_yol = karsi["url"] if karsi else L["en" if dil == "tr" else "tr"]["ana"]
    kapak = y.get("kapak", "")
    gorsel = (kapak if kapak.startswith("http") else SITE + kapak) if kapak else SITE + y["oto_kapak"]
    kapak_html = f'<img class="cover-img" src="{e(kapak)}" alt="">' if kapak else ""
    govde = md_to_html(y["govde"], dil)
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": y["baslik"],
          "description": y["ozet"], "datePublished": y["tarih"], "image": gorsel, "inLanguage": dil,
          "author": {"@type": "Person", "name": YAZAR, "url": SITE + "/"}, "mainEntityOfPage": url}
    ek = (f'<meta property="article:published_time" content="{y["tarih"]}">\n'
          f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')
    li = ""
    if y.get("linkedin"):
        li = (f'<div class="li-box"><p>{e(t["li_kutu"])}</p>'
              f'<a class="btn-li" href="{e(y["linkedin"])}" target="_blank" rel="noopener">{LI_SVG} {e(t["li_gor"])}</a></div>')
    q = up.quote(url, safe="")
    qt = up.quote(y["baslik"] + " " + url, safe="")
    paylas = f"""<div class="paylas"><span>{t['paylas']}</span>
      <a href="https://www.linkedin.com/sharing/share-offsite/?url={q}" target="_blank" rel="noopener" aria-label="LinkedIn">{LI_SVG}</a>
      <a href="https://twitter.com/intent/tweet?text={qt}" target="_blank" rel="noopener" aria-label="X">{X_SVG}</a>
      <a href="https://wa.me/?text={qt}" target="_blank" rel="noopener" aria-label="WhatsApp">{WA_SVG}</a>
      <button type="button" class="kopyala" data-url="{e(url)}" data-ok="{e(t['kopyalandi'])}" aria-label="{e(t['kopyala'])}">{LINK_SVG}<span>{e(t['kopyala'])}</span></button>
    </div>"""
    ilgili_html = ""
    if ilgili:
        kartlar = "".join(
            f'<a class="mini" href="{x["url"]}"><span class="tag {ETIKET.get(x["kategori"], "t-sigorta")}">{e(kategori_adi(x["kategori"], dil))}</span>'
            f'<strong>{e(x["baslik"])}</strong><span class="mini-meta">{tarih_metni(x["tarih"], dil)} · {x["dakika"]} {t["dk_kisa"]}</span></a>'
            for x in ilgili)
        ilgili_html = f'<section class="ilgili"><h2>{t["diger"]}</h2><div class="mini-grid">{kartlar}</div></section>'
    grafik = GRAFIK_JS if "data-grafik=" in govde else ""
    return (bas(f"{y['baslik']} | {YAZAR}", y["ozet"], url, gorsel, dil, SITE + karsi["url"] if karsi else None, "article", ek)
            + ust(dil, y["url"], karsi_yol) + f"""<main>
  <article class="article">
    <a class="back" href="{t['ana']}#yazilar">{t['tum_yazilar']}</a><br>
    <span class="tag {ETIKET.get(y['kategori'], 't-sigorta')}">{e(kategori_adi(y['kategori'], dil))}</span>
    <h1>{e(y['baslik'])}</h1>
    <div class="meta-line"><img class="yazar-foto" src="/assets/mesut.jpg" alt="" width="28" height="28"><span>{YAZAR}</span><span>{tarih_metni(y['tarih'], dil)}</span><span>{y['dakika']} {t['dk']}</span></div>
    {kapak_html}
    <div class="body">
{govde}
    </div>
    {paylas}
    {li}
    {ilgili_html}
    <a class="back" href="{t['ana']}#yazilar" style="margin-top:18px">{t['tum_yazilar']}</a>
  </article>
</main>
""" + alt(dil) + """<script>
document.querySelectorAll(".kopyala").forEach(b => b.addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(b.dataset.url); b.querySelector("span").textContent = b.dataset.ok; }
  catch (err) { prompt("Link:", b.dataset.url); }
}));
</script>
""" + grafik + "</body>\n</html>\n")


def ilgili_bul(y, yazilar):
    digerleri = [x for x in yazilar if x["slug"] != y["slug"]]
    ayni = [x for x in digerleri if x["kategori"] == y["kategori"]]
    return (ayni + [x for x in digerleri if x not in ayni])[:3]


# ---------------------------------------------------------------- Özgeçmiş

def cv_sayfasi(cv, dil, yazilar):
    s = "_" + dil
    t = L[dil]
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
        yazi_bolumu = (f'<section id="writing" class="cv-bolum yazdir-gizle"><h2>{T("Son yazılar", "Latest posts")}</h2><div class="mini-grid">'
                       + "".join(f'<a class="mini" href="{x["url"]}"><span class="tag {ETIKET.get(x["kategori"], "t-sigorta")}">{e(kategori_adi(x["kategori"], dil))}</span>'
                                 f'<strong>{e(x["baslik"])}</strong><span class="mini-meta">{tarih_metni(x["tarih"], dil)}</span></a>' for x in yazilar[:3])
                       + '</div></section>')
    govde = f"""<main>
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
    baslik = T(f"Özgeçmiş | {YAZAR}", f"CV | {YAZAR}")
    karsi = L["en" if tr else "tr"]["cv"]
    return (bas(baslik, cv.get("ozet" + s, ""), SITE + t["cv"], f"{SITE}/assets/{'og-en' if dil == 'en' else 'og'}.png?v=4", dil, SITE + karsi, "profile")
            + ust(dil, t["cv"], karsi) + govde + alt(dil) + "</body>\n</html>\n")


def hakkimda_sayfasi(hk, dil, yazilar):
    s = "_" + dil
    t = L[dil]
    tr = dil == "tr"

    def T(a, b):
        return a if tr else b

    def liste(k):
        return "<ul class=\"hk-liste\">" + "".join(f"<li>{e(m)}</li>" for m in hk.get(k + s, [])) + "</ul>"
    isler = "".join(f'<div class="mini"><strong>{e(i["baslik" + s])}</strong><span class="hk-metin">{e(i["metin" + s])}</span></div>'
                    for i in hk.get("isler", []))
    yazi_bolumu = ""
    if yazilar:
        yazi_bolumu = (f'<section class="cv-bolum"><h2>{T("Burada ne yazıyorum?", "What I write about")}</h2>'
                       f'<p>{e(t["lead"])}</p><div class="mini-grid" style="margin-top:16px">'
                       + "".join(f'<a class="mini" href="{x["url"]}"><span class="tag {ETIKET.get(x["kategori"], "t-sigorta")}">{e(kategori_adi(x["kategori"], dil))}</span>'
                                 f'<strong>{e(x["baslik"])}</strong><span class="mini-meta">{tarih_metni(x["tarih"], dil)}</span></a>' for x in yazilar[:3])
                       + f'</div><p style="margin-top:14px"><a href="{t["ana"]}#yazilar">{T("Tüm yazılar →", "All posts →")}</a></p></section>')
    govde = f"""<main>
  <div class="wrap cv">
    <section class="cv-ust">
      <img class="avatar" src="/assets/mesut.jpg" alt="{YAZAR}" width="120" height="120">
      <div>
        <h1>{T("Hakkımda", "About me")}</h1>
        <div class="role">{YAZAR} · {e(t["eyebrow"])}</div>
        <div class="muted">{T("Tedarikçi ağı yöneticisi", "Vendor network manager")} · Allianz Türkiye</div>
      </div>
    </section>
    <section class="cv-bolum"><p>{e(hk["giris" + s])}</p></section>
    <section class="cv-bolum"><h2>{T("Ne yapıyorum?", "What I do")}</h2><div class="mini-grid">{isler}</div></section>
    <section class="cv-bolum"><h2>{T("Öne çıkanlar", "Highlights")}</h2>{liste("one_cikanlar")}</section>
    <section class="cv-bolum iki"><div><h2>{T("Uluslararası çalışma", "International work")}</h2>{liste("uluslararasi")}</div>
      <div><h2>{T("Eğitim ve gelişim", "Education & development")}</h2>{liste("gelisim")}</div></section>
    {yazi_bolumu}
    <section class="cv-bolum"><h2>{T("İletişim", "Get in touch")}</h2><p>{e(hk["iletisim" + s])}</p>
      <div class="cv-butonlar"><a class="btn-li" href="{LINKEDIN}" target="_blank" rel="noopener">{LI_SVG} LinkedIn</a>
      <a class="btn-ikincil" href="{t["cv"]}">{t["cv_gor"]}</a></div>
      <p class="muted" style="margin-top:18px;font-size:13px">{T("Bu sitedeki görüşler kişiseldir ve Allianz'ı temsil etmez.", "Views on this site are my own and do not represent Allianz.")}</p></section>
  </div>
</main>
<style>.hk-liste{{margin:0;padding-left:20px;display:grid;gap:8px}}.hk-liste li{{line-height:1.55}}.hk-metin{{font-size:14px;color:var(--muted);line-height:1.5}}</style>
"""
    baslik = T(f"Hakkımda | {YAZAR}", f"About | {YAZAR}")
    karsi = L["en" if tr else "tr"]["hk"]
    return (bas(baslik, hk.get("giris" + s, "").strip(), SITE + t["hk"], f"{SITE}/assets/{'og-en' if dil == 'en' else 'og'}.png?v=4", dil, SITE + karsi, "profile")
            + ust(dil, t["hk"], karsi) + govde + alt(dil) + "</body>\n</html>\n")


# ---------------------------------------------------------------- Ana sayfa

def kart_grubu(dosya, dil, baslik_tr, baslik_en, link):
    yol = os.path.join(ROOT, "veri", dosya)
    if not os.path.exists(yol):
        return ""
    veri = yaml.safe_load(open(yol, encoding="utf-8")) or {}
    s = "_en" if dil == "en" else ""

    def al(d, k):
        v = d.get(k + s) if s else None
        return e(v if v not in (None, "") else d.get(k, ""))
    kartlar = "".join(
        f'<div class="stat"><div class="k">{al(k, "baslik")}</div><div class="v">{al(k, "deger")}</div>'
        f'<div class="s">{al(k, "aciklama")}</div></div>' for k in (veri.get("kartlar") or []))
    if not kartlar:
        return ""
    n = len(veri.get("kartlar") or [])
    kaynak = al(veri, "kaynak")
    return (f'<div class="kgrup" style="--n:{n}"><a class="kg-bas" href="{link}" target="_blank" rel="noopener" title="{kaynak}">'
            f'{baslik_tr if dil == "tr" else baslik_en} <span>↗</span></a><div class="stats">{kartlar}</div></div>')


def rakamlar_html(dil):
    tsb = kart_grubu("rakamlar.yml", dil, "Sigorta sektörü · TSB", "Insurance · TSB", "https://www.tsb.org.tr/")
    odmd = kart_grubu("otomotiv.yml", dil, "Otomotiv pazarı · ODMD", "Auto market · ODMD", "https://www.odmd.org.tr/")
    if not (tsb or odmd):
        return ""
    kyol = os.path.join(ROOT, "veri", "kaynaklar.yml")
    linkler = ""
    if os.path.exists(kyol):
        ks = yaml.safe_load(open(kyol, encoding="utf-8")) or []
        linkler = "".join(
            f'<a href="{e(k["url"])}" target="_blank" rel="noopener" title="{e(k.get("aciklama_en" if dil == "en" else "aciklama", ""))}"><b>{e(k["ad"])}</b> ↗</a>'
            for k in ks)
        linkler = (f'<div class="kaynaklar"><span class="kay-bas">{"Veri kaynakları" if dil == "tr" else "Data sources"}</span>{linkler}</div>')
    return f'    <div class="kgruplar">{tsb}{odmd}</div>\n    {linkler}\n'


PIYASA_API = "https://finans.truncgil.com/v4/today.json"


def piyasa_html(dil):
    """Ana sayfanın üstündeki piyasa şeridi (kurlar canlı, enflasyon veri/piyasa.yml)."""
    yol = os.path.join(ROOT, "veri", "piyasa.yml")
    veri = yaml.safe_load(open(yol, encoding="utf-8")) if os.path.exists(yol) else {}
    enf = (veri or {}).get("enflasyon") or {}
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
        m = f"{float(v):,.{ond}f}"
        return m.replace(",", "X").replace(".", ",").replace("X", ".") if tr else m

    def degisim(c):
        if c in (None, ""):
            return '<span class="pd"></span>'
        c = float(c)
        yon = "up" if c > 0 else ("down" if c < 0 else "")
        ok = "▲" if c > 0 else ("▼" if c < 0 else "•")
        return f'<span class="pd {yon}">{ok} %{sayi(abs(c), 2)}</span>' if tr else f'<span class="pd {yon}">{ok} {sayi(abs(c), 2)}%</span>'
    kalemler = [("USD", "DOLAR", "USD/TRY", 4), ("EUR", "EURO", "EUR/TRY", 4),
                ("GRA", "GRAM ALTIN", "GOLD (g, TRY)", 2), ("XU100", "BIST 100", "BIST 100", 0)]
    html = ""
    for k, ad_tr, ad_en, ond in kalemler:
        d = anlik.get(k) or {}
        html += (f'<div class="pk" data-k="{k}" data-o="{ond}"><div class="pa">{ad_tr if tr else ad_en}</div>'
                 f'<div class="pv"><b>{sayi(d.get("Selling"), ond)}</b>{degisim(d.get("Change"))}</div></div>')
    if enf:
        donem = enf.get("donem" if tr else "donem_en") or enf.get("donem", "")
        for ad_tr, ad_en, kk in (("ENFLASYON (AYLIK)", "CPI (MoM)", "aylik"), ("ENFLASYON (YILLIK)", "CPI (YoY)", "yillik")):
            v = str(enf.get(kk, ""))
            deger = f"%{v}" if tr else v.replace(",", ".") + "%"
            html += (f'<div class="pk enf"><div class="pa">{ad_tr if tr else ad_en}</div>'
                     f'<div class="pv"><b>{e(deger)}</b><span class="pd not">{e(donem)} · {"TÜİK" if tr else "TurkStat"}</span></div></div>')
    js = """<script>
(function(){var tr=document.documentElement.lang==="tr";
function f(v,o){return Number(v).toLocaleString(tr?"tr-TR":"en-US",{minimumFractionDigits:o,maximumFractionDigits:o})}
function yaz(d){document.querySelectorAll(".pk[data-k]").forEach(function(el){var x=d[el.dataset.k];if(!x||x.Selling==null)return;var o=+el.dataset.o,c=+x.Change||0;
el.querySelector("b").textContent=f(x.Selling,o);var p=el.querySelector(".pd");p.className="pd "+(c>0?"up":c<0?"down":"");
p.textContent=(c>0?"▲ ":c<0?"▼ ":"• ")+(tr?"%"+f(Math.abs(c),2):f(Math.abs(c),2)+"%")})}
function al(){fetch("%API%",{cache:"no-store"}).then(function(r){return r.json()}).then(yaz).catch(function(){})}
al();setInterval(al,300000)})();
</script>""".replace("%API%", PIYASA_API)
    baslik = "Piyasa verileri" if tr else "Market data"
    alt = "Kurlar, altın ve BIST anlık güncellenir" if tr else "FX, gold and BIST update live"
    return (f'<section class="piyasa-bolum" aria-label="{baslik}"><div class="wrap"><div class="pb-bas"><h2>{baslik}</h2><span>{alt}</span></div>'
            f'<div class="piyasa"><div class="piyasa-ic">{html}</div></div></div></section>\n{js}\n')


def ana_sayfa(yazilar, dil):
    t = L[dil]
    karsi = L["en" if dil == "tr" else "tr"]["ana"]
    liste = [{"baslik": y["baslik"], "ozet": y["ozet"], "kategori": y["kategori"],
              "kategori_ad": kategori_adi(y["kategori"], dil), "tarih": tarih_metni(y["tarih"], dil),
              "url": y["url"], "dakika": y["dakika"], "linkedin": y.get("linkedin", ""),
              "kapak": y.get("kapak", ""), "rakam": y.get("rakam", ""),
              "rakam_aciklama": y.get("rakam_aciklama", "")} for y in yazilar]
    ayar = {"tumu": t["tumu"], "devam": t["devam"], "dk": t["dk"], "etiket": ETIKET, "renk": RENK,
            "ikon": IKON, "one_cikan": t["one_cikan"]}
    chips = "".join(f"<span>{e(c)}</span>" for c in t["chips"])
    statik = "".join(f'<article class="post"><h3><a href="{y["url"]}">{e(y["baslik"])}</a></h3><p>{e(y["ozet"])}</p></article>' for y in yazilar)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + t["ana"], "name": YAZAR,
         "description": t["site_aciklama"], "inLanguage": "tr-TR" if dil == "tr" else "en-US",
         "publisher": {"@id": SITE + "/#person"}},
        {"@type": "Person", "@id": SITE + "/#person", "name": YAZAR, "url": SITE + "/",
         "image": SITE + "/assets/mesut.jpg", "jobTitle": t["rol"], "sameAs": [LINKEDIN],
         "knowsAbout": list(t["chips"])}]}
    ld_html = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
    govde = f"""<main>
  <div class="wrap hero">
    <div class="eyebrow">{t['eyebrow']}</div>
    <h1>{t['h1']}</h1>
{rakamlar_html(dil)}  </div>

  <section id="yazilar">
    <div class="wrap">
      <div class="sec-head">
        <h2>{t['son']}</h2>
        <div class="filters" id="filters"></div>
      </div>
      <div class="grid" id="grid">{statik}</div>
    </div>
  </section>

{piyasa_html(dil)}  <section id="hakkimda">
    <div class="wrap">
      <div class="about">
        <img class="avatar" src="/assets/mesut.jpg" alt="{YAZAR}" width="120" height="120">
        <div>
          <h2>{YAZAR}</h2>
          <div class="role">{t['rol']}</div>
          <p>{t['hakkinda1']}</p>
          <p>{t['hakkinda2']}</p>
          <div class="chips">{chips}</div>
          <div class="cv-butonlar"><a class="btn" href="{LINKEDIN}" target="_blank" rel="noopener">{t['li_baglan']}</a><a class="btn-ikincil" href="{t['cv']}">{t['cv_gor']}</a></div>
        </div>
      </div>
    </div>
  </section>
</main>
"""
    script = f"""<script>
const yazilar = {json.dumps(liste, ensure_ascii=False)};
const AYAR = {json.dumps(ayar, ensure_ascii=False)};
const LI = '{LI_SVG}';
const grid = document.getElementById("grid");
const filters = document.getElementById("filters");
let secili = "*";
function ciz() {{
  grid.innerHTML = "";
  const liste = yazilar.filter(y => secili === "*" || y.kategori === secili);
  liste.forEach((y, i) => {{
    const el = document.createElement("article");
    const one = i === 0 && secili === "*";
    el.className = "post" + (one ? " featured" : "");
    el.style.setProperty("--k", AYAR.renk[y.kategori] || "#3fd0a0");
    el.style.cursor = "pointer";
    el.addEventListener("click", ev => {{ if (!ev.target.closest("a")) location.href = y.url; }});
    const medya = document.createElement("div"); medya.className = "medya";
    if (y.kapak) {{
      const img = document.createElement("img"); img.className = "cover"; img.src = y.kapak; img.alt = ""; img.loading = "lazy";
      medya.appendChild(img);
    }} else if (y.rakam) {{
      medya.classList.add("rk");
      const v = document.createElement("div"); v.className = "rk-v"; v.textContent = y.rakam;
      medya.appendChild(v);
      if (y.rakam_aciklama) {{ const a = document.createElement("div"); a.className = "rk-a"; a.textContent = y.rakam_aciklama; medya.appendChild(a); }}
      medya.insertAdjacentHTML("beforeend", '<svg class="rk-bar" viewBox="0 0 120 60" aria-hidden="true"><rect x="0" y="34" width="14" height="26" rx="3"/><rect x="21" y="22" width="14" height="38" rx="3"/><rect x="42" y="28" width="14" height="32" rx="3"/><rect x="63" y="12" width="14" height="48" rx="3"/><rect x="84" y="18" width="14" height="42" rx="3"/><rect x="105" y="2" width="14" height="58" rx="3"/></svg>');
    }} else {{
      medya.classList.add("rk", "rk-ikon");
      medya.insertAdjacentHTML("beforeend", '<svg class="rk-i" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">' + (AYAR.ikon[y.kategori] || AYAR.ikon["Sigorta"]) + '</svg>');
    }}
    if (one) {{ const b = document.createElement("span"); b.className = "rozet"; b.textContent = AYAR.one_cikan; medya.appendChild(b); }}
    const govde = document.createElement("div"); govde.className = "govde";
    const tag = document.createElement("span");
    tag.className = "tag " + (AYAR.etiket[y.kategori] || "t-sigorta");
    tag.textContent = y.kategori_ad;
    const h = document.createElement("h3");
    const ha = document.createElement("a"); ha.href = y.url; ha.textContent = y.baslik; h.appendChild(ha);
    const p = document.createElement("p"); p.textContent = y.ozet;
    const meta = document.createElement("div"); meta.className = "kart-meta";
    meta.textContent = y.tarih + " · " + y.dakika + " " + AYAR.dk;
    const act = document.createElement("div"); act.className = "actions";
    const more = document.createElement("a"); more.className = "more"; more.href = y.url; more.textContent = AYAR.devam;
    act.appendChild(more);
    if (y.linkedin) {{
      const li = document.createElement("a"); li.className = "li"; li.href = y.linkedin; li.target = "_blank"; li.rel = "noopener";
      li.innerHTML = LI + "LinkedIn"; li.setAttribute("aria-label", "LinkedIn");
      act.appendChild(li);
    }}
    govde.append(tag, h, p, meta, act);
    el.append(medya, govde);
    grid.appendChild(el);
  }});
}}
const kategoriler = [...new Map(yazilar.map(y => [y.kategori, y.kategori_ad])).entries()];
[["*", AYAR.tumu], ...kategoriler].forEach(([k, ad]) => {{
  const b = document.createElement("button");
  b.textContent = ad; if (k === secili) b.className = "on";
  b.onclick = () => {{ secili = k; [...filters.children].forEach(x => x.className = x === b ? "on" : ""); ciz(); }};
  filters.appendChild(b);
}});
ciz();
</script>
"""
    sayfa = (bas(t["site_baslik"], t["site_aciklama"], SITE + t["ana"], f"{SITE}/assets/{'og-en' if dil == 'en' else 'og'}.png?v=4", dil, SITE + karsi, ek=ld_html)
             + ust(dil, t["ana"], karsi) + govde + alt(dil) + script + "</body>\n</html>\n")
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
    for a, b in (("/", "/en/"), ("/ozgecmis/", "/en/cv/"), ("/hakkimda/", "/en/about/")):
        xml += url_xml(SITE + a, son, SITE + a, SITE + b) + url_xml(SITE + b, son, SITE + a, SITE + b)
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
    for f in ("style.css", "fonts.css"):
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

    site_haritasi(tr, en, en_esle)
    rss(tr, "tr")
    rss(en, "en")
    eksik = [y["dosya"] for y in tr if y["dosya"] not in en_esle]
    print(f"{len(tr)} Türkçe, {len(en)} İngilizce yazı derlendi." + (f" Çevirisi eksik: {', '.join(eksik)}" if eksik else ""))


if __name__ == "__main__":
    main()
