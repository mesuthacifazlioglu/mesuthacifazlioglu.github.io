# Mesut Hacıfazlıoğlu

Tedarik yönetimi, otomotiv, sigorta ve liderlik üzerine analizler.

Site: https://mesuthacifazlioglu.com

## Yazı ekleme (kontrol paneli)

1. https://app.pagescms.org adresine git, GitHub hesabınla giriş yap ve bu depoyu seç.
2. **Yazılar** > yeni yazı. Başlık, kategori, özet, (varsa) LinkedIn linki ve kapak görselini doldur, yazıyı yaz.
3. **Kaydet**. GitHub Actions siteyi otomatik derler, yazı 1-2 dakika içinde yayında olur.

Ana sayfadaki rakam kartları panelde **Rakam kartları** bölümünden güncellenir.

- Resimler `resimler/` klasörüne yüklenir; büyük resimler otomatik küçültülür.
- Videolar için YouTube linkini yazıda tek başına bir satıra yapıştır, oynatıcı olarak görünür.

## İngilizce sürüm

- İngilizce site: `/en/` (yazılar `/en/posts/<slug>/`, özgeçmiş `/en/cv/`).
- Bir yazının İngilizce çevirisi `icerik/en/` klasörüne **aynı dosya adıyla** konur (panelde "Posts (English)").
- Çevirisi olmayan yazılar yalnızca Türkçe sitede görünür; zamanlanmış görev her gece eksik çevirileri tamamlar.
- Çeviriler `veri/ceviri-sozlugu.md` dosyasındaki terim sözlüğüne uyar (ör. "prim üretimi" → "gross written premiums (GWP)").
- **Çeviri kuralı (sigorta terminolojisi):** Yazıların çoğu sigorta sektörü yazısıdır. İngilizce çeviri yapan her kişi veya görev, sigortacılık, hasar, servis ağı ve tedarik terimlerini birebir değil, uluslararası sigorta sektöründeki karşılıklarıyla çevirir. Önce `veri/ceviri-sozlugu.md` okunur; sözlükte olmayan bir sigorta terimi çıkarsa sektördeki yerleşik karşılığı kullanılır ve sözlüğe eklenir.
- Diğer diller için menüdeki dil seçici sayfayı Google Çeviri ile açar.

## Özgeçmiş

`veri/ozgecmis.yml` dosyasından iki sayfa üretilir: `/ozgecmis/` (Türkçe) ve `/en/cv/` (İngilizce).
İndirilebilir PDF'ler (`assets/Mesut-Hacifazlioglu-Ozgecmis.pdf`, `assets/Mesut-Hacifazlioglu-CV.pdf`)
özgeçmiş değiştiğinde yeniden üretilmelidir (sayfayı tarayıcıda açıp "PDF olarak yazdır" da yeterli).

## İstatistik

Ziyaretçi sayıları Cloudflare Web Analytics ile tutulur: Cloudflare paneli → Analytics & Logs → Web Analytics → mesuthacifazlioglu.com

## Tasarım

Görsel kimlik, renkler, yazı tipleri ve kaydırma kurgusu `tasarim/DESIGN.md` dosyasında anlatılır.
Stiller `assets/style.css`, davranışlar `assets/site.js`, sayfa şablonları `build.py` içindedir.

- Yazı listesi: `/yazilar/` ve `/en/posts/`. Konu sayfaları: `/yazilar/konu/<konu>/` ve `/en/posts/topic/<topic>/`.
- Yazının kaynakları en sona tek satır olarak eklenir: `*Kaynaklar: [ad](bağlantı), [ad](bağlantı).*` Bu satır ayrı bir kaynak kutusu olarak görünür.
- Bir yazı kategorisi dışında başka bir konu sayfasında da görünsün istenirse ön bilgiye `konular: [servis-agi]` eklenir
  (panelde "Ek konular"). Konular: sigorta, otomotiv, tedarik, servis-agi, liderlik, teknoloji.
- Veriler sayfası (`/veriler/`, `/en/data/`) ve ana sayfadaki kısa "Sektör verileri" özeti `veri/rakamlar.yml`, `veri/otomotiv.yml` ve `veri/piyasa.yml` dosyalarından üretilir.
- Veriler sayfasındaki **aylık karne** `veri/karne.yml` dosyasından üretilir (panelde "Aylık karne"). Her ay yeni bir kayıt eklenir; henüz açıklanmayan alan boş bırakılır. Son 12 ay gösterilir. Kartlar (`rakamlar.yml`, `otomotiv.yml`, `piyasa.yml`) ayrıca güncellenir.
- Yazı kapakları başlığı tekrar etmez; yazının ana rakamını, küçük bir grafiği ya da konu çizimini gösterir. Spec: `araclar/kapak-spec/<slug>.yml`, türler: `araclar/kapak.py`.
  Reel prim büyümesi ve hayat dışı payı bu rakamlardan hesaplanır; kart başlıklarının İngilizce adları
  ("Total GWP growth", "Non-life GWP", "Electrified share" gibi) hesap için kullanılır, değiştirilirse bu kelimeler korunmalıdır.

## Next.js sürümü

Site Next.js 16, React 19.2 ve TypeScript ile yeniden yazıldı (`src/`). İçerik, veri ve stil dosyaları aynıdır:
`icerik/`, `veri/`, `resimler/`, `assets/style.css`. Kontrol paneli de aynı şekilde çalışır.

**Geçiş tamamlanana kadar canlı siteyi hâlâ `build.py` ve GitHub Pages yayımlar.** Next.js sürümü sunucu
gerektirdiği için (`/api/*`, güvenlik başlıkları, görsel küçültme) GitHub Pages'te çalışmaz. Şablon değişikliği
geçişe kadar iki yerde de yapılmalıdır.

```
npm ci
npm run dev      # geliştirme, http://localhost:3000
npm test         # birim testleri
npm run build    # tip denetimi ve derleme
```

- `src/app/`: adresler, `/api/piyasa` (canlı kur, altın, BIST), `/api/abone` (bülten kaydı), RSS, site haritası
- `src/sayfalar/`: sayfalar, iki dil için ortak; `src/bilesenler/`: parçalar; `src/lib/`: içerik okuma, hesap, biçim
- `src/lib/metinler.ts`: arayüz metinleri (Türkçe ve İngilizce)
- `next.config.ts`: güvenlik başlıkları. Siteye yeni bir dış betik, çerçeve veya bağlantı eklenirse içerik politikasına da eklenmelidir.
- Ortam değişkeni `BUTTONDOWN_API_KEY` (yalnızca sunucuda, isteğe bağlı): tanımlıysa bülten kaydı `/api/abone` üzerinden
  yapılır. Tanımlı değilse form doğrudan Buttondown'a gönderilir.

## Teknik (canlı sürüm)

- `icerik/*.md`: yazılar (YAML ön bilgi + Markdown gövde)
- `veri/rakamlar.yml`: ana sayfadaki rakam kartları
- `build.py`: yazı sayfalarını, otomatik kapak görsellerini, özgeçmiş sayfalarını, site haritasını ve RSS'i üretir (`pip install markdown pyyaml pillow`)
- `.github/workflows/yayinla.yml`: her gönderimde derleyip GitHub Pages'e yayımlar
- `.pages.yml`: Pages CMS panel yapılandırması

## E-posta bülteni (haftalık özet)

- Her sayfanın altındaki abonelik kutusu aboneleri **Buttondown** listesine ekler (kullanıcı adı `veri/bulten.yml` içinde; `aktif: false` kutuyu gizler).
- Her pazartesi 09.00'da `.github/workflows/bulten.yml`, haftanın yeni Türkçe yazılarını tek e-postada gönderir (`araclar/bulten_gonder.py`). Yeni yazı yoksa e-posta atılmaz. Elle çalıştırınca varsayılan olarak yalnızca önizleme yazar.
- Bunun için GitHub deposunda **Settings → Secrets and variables → Actions → New repository secret** ile `BUTTONDOWN_API_KEY` tanımlı olmalı (Buttondown → Settings → API).
- Gönderilen yazılar `veri/bulten-gonderilenler.txt` dosyasında tutulur; aynı yazı iki kez gönderilmez. 14 günden eski yazılar için e-posta atılmaz.
- Aboneler İngilizce sayfadan gelirse `en`, Türkçe sayfadan gelirse `tr` etiketiyle kaydedilir.
