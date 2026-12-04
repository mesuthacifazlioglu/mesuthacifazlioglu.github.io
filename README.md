# Mesut Hacıfazlıoğlu

Sigorta, tedarik ve mobilite üzerine analizler.

Site: https://mesuthacifazlioglu.github.io

## Yazı ekleme (kontrol paneli)

1. https://app.pagescms.org adresine git, GitHub hesabınla giriş yap ve bu depoyu seç.
2. **Yazılar** > yeni yazı. Başlık, kategori, özet, (varsa) LinkedIn linki ve kapak görselini doldur, yazıyı yaz.
3. **Kaydet**. GitHub Actions siteyi otomatik derler, yazı 1-2 dakika içinde yayında olur.

Ana sayfadaki rakam kartları panelde **Rakam kartları** bölümünden güncellenir.

- Resimler `resimler/` klasörüne yüklenir; büyük resimler otomatik küçültülür.
- Videolar için YouTube linkini yazıda tek başına bir satıra yapıştır, oynatıcı olarak görünür.

## Teknik

- `icerik/*.md`: yazılar (YAML ön bilgi + Markdown gövde)
- `veri/rakamlar.yml`: ana sayfadaki rakam kartları
- `build.py`: yazı sayfalarını ve ana sayfa listesini üretir (`pip install markdown pyyaml pillow`)
- `.github/workflows/yayinla.yml`: her gönderimde derleyip GitHub Pages'e yayımlar
- `.pages.yml`: Pages CMS panel yapılandırması
