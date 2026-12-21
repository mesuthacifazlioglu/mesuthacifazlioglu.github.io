// Yayından sonra yeni ve güncellenen adresleri IndexNow ile Bing'e ve protokolü kullanan diğer arama motorlarına bildirir.
// Varsayılan: site haritasında son iki günde değişmiş görünen sayfalar. "hepsi" ile bütün adresler gönderilir.
// Anahtar gizli değildir: arama motoru, alan adının sahibi olduğumuzu /indexnow.txt dosyasından doğrular.
import { readFile } from "node:fs/promises";

const GUN = 24 * 60 * 60 * 1000;
const hepsi = process.argv.includes("hepsi");
const kuru = process.argv.includes("kuru");

const harita = await readFile("out/sitemap.xml", "utf8");
const sinir = new Date(Date.now() - 2 * GUN).toISOString().slice(0, 10);
const adresler = [...harita.matchAll(/<url>([\s\S]*?)<\/url>/g)]
  .map(([, kayit]) => ({ url: /<loc>(.*?)<\/loc>/.exec(kayit)?.[1], tarih: /<lastmod>(.*?)<\/lastmod>/.exec(kayit)?.[1] ?? "" }))
  .filter(({ url, tarih }) => url && (hepsi || tarih >= sinir))
  .map(({ url }) => url);

if (!adresler.length) {
  console.log("IndexNow: bildirilecek yeni sayfa yok.");
} else if (kuru) {
  console.log(adresler.join("\n"));
} else {
  const { host, origin } = new URL(adresler[0]);
  const yanit = await fetch("https://api.indexnow.org/indexnow", {
    method: "POST",
    headers: { "Content-Type": "application/json; charset=utf-8" },
    body: JSON.stringify({
      host,
      key: (await readFile("indexnow.txt", "utf8")).trim(),
      keyLocation: `${origin}/indexnow.txt`,
      urlList: adresler,
    }),
    signal: AbortSignal.timeout(30_000),
  });
  console.log(`IndexNow: ${adresler.length} adres, yanıt ${yanit.status}`);
  if (!yanit.ok) throw new Error(await yanit.text());
}
