import assert from "node:assert/strict";
import { test } from "node:test";
import { karsiYazi, slugla, yaziCoz, yazilar } from "../src/lib/icerik.ts";
import { govdeParcalari } from "../src/lib/markdown.ts";
import { sayfaBasligi } from "../src/lib/ustveri.ts";
import { karneAylari } from "../src/lib/veri.ts";

const yazi = (on: string, govde = "Metin.") => `---\n${on}\n---\n\n${govde}\n`;

test("depodaki bütün yazılar okunur, adresler tekrarsızdır", () => {
  for (const dil of ["tr", "en"] as const) {
    const liste = yazilar(dil);
    assert.ok(liste.length > 0);
    assert.equal(new Set(liste.map((y) => y.url)).size, liste.length);
    assert.deepEqual(liste.map((y) => y.tarih), liste.map((y) => y.tarih).sort().reverse());
  }
});

test("çeviri aynı dosya adıyla eşleşir", () => {
  const tr = yazilar("tr").find((y) => karsiYazi(y));
  assert.equal(tr && karsiYazi(tr)?.dosya, tr?.dosya);
});

test("slug Türkçe harfleri çevirir", () => assert.equal(slugla("Çığ, Öşü İĞ"), "cig-osu-ig"));

test("ön bilgi: eksik alan hata verir, İngilizce kategori adı tanınır", () => {
  assert.throws(() => yaziCoz("2026-01-01-a", yazi("baslik: A\nkategori: Sigorta"), "tr"), /'ozet' eksik/);
  assert.throws(() => yaziCoz("a", yazi("baslik: A"), "tr"), /YYYY-AA-GG/);
  const y = yaziCoz("2026-01-01-a-b", yazi("baslik: A\nkategori: Insurance\nozet: B\nkonular: [servis-agi]"), "en");
  assert.equal(y.kategori, "Sigorta");
  assert.equal(y.url, "/en/posts/a-b/");
  assert.deepEqual(y.konular, ["servis-agi"]);
});

test("ön bilgi: arama metinleri ve güncelleme tarihi isteğe bağlıdır", () => {
  const temel = "baslik: A\nkategori: Sigorta\nozet: B";
  const bos = yaziCoz("2026-01-01-a", yazi(temel), "tr");
  assert.deepEqual([bos.seoBaslik, bos.seoOzet, bos.guncelleme], ["", "", "2026-01-01"]);
  const dolu = yaziCoz("2026-01-01-a", yazi(`${temel}\nseo_baslik: "C: d"\nguncelleme: 2026-02-03`), "tr");
  assert.deepEqual([dolu.seoBaslik, dolu.guncelleme], ["C: d", "2026-02-03"]);
  assert.throws(() => yaziCoz("2026-01-01-a", yazi(`${temel}\nguncelleme: dün`), "tr"), /guncelleme/);
});

test("uzun başlığa ad eklenmez", () => {
  assert.equal(sayfaBasligi("Kısa"), "Kısa | Mesut Hacıfazlıoğlu");
  assert.equal(sayfaBasligi("x".repeat(60)), "x".repeat(60));
});

test("gövde: grafik, video, kaynak satırı, dış bağlantı", async () => {
  const md = [
    "Giriş [site](https://example.com).",
    "```grafik\ntip: line\netiketler: [A, B]\nseriler:\n  - ad: S\n    degerler: [1, -2.5]\n```",
    "https://youtu.be/abcdefghijk",
    "*Kaynaklar: [TSB](https://www.tsb.org.tr/).*",
  ].join("\n\n");
  const p = await govdeParcalari(md);
  assert.deepEqual(p.map((x) => x.tur), ["html", "grafik", "video", "html"]);
  assert.ok(p[0].tur === "html" && p[0].html.includes('target="_blank" rel="noopener"'));
  assert.ok(p[1].tur === "grafik" && p[1].grafik.tip === "line" && p[1].grafik.seriler[0].degerler[1] === -2.5);
  assert.ok(p[2].tur === "video" && p[2].id === "abcdefghijk");
  assert.ok(p[3].tur === "html" && p[3].html.includes('class="kaynakca"'));
});

test("karne: boş alan null kalır, reel değişim hesaplanır, son 12 ay alınır", () => {
  const aylar = karneAylari([{ ay: "2026-02", prim_artis: 30, tufe_yillik: 30 }, { ay: "2026-01" }, { ay: "bozuk" }]);
  assert.deepEqual(aylar.map((x) => x.ay), [1, 2]);
  assert.equal(aylar[0].reel, null);
  assert.equal(aylar[1].reel, 0);
  assert.equal(karneAylari(Array.from({ length: 14 }, (_, i) => ({ ay: `${2025 + Math.floor(i / 12)}-${(i % 12) + 1}` }))).length, 12);
});
