"""Yeni yazılar için abonelere e-posta gönderir (Buttondown API).

feed.xml'deki yazıları veri/bulten-gonderilenler.txt ile karşılaştırır; listede olmayan
ve son `en_fazla_gun` gün içinde yayımlanmış her yazı için bir e-posta gönderir.

- BUTTONDOWN_API_KEY ortam değişkeni (GitHub Secret) yoksa hiçbir şey yapmaz.
- Liste dosyası hiç yoksa (ilk çalışma) mevcut yazıları "gönderildi" sayar, e-posta atmaz.
- KURU=1 ile çalıştırılırsa yalnızca ne göndereceğini yazar.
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


def govde(y):
    resim = kapak(y["url"])
    parcalar = []
    if resim:
        parcalar.append(f"[![{y['baslik']}]({resim})]({y['url']})")
    if y["kategori"]:
        parcalar.append(f"**{y['kategori']}**")
    parcalar.append(y["ozet"])
    parcalar.append(f"[**Yazının tamamını oku →**]({y['url']})")
    parcalar.append("---")
    parcalar.append(f"Bu e-postayı [{SITE.replace('https://', '')}]({SITE}) adresindeki "
                    "yeni yazı bildirimlerine abone olduğun için aldın.")
    return "\n\n".join(parcalar)


def gonder(anahtar, y):
    veri = json.dumps({"subject": y["baslik"], "body": govde(y), "status": "about_to_send"}).encode()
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
    kuru = os.environ.get("KURU") == "1"
    if not anahtar and not kuru:
        print("BUTTONDOWN_API_KEY tanımlı değil; e-posta gönderilmedi.")
        return
    gonderilen = {s.strip() for s in open(LISTE, encoding="utf-8") if s.strip()}
    sinir = datetime.now(timezone.utc) - timedelta(days=int(ayar.get("en_fazla_gun", 7)))
    simdi = datetime.now(timezone.utc)
    yeni = [y for y in hepsi if y["url"] not in gonderilen and sinir <= y["tarih"] <= simdi + timedelta(hours=15)]
    eski = [y for y in hepsi if y["url"] not in gonderilen and y not in yeni and y["tarih"] < sinir]
    if anahtar:
        try:
            baglanti_kontrol(anahtar)
        except Exception as hata:
            print(f"HATA: Buttondown API anahtarı çalışmıyor: {hata}", file=sys.stderr)
            sys.exit(1)
    if not yeni:
        print("Gönderilecek yeni yazı yok.")
    for y in reversed(yeni):  # eskiden yeniye
        if kuru:
            print(f"[KURU] Gönderilecek: {y['baslik']}\n{govde(y)}\n")
            continue
        try:
            print(f"Gönderildi ({gonder(anahtar, y)}): {y['baslik']}")
        except Exception as hata:  # bir yazı hata verirse diğerlerini engellemesin
            print(f"HATA, gönderilemedi: {y['baslik']}: {hata}", file=sys.stderr)
            continue
        gonderilen.add(y["url"])
    for y in eski:  # çok eski yazılar e-postasız işaretlenir
        gonderilen.add(y["url"])
    if not kuru:
        open(LISTE, "w", encoding="utf-8").write("\n".join(sorted(gonderilen)) + "\n")


if __name__ == "__main__":
    main()
