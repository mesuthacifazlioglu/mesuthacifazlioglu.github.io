# Kart görseli rehberi (Claude görevleri için)

Ana sayfadaki her yazı kartının üst kısmında bir görsel bulunur. Önceliğe göre:

1. **kapak** alanı doluysa o görsel kullanılır (kartta, yazının başında ve paylaşım önizlemesinde).
2. Yoksa **rakam** + **rakam_aciklama** alanları "rakam kapağı" olarak çizilir (büyük puntolu anahtar rakam).
3. İkisi de yoksa kategori ikonu görünür. Bunu bırakma: Mesut, verisi olmayan yazılara her zaman bir illüstrasyon kapak istiyor.

## Hangisi ne zaman

- Yazıda çarpıcı, doğrulanmış tek bir rakam varsa: `rakam` ve `rakam_aciklama` doldur. Türkçe biçim: "+%43,8", "%69", "-%29,3", "1 trilyon $", "2'de 1". İngilizce dosyada: "+43.8%", "69%", "-29.3%", "$1 trillion", "1 in 2". Açıklama tek satır, en fazla ~50 karakter. Değerleri çift tırnak içine al.
- Net bir rakam yoksa: illüstrasyon kapak üret ve `kapak: /resimler/<slug>-kapak.jpg` olarak hem Türkçe hem İngilizce dosyaya yaz. Mesut'a ayrıca onay sorma.

## İllüstrasyon kapak nasıl üretilir

- SVG olarak çiz, 1600x900. Örnekler: araclar/kapak-ornekleri/togg-kapak.svg ve ambalaj-kapak.svg. Aynı dili kullan:
  - Arka plan: lacivert gradyan (#0d3766 → #051c35), 40 px silik ızgara, kategori renginde yumuşak ışık halesi.
  - Kategori renkleri: Sigorta #3fd0a0, Otomotiv #a99ff0, Tedarik #f5b85c, Liderlik #f08aa8, Pazarlama #7cc0f5, Ekonomi #e3dd6a, Teknoloji #62d6e3.
  - Düz (flat) vektör nesneler, hafif gradyan ve gölge (feDropShadow), alt kısımda bir zemin/raf çizgisi.
  - Konuyu 1 ana nesne + 2-3 yardımcı öğeyle anlat (ör. araç + şarj ünitesi + "%?" etiketi + takvim).
- Dil bağımsız olsun: kelime yazma; yalnızca rakam ve simge (%, ?, 31/12 gibi) kullan. Aynı görsel İngilizce sitede de kullanılır.
- Marka logosu, gerçek ürün tasarımı, tanınabilir karakter, gerçek kişi ve telifli görsel YOK. Genel nesneler kullan.
- Dönüştürme: fontlar için `mkdir -p ~/.fonts && cp araclar/fonts/*.otf ~/.fonts/ && fc-cache -f`, sonra `rsvg-convert -w 1600 kapak.svg -o kapak.png` ve Pillow ile JPEG'e çevir (quality 88): resimler/<slug>-kapak.jpg. SVG'yi depoya koyma, sadece JPG.
- Kaydetmeden önce PNG'yi açıp kontrol et: hiçbir öğe kesilmemeli, üst üste binmemeli.
