const KAYNAK = "https://finans.truncgil.com/v4/today.json";

export const PIYASA_KODLARI = ["USD", "EUR", "GRA", "XU100"] as const;
export type PiyasaKodu = (typeof PIYASA_KODLARI)[number];
export type PiyasaVerisi = Partial<Record<PiyasaKodu, { satis: number; degisim: number }>>;

/**
 * Yanıttan yalnızca beklenen, geçerli sayıları alır. Kaynak bazen JSON'u ortasından kesilmiş gönderir;
 * bu yüzden metnin tamamı değil, her kalemin kendi nesnesi ayrı ayrı çözülür.
 */
export function piyasaAyikla(metin: string): PiyasaVerisi {
  const sonuc: PiyasaVerisi = {};
  for (const kod of PIYASA_KODLARI) {
    const nesne = metin.match(new RegExp(`"${kod}"\\s*:\\s*(\\{[^{}]*\\})`))?.[1];
    if (!nesne) continue;
    let x: { Selling?: unknown; Change?: unknown };
    try {
      x = JSON.parse(nesne);
    } catch {
      continue;
    }
    const satis = Number(x.Selling);
    const degisim = Number(x.Change ?? 0);
    if (Number.isFinite(satis) && satis > 0) sonuc[kod] = { satis, degisim: Number.isFinite(degisim) ? degisim : 0 };
  }
  return sonuc;
}

async function birKezGetir(cache: RequestCache): Promise<PiyasaVerisi> {
  const yanit = await fetch(KAYNAK, { cache, signal: AbortSignal.timeout(8000) });
  if (!yanit.ok) throw new Error(`Piyasa kaynağı ${yanit.status} döndü`);
  const veri = piyasaAyikla(await yanit.text());
  if (Object.keys(veri).length === 0) throw new Error("Piyasa kaynağından okunabilir değer gelmedi");
  return veri;
}

/** Derlemede ve ziyaretçinin tarayıcısında kullanılır. Kaynak ara sıra yanıt vermediği için üç kez denenir. */
export async function piyasaGetir(cache: RequestCache, beklemeMs = 2000): Promise<PiyasaVerisi> {
  for (let deneme = 1; ; deneme++) {
    try {
      return await birKezGetir(cache);
    } catch (hata) {
      if (deneme === 3) throw hata;
      await new Promise((tamam) => setTimeout(tamam, beklemeMs));
    }
  }
}
