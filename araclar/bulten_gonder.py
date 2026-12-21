"""Haftalık bülten: haftanın yeni yazılarını tek e-postada abonelere gönderir (Buttondown API).

feed.xml'deki yazıları veri/bulten-gonderilenler.txt ile karşılaştırır; listede olmayan ve son
`en_fazla_gun` gün içinde yayımlanmış yazıları tek özette toplar. Yeni yazı yoksa e-posta atılmaz.
.github/workflows/bulten.yml her pazartesi çalıştırır.

- BUTTONDOWN_API_KEY ortam değişkeni (GitHub Secret) yoksa hiçbir şey yapmaz.
- Liste dosyası hiç yoksa (ilk çalışma) mevcut yazıları "gönderildi" sayar, e-posta atmaz.
- KURU=1 yalnızca ne göndereceğini yazar; e-posta atmaz, listeyi değiştirmez.
- ORNEK=1 da KURU gibidir, ama gönderilmiş yazıları da katar; bültenin görünüşünü denemek içindir.
"""
import json, os, re, sys, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LISTE = os.path.join(ROOT, "veri", "bulten-gonderilenler.txt")
SITE = "https://mesuthacifazlioglu.com"


def yazilar():
    agac = ET.parse(os.path.join(ROOT, "feed.xml"))
    for it in agac.getroot().iter("item"):
        yield {
            "baslik": it.findtext("title", "").strip(),
            "url": it.findtext("link", "").strip(),
            "ozet": it.findtext("description", "").strip(),
            "kategori": it.findtext("category", "").strip(),
            "tarih": parsedate_to_datetime(it.findtext("pubDate")),
        }


def kapak(url):
    yol = os.path.join(ROOT, url.replace(SITE, "").strip("/"), "index.html")
    if not os.path.exists(yol):
        return ""
    m = re.search(r'property="og:image" content="([^"]+)"', open(yol, encoding="utf-8").read())
    return m.group(1) if m else ""


def konu(yeni):
    ilk = yeni[0]["baslik"].rstrip(".")
    return ilk if len(yeni) == 1 else f"Haftanın yazıları: {ilk}"


def govde(yeni):
    """En yeni yazı kapağıyla öne çıkar, diğerleri başlık ve özetle sıralanır."""
    ilk, digerleri = yeni[0], yeni[1:]
    resim = kapak(ilk["url"])
    parcalar = []
    if resim:
        parcalar.append(f"[![]({resim})]({ilk['url']})")
    parcalar += [f"## [{ilk['baslik']}]({ilk['url']})", ilk["ozet"], f"[**Yazının tamamını oku**]({ilk['url']})"]
    if digerleri:
        parcalar += ["---", "**Bu hafta ayrıca**"]
        for y in digerleri:
            parcalar += [f"### [{y['baslik']}]({y['url']})", y["ozet"]]
    parcalar += ["---", f"Güncel sektör rakamları: [aylık karne]({SITE}/veriler/)",
                 f"Bu e-postayı [{SITE.replace('https://', '')}]({SITE}) haftalık bültenine abone olduğun için aldın."]
    return "\n\n".join(parcalar)


def gonder(anahtar, yeni):
    veri = json.dumps({"subject": konu(yeni), "body": govde(yeni), "status": "about_to_send"}).encode()
    istek = urllib.request.Request(
        "https://api.buttondown.com/v1/emails", data=veri, method="POST",
        headers={"Authorization": f"Token {anahtar}", "Content-Type": "application/json",
                 "X-Buttondown-Live-Dangerously": "true"})
    with urllib.request.urlopen(istek, timeout=30) as r:
        return r.status


def baglanti_kontrol(anahtar):
    istek = urllib.request.Request("https://api.buttondown.com/v1/subscribers?page_size=1",
                                   headers={"Authorization": f"Token {anahtar}"})
    with urllib.request.urlopen(istek, timeout=30) as r:
        veri = json.load(r)
    print(f"Buttondown bağlantısı tamam. Abone sayısı: {veri.get('count', '?')}")


def main():
    ayar = yaml.safe_load(open(os.path.join(ROOT, "veri", "bulten.yml"), encoding="utf-8")) or {}
    if ayar.get("aktif") is False:
        print("Bülten kapalı (veri/bulten.yml: aktif: false).")
        return
    hepsi = list(yazilar())
    if not os.path.exists(LISTE):
        open(LISTE, "w", encoding="utf-8").write("\n".join(y["url"] for y in hepsi) + "\n")
        print(f"İlk çalışma: {len(hepsi)} mevcut yazı gönderildi sayıldı, e-posta atılmadı.")
        return
    anahtar = os.environ.get("BUTTONDOWN_API_KEY", "").strip()
    ornek = os.environ.get("ORNEK") == "1"
    kuru = ornek or os.environ.get("KURU") == "1"
    if not anahtar and not kuru:
        print("BUTTONDOWN_API_KEY tanımlı değil; e-posta gönderilmedi.")
        return
    gonderilen = {s.strip() for s in open(LISTE, encoding="utf-8") if s.strip()}
    simdi = datetime.now(timezone.utc)
    sinir = simdi - timedelta(days=int(ayar.get("en_fazla_gun", 14)))
    bekleyen = [y for y in hepsi if ornek or y["url"] not in gonderilen]
    yeni = sorted((y for y in bekleyen if sinir <= y["tarih"] <= simdi + timedelta(hours=15)),
                  key=lambda y: y["tarih"], reverse=True)
    if kuru:
        print(f"[KURU] Konu: {konu(yeni)}\n\n{govde(yeni)}" if yeni else "Gönderilecek yeni yazı yok.")
        return
    try:
        baglanti_kontrol(anahtar)
        if yeni:
            print(f"Gönderildi ({gonder(anahtar, yeni)}): {konu(yeni)}")
        else:
            print("Gönderilecek yeni yazı yok.")
    except Exception as hata:  # liste değişmez; yazılar bir sonraki bültende yeniden denenir
        print(f"HATA, bülten gönderilemedi: {hata}", file=sys.stderr)
        sys.exit(1)
    gonderilen |= {y["url"] for y in yeni}
    gonderilen |= {y["url"] for y in bekleyen if y["tarih"] < sinir}  # çok eski yazılar e-postasız işaretlenir
    open(LISTE, "w", encoding="utf-8").write("\n".join(sorted(gonderilen)) + "\n")


if __name__ == "__main__":
    main()
