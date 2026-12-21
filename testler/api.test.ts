import assert from "node:assert/strict";
import { test } from "node:test";
import { abonelikCoz, HizSiniri } from "../src/lib/abonelik.ts";
import { piyasaAyikla } from "../src/lib/piyasa.ts";

test("abonelik isteği doğrulanır", () => {
  assert.deepEqual(abonelikCoz({ eposta: " a@b.com ", dil: "tr" }), { eposta: "a@b.com", dil: "tr", tuzak: false });
  assert.equal(abonelikCoz({ eposta: "a@b.com", dil: "tr", website: "x" })?.tuzak, true);
  for (const kotu of [null, "a@b.com", {}, { eposta: "a@b", dil: "tr" }, { eposta: "a b@c.com", dil: "tr" }, { eposta: "a@b.com", dil: "de" }, { eposta: `${"a".repeat(260)}@b.com`, dil: "tr" }, { eposta: ["a@b.com"], dil: "tr" }]) {
    assert.equal(abonelikCoz(kotu), null);
  }
});

test("hız sınırı pencere dolunca reddeder, süre geçince açılır", () => {
  const s = new HizSiniri(2, 1000);
  assert.deepEqual([s.izinVar("a", 0), s.izinVar("a", 1), s.izinVar("a", 2), s.izinVar("b", 2), s.izinVar("a", 1500)], [true, true, false, true, true]);
});

test("piyasa yanıtından yalnızca beklenen geçerli sayılar alınır", () => {
  const ham = { USD: { Selling: 42.1, Change: 0.2 }, EUR: { Selling: "<b>" }, GRA: { Selling: "5986.45" }, BASKA: { Selling: 1 } };
  assert.deepEqual(piyasaAyikla(ham), { USD: { satis: 42.1, degisim: 0.2 }, GRA: { satis: 5986.45, degisim: 0 } });
  assert.deepEqual(piyasaAyikla("hata"), {});
});
