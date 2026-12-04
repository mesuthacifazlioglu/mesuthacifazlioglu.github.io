#!/usr/bin/env python3
"""
Siteyi derler. Kullanım:  python3 build.py

YENİ YAZI EKLEMEK İÇİN:
  icerik/ klasörüne  YYYY-AA-GG-kisa-baslik.md  adında bir dosya ekle:

    ---
    baslik: Yazının başlığı
    kategori: Sigorta            (Sigorta, Mobilite, Tedarik, Liderlik, Pazarlama ...)
    ozet: Ana sayfadaki kartta görünecek 1-2 cümle.
    linkedin: https://www.linkedin.com/feed/update/urn:li:activity:.../   (yoksa boş bırak)
    sira: 1                (isteğe bağlı: aynı gün birden fazla yazı varsa büyük sayı üstte)
    ---

    Yazının tam metni. Paragraflar arasında boş satır bırak.
    - Tire ile başlayan satırlar madde olur.
    **iki yıldız** arası kalın olur.
    ## ile başlayan satır ara başlık olur.

  Sonra  python3 build.py  çalıştır. Betik:
    - her yazı için  yazilar/<kisa-baslik>/index.html  sayfasını üretir,
    - ana sayfadaki (index.html) yazı listesini günceller.
"""
import html, json, os, re, shutil

SITE = "https://mesuthacifazlioglu.github.io"
YAZAR = "Mesut Hacıfazlıoğlu"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
ETIKET = {"Sigorta": "t-sigorta", "Mobilite": "t-mobilite", "Tedarik": "t-tedarik",
          "Liderlik": "t-liderlik", "Pazarlama": "t-pazarlama"}
ROOT = os.path.dirname(os.path.abspath(__file__))

LI_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>')


def tarih_metni(iso):
    y, a, g = iso.split("-")
    return f"{int(g)} {AYLAR[int(a) - 1]} {y}"


def satir_ici(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[(.+?)\]\((https?://[^\s)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
    return t


def md_to_html(md):
    out, liste = [], []
    def bitir():
        if liste:
            out.append("<ul>" + "".join(f"<li>{x}</li>" for x in liste) + "</ul>")
            liste.clear()
    for blok in re.split(r"\n\s*\n", md.strip()):
        satirlar = [s.strip() for s in blok.strip().split("\n") if s.strip()]
        if all(s.startswith("- ") for s in satirlar):
            liste.extend(satir_ici(s[2:]) for s in satirlar)
            continue
        bitir()
        if len(satirlar) == 1 and satirlar[0].startswith("## "):
            out.append(f"<h2>{satir_ici(satirlar[0][3:])}</h2>")
        else:
            out.append("<p>" + "<br>".join(satir_ici(s) for s in satirlar) + "</p>")
    bitir()
    return "\n".join(out)


def oku(yol):
    metin = open(yol, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", metin, re.S)
    if not m:
        raise SystemExit(f"Ön bilgi (---) bulunamadı: {yol}")
    meta = {}
    for s in m.group(1).split("\n"):
        if ":" in s:
            k, v = s.split(":", 1)
            meta[k.strip()] = v.strip()
    ad = os.path.basename(yol)[:-3]
    meta["tarih"] = ad[:10]
    meta["slug"] = ad[11:]
    meta["govde"] = m.group(2)
    for k in ("baslik", "kategori", "ozet"):
        if not meta.get(k):
            raise SystemExit(f"'{k}' eksik: {yol}")
    return meta


def sayfa(y):
    e = lambda x: html.escape(x, quote=True)
    url = f"{SITE}/yazilar/{y['slug']}/"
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
<meta property="og:image" content="{SITE}/assets/og.png">
<meta property="article:published_time" content="{y['tarih']}">
<meta name="author" content="{YAZAR}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css">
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


def main():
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
              "linkedin": y.get("linkedin", "")} for y in yazilar]
    blok = "const yazilar = " + json.dumps(liste, ensure_ascii=False, indent=2) + ";"
    idx = os.path.join(ROOT, "index.html")
    s = open(idx, encoding="utf-8").read()
    s, n = re.subn(r"// YAZILAR-BASLA\n.*?// YAZILAR-BITIS",
                   lambda _: "// YAZILAR-BASLA\n" + blok + "\n// YAZILAR-BITIS", s, flags=re.S)
    if n != 1:
        raise SystemExit("index.html içinde YAZILAR-BASLA / YAZILAR-BITIS işaretleri bulunamadı")
    open(idx, "w", encoding="utf-8").write(s)
    print(f"{len(yazilar)} yazı derlendi.")


if __name__ == "__main__":
    main()
