import assert from "node:assert/strict";
import { test } from "node:test";
import { BUYUK_BOYLAR, KUCUK_BOYLAR } from "../src/lib/gorselBoyutlari.ts";
import gorselYukleyici from "../src/lib/gorselYukleyici.ts";
import { piyasaAyikla } from "../src/lib/piyasa.ts";

test("piyasa yanıtından yalnızca beklenen geçerli sayılar alınır", () => {
  const ham = { USD: { Selling: 42.1, Change: 0.2 }, EUR: { Selling: "<b>" }, GRA: { Selling: "5986.45" }, BASKA: { Selling: 1 } };
  assert.deepEqual(piyasaAyikla(ham), { USD: { satis: 42.1, degisim: 0.2 }, GRA: { satis: 5986.45, degisim: 0 } });
  assert.deepEqual(piyasaAyikla("hata"), {});
});

test("görsel adresi derlemede üretilen kopyayı gösterir, küçültülemeyen türler olduğu gibi kalır", () => {
  assert.equal(gorselYukleyici({ src: "/resimler/a b.JPG", width: 640 }), "/gorsel/resimler/a b.JPG-640.webp");
  assert.equal(gorselYukleyici({ src: "/resimler/c.svg", width: 640 }), "/resimler/c.svg");
  const boylar = [...KUCUK_BOYLAR, ...BUYUK_BOYLAR];
  assert.deepEqual(boylar, [...boylar].sort((a, b) => a - b));
});
