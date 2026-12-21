const KAYNAK = "https://finans.truncgil.com/v4/today.json";

export const PIYASA_KODLARI = ["USD", "EUR", "GRA", "XU100"] as const;
export type PiyasaKodu = (typeof PIYASA_KODLARI)[number];
export type PiyasaVerisi = Partial<Record<PiyasaKodu, { satis: number; degisim: number }>>;

/** Dış kaynaktan gelen yanıttan yalnızca beklenen, geçerli sayıları alır. */
export function piyasaAyikla(ham: unknown): PiyasaVerisi {
  const sonuc: PiyasaVerisi = {};
  if (typeof ham !== "object" || ham === null) return sonuc;
  for (const kod of PIYASA_KODLARI) {
    const x = (ham as Record<string, { Selling?: unknown; Change?: unknown } | undefined>)[kod];
    if (x?.Selling === undefined || x.Selling === null || x.Selling === "") continue;
    const satis = Number(x.Selling);
    const degisim = Number(x.Change ?? 0);
    if (Number.isFinite(satis) && satis > 0) sonuc[kod] = { satis, degisim: Number.isFinite(degisim) ? degisim : 0 };
  }
  return sonuc;
}

/** Derlemede ve ziyaretçinin tarayıcısında kullanılır. */
export async function piyasaGetir(cache: RequestCache): Promise<PiyasaVerisi> {
  const yanit = await fetch(KAYNAK, { cache, signal: AbortSignal.timeout(8000) });
  if (!yanit.ok) throw new Error(`Piyasa kaynağı ${yanit.status} döndü`);
  return piyasaAyikla(await yanit.json());
}
