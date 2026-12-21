import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { load } from "js-yaml";
import { degerMetni, sayiEn, sayiTr } from "./bicim.ts";
import type { Dil } from "./metinler.ts";

/** veri/ klasöründeki bir YAML dosyasını okur; dosya yoksa undefined döner. */
export function yamlOku<T>(dosya: string): T | undefined {
  const yol = path.join(process.cwd(), "veri", dosya);
  return existsSync(yol) ? (load(readFileSync(yol, "utf8")) as T) : undefined;
}

type Kart = Partial<Record<"baslik" | "baslik_en" | "deger" | "deger_en" | "aciklama" | "aciklama_en", string>>;

interface KartDosyasi {
  kartlar?: Kart[];
  kaynak?: string;
  kaynak_en?: string;
}

export interface Enflasyon {
  aylik?: string;
  yillik?: string;
  donem?: string;
  donem_en?: string;
}

/** Bir kartın seçilen dildeki, gösterime hazır hali. */
export interface KartMetni {
  baslik: string;
  deger: string;
  aciklama: string;
}

export interface SektorVerisi {
  buyume?: KartMetni;
  buyumeHayatDisi?: KartMetni;
  tutar?: KartMetni;
  tutarHayatDisi?: KartMetni;
  satisAy?: KartMetni;
  satisYil?: KartMetni;
  elektrifiye?: KartMetni;
  sigortaKaynak: string;
  otomotivKaynak: string;
  enflasyon: Enflasyon;
  /** Reel büyüme hesabı; prim artışı ve enflasyon birlikte varsa dolar. */
  reel?: { nominal: number; nominalOndalik: number; tufe: number; reel: number };
  hayatDisiPay?: number;
  elektrifiyePay?: number;
}

function secim(kayit: object | undefined, alan: string, dil: Dil): string {
  const k = (kayit ?? {}) as Record<string, unknown>;
  const en = dil === "en" ? k[`${alan}_en`] : undefined;
  return degerMetni(String((en === "" ? undefined : en) ?? k[alan] ?? ""), dil);
}

/** İki yüzde değişimden enflasyondan arındırılmış değişimi hesaplar. */
export function reelDegisim(nominal: number, enflasyon: number): number {
  return ((1 + nominal / 100) / (1 + enflasyon / 100) - 1) * 100;
}

/** Kartları İngilizce başlıklarındaki anahtar kelimelerden tanır ve türetilmiş rakamları hesaplar. */
export function sektorVerisi(dil: Dil): SektorVerisi {
  const sigorta = yamlOku<KartDosyasi>("rakamlar.yml") ?? {};
  const otomotiv = yamlOku<KartDosyasi>("otomotiv.yml") ?? {};
  const enflasyon = yamlOku<{ enflasyon?: Enflasyon }>("piyasa.yml")?.enflasyon ?? {};

  const ham: Partial<Record<keyof SektorVerisi, Kart>> = {};
  for (const kart of sigorta.kartlar ?? []) {
    const b = String(kart.baslik_en ?? "").toLowerCase();
    const hayatDisi = b.includes("non");
    if (b.includes("growth")) ham[hayatDisi ? "buyumeHayatDisi" : "buyume"] = kart;
    else if (b.includes("gwp") || b.includes("premium")) ham[hayatDisi ? "tutarHayatDisi" : "tutar"] = kart;
  }
  for (const kart of otomotiv.kartlar ?? []) {
    const b = String(kart.baslik_en ?? "").toLowerCase();
    if (b.includes("electrif")) ham.elektrifiye = kart;
    else if (b.includes("jan")) ham.satisYil = kart;
    else if (b.includes("sales")) ham.satisAy ??= kart;
  }

  const metin = (kart?: Kart): KartMetni | undefined =>
    kart && { baslik: secim(kart, "baslik", dil), deger: secim(kart, "deger", dil), aciklama: secim(kart, "aciklama", dil) };

  const sonuc: SektorVerisi = {
    buyume: metin(ham.buyume),
    buyumeHayatDisi: metin(ham.buyumeHayatDisi),
    tutar: metin(ham.tutar),
    tutarHayatDisi: metin(ham.tutarHayatDisi),
    satisAy: metin(ham.satisAy),
    satisYil: metin(ham.satisYil),
    elektrifiye: metin(ham.elektrifiye),
    sigortaKaynak: secim(sigorta, "kaynak", dil),
    otomotivKaynak: secim(otomotiv, "kaynak", dil),
    enflasyon,
  };

  const nominal = sayiEn(ham.buyume?.deger_en);
  const tufe = sayiTr(enflasyon.yillik);
  if (nominal !== null && tufe !== null) {
    const nominalOndalik = /\.(\d+)/.exec(String(ham.buyume?.deger_en))?.[1].length ?? 0; // kaynaktaki basamak sayısı
    sonuc.reel = { nominal, nominalOndalik, tufe, reel: reelDegisim(nominal, tufe) };
  }
  const toplam = sayiEn(ham.tutar?.deger_en);
  const hayatDisi = sayiEn(ham.tutarHayatDisi?.deger_en);
  if (toplam && hayatDisi && hayatDisi > 0 && hayatDisi < toplam) sonuc.hayatDisiPay = (hayatDisi / toplam) * 100;
  const pay = sayiEn(ham.elektrifiye?.deger_en);
  if (pay !== null && pay >= 0 && pay <= 100) sonuc.elektrifiyePay = pay;
  return sonuc;
}

export function donemMetni(enf: Enflasyon, dil: Dil): string {
  return (dil === "en" && enf.donem_en) || enf.donem || "";
}

/* ---------- Aylık karne ---------- */

const KARNE_ALANLARI = [
  "prim_toplam",
  "prim_artis",
  "tufe_aylik",
  "tufe_yillik",
  "arac",
  "arac_gecen_yil",
  "hibrit",
  "elektrikli",
] as const;

type KarneAlani = (typeof KARNE_ALANLARI)[number];

export type KarneAyi = Record<KarneAlani | "reel" | "elektrifiye" | "arac_degisim", number | null> & { yil: number; ay: number };

/** Son 12 ay, eskiden yeniye. Boş ya da okunamayan alan null olur ve boş gösterilir. */
export function karneAylari(kayitlar = yamlOku<{ aylar?: Record<string, unknown>[] }>("karne.yml")?.aylar ?? []): KarneAyi[] {
  const aylar: KarneAyi[] = [];
  for (const kayit of kayitlar) {
    const m = /^(\d{4})-(\d{1,2})$/.exec(String(kayit.ay ?? "").trim());
    const ay = Number(m?.[2]);
    if (!m || ay < 1 || ay > 12) {
      console.warn(`Uyarı: karne.yml içinde ay okunamadı: ${String(kayit.ay)}`);
      continue;
    }
    const d = Object.fromEntries(
      KARNE_ALANLARI.map((a) => [a, typeof kayit[a] === "number" ? kayit[a] : sayiTr(kayit[a])]),
    ) as Record<KarneAlani, number | null>;
    aylar.push({
      ...d,
      yil: Number(m[1]),
      ay,
      reel: d.prim_artis !== null && d.tufe_yillik !== null ? reelDegisim(d.prim_artis, d.tufe_yillik) : null,
      elektrifiye: d.hibrit !== null && d.elektrikli !== null ? d.hibrit + d.elektrikli : null,
      arac_degisim: d.arac && d.arac_gecen_yil ? (d.arac / d.arac_gecen_yil - 1) * 100 : null,
    });
  }
  return aylar.sort((a, b) => a.yil - b.yil || a.ay - b.ay).slice(-12);
}
