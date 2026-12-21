import { yamlOku } from "./veri.ts";

/** Bülten açıksa Buttondown abonelik formunun adresi. */
export function bultenAdresi(): string | null {
  const ayar = yamlOku<{ buttondown_kullanici?: string; aktif?: boolean }>("bulten.yml") ?? {};
  const kullanici = String(ayar.buttondown_kullanici ?? "").trim();
  if (!kullanici || ayar.aktif === false) return null;
  return `https://buttondown.com/api/emails/embed-subscribe/${encodeURIComponent(kullanici)}`;
}
