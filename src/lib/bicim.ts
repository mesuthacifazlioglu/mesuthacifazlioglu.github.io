import type { Dil } from "./metinler.ts";

const AYLAR: Record<Dil, readonly string[]> = {
  tr: ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"],
  en: ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
};

export const EKSI = "\u2212";

export function ayAdi(ay: number, dil: Dil): string {
  return AYLAR[dil][ay - 1] ?? "";
}

/** "2026-12-18" -> "18 Aralık 2026" / "December 18, 2026" */
export function tarihMetni(iso: string, dil: Dil): string {
  const [yil, ay, gun] = iso.split("-").map(Number);
  return dil === "tr" ? `${gun} ${ayAdi(ay, dil)} ${yil}` : `${ayAdi(ay, dil)} ${gun}, ${yil}`;
}

interface BicimSecenek {
  ondalik?: number;
  yuzde?: boolean;
  isaret?: boolean;
}

/** Sayıyı sitenin yazım kuralıyla biçimler: tr "+%27,83", en "+27.83%". */
export function bicim(deger: number, dil: Dil, { ondalik = 1, yuzde = true, isaret = true }: BicimSecenek = {}): string {
  const [tam, kesir] = Math.abs(deger).toFixed(ondalik).split(".");
  const [binlik, virgul] = dil === "tr" ? [".", ","] : [",", "."];
  const govde = tam.replace(/\B(?=(\d{3})+(?!\d))/g, binlik) + (kesir ? virgul + kesir : "");
  const on = deger < 0 ? EKSI : isaret && deger > 0 ? "+" : "";
  if (!yuzde) return on + govde;
  return dil === "tr" ? `${on}%${govde}` : `${on}${govde}%`;
}

function oku(metin: unknown, desen: RegExp, sadelestir: (s: string) => string): number | null {
  const m = desen.exec(String(metin ?? ""));
  if (!m) return null;
  const v = Number(sadelestir(m[2]));
  if (Number.isNaN(v)) return null;
  return m[1] === "-" || m[1] === EKSI ? -v : v;
}

/** "+27.83%" -> 27.83, "TRY 1.22 trn" -> 1.22, "977,818" -> 977818 */
export function sayiEn(metin: unknown): number | null {
  return oku(metin, /([-+\u2212]?)\s*(\d[\d,]*(?:\.\d+)?)/, (s) => s.replaceAll(",", ""));
}

/** "30,08" -> 30.08, "-%16,91" -> -16.91, "977.818" -> 977818 */
export function sayiTr(metin: unknown): number | null {
  return oku(metin, /([-+\u2212]?)\s*%?\s*(\d[\d.]*(?:,\d+)?)/, (s) => s.replaceAll(".", "").replace(",", "."));
}

/** Panelden gelen değerlerde yüzde ve eksi yazımını tek biçime getirir: tr "+27,83%" -> "+%27,83". */
export function degerMetni(metin: string, dil: Dil): string {
  const s = dil === "tr" ? metin.replace(/(?<![\d%.,])(\d[\d.,]*)\s?%/g, "%$1") : metin;
  return s.replace(/(?<![\p{L}\p{N}_%])-(?=%?\d)/gu, EKSI);
}

export function eksiMi(metin: string): boolean {
  return /^\s*[-\u2212]/.test(metin);
}
