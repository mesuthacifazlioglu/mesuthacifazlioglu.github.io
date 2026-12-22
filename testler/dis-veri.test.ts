import assert from "node:assert/strict";
import { test } from "node:test";
import { BUYUK_BOYLAR, KUCUK_BOYLAR } from "../src/lib/gorselBoyutlari.ts";
import gorselYukleyici from "../src/lib/gorselYukleyici.ts";
import { piyasaAyikla, piyasaGetir } from "../src/lib/piyasa.ts";

test("piyasa yanıtından yalnızca beklenen geçerli sayılar alınır", () => {
  const ham = { USD: { Selling: 42.1, Change: 0.2 }, EUR: { Selling: "<b>" }, GRA: { Selling: "5986.45" }, BASKA: { Selling: 1 } };
  const beklenen = { USD: { satis: 42.1, degisim: 0.2 }, GRA: { satis: 5986.45, degisim: 0 } };
  assert.deepEqual(piyasaAyikla(JSON.stringify(ham)), beklenen);
  assert.deepEqual(piyasaAyikla(JSON.stringify(ham, null, 2)), beklenen);
  assert.deepEqual(piyasaAyikla("hata"), {});
});

test("ortasından kesilmiş piyasa yanıtında tam gelen kalemler okunur, yarım kalan alınmaz", () => {
  const kesik = '{"Update_Date":"2026-12-22","USD":{"Buying":51.4,"Selling":51.48,"Change":0.05},"GRA":{"Type":"Gold","Selling":59';
  assert.deepEqual(piyasaAyikla(kesik), { USD: { satis: 51.48, degisim: 0.05 } });
});

test("görsel adresi derlemede üretilen kopyayı gösterir, küçültülemeyen türler olduğu gibi kalır", () => {
  assert.equal(gorselYukleyici({ src: "/resimler/a b.JPG", width: 640 }), "/gorsel/resimler/a b.JPG-640.webp");
  assert.equal(gorselYukleyici({ src: "/resimler/c.svg", width: 640 }), "/resimler/c.svg");
  const boylar = [...KUCUK_BOYLAR, ...BUYUK_BOYLAR];
  assert.deepEqual(boylar, [...boylar].sort((a, b) => a - b));
});

test("piyasa kaynağı hata verirse yeniden denenir, üçüncü hatadan sonra vazgeçilir", async (t) => {
  let sayi = 0;
  const sahte = t.mock.method(globalThis, "fetch", async () => {
    if (++sayi < 3) throw new TypeError("fetch failed");
    return new Response('{"USD":{"Selling":51.48,"Change":0.05}}');
  });
  assert.deepEqual(await piyasaGetir("no-store", 0), { USD: { satis: 51.48, degisim: 0.05 } });
  sayi = -9;
  await assert.rejects(piyasaGetir("no-store", 0));
  assert.equal(sahte.mock.callCount(), 6);
});
