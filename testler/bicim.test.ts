import assert from "node:assert/strict";
import { test } from "node:test";
import { bicim, degerMetni, eksiMi, sayiEn, sayiTr, tarihMetni } from "../src/lib/bicim.ts";

test("yüzdeler Türkçe ve İngilizce yazım kuralına uyar", () => {
  assert.equal(bicim(27.83, "tr", { ondalik: 2 }), "+%27,83");
  assert.equal(bicim(27.83, "en", { ondalik: 2 }), "+27.83%");
  assert.equal(bicim(-1.7, "tr"), "\u2212%1,7");
  assert.equal(bicim(977818, "tr", { ondalik: 0, yuzde: false, isaret: false }), "977.818");
  assert.equal(bicim(1354.9, "en", { yuzde: false, isaret: false }), "1,354.9");
});

test("panelden gelen değerler tek yazıma çevrilir", () => {
  assert.equal(degerMetni("+27,83%", "tr"), "+%27,83");
  assert.equal(degerMetni("-%29,30", "tr"), "\u2212%29,30");
  assert.equal(degerMetni("-29.30%", "en"), "\u221229.30%");
  assert.equal(degerMetni("Ocak-Kasım", "tr"), "Ocak-Kasım");
  assert.ok(eksiMi("\u2212%5"));
  assert.ok(!eksiMi("%5"));
});

test("sayılar iki dilin yazımından okunur", () => {
  assert.equal(sayiEn("TRY 1.22 trn"), 1.22);
  assert.equal(sayiEn("977,818"), 977818);
  assert.equal(sayiTr("30,08"), 30.08);
  assert.equal(sayiTr("-%16,91"), -16.91);
  assert.equal(sayiTr(""), null);
});

test("tarih metni", () => {
  assert.equal(tarihMetni("2026-12-08", "tr"), "8 Aralık 2026");
  assert.equal(tarihMetni("2026-12-08", "en"), "December 8, 2026");
});
