import type { Dil } from "./metinler.ts";

export interface AbonelikIstegi {
  eposta: string;
  dil: Dil;
  /** Gizli alan doluysa gönderen büyük olasılıkla bottur. */
  tuzak: boolean;
}

const EPOSTA = /^[^\s@<>"(),;:\\]+@[^\s@<>"(),;:\\]+\.[^\s@<>"(),;:\\.]{2,}$/;

export function abonelikCoz(ham: unknown): AbonelikIstegi | null {
  if (typeof ham !== "object" || ham === null) return null;
  const { eposta, dil, website } = ham as Record<string, unknown>;
  if (typeof eposta !== "string" || (dil !== "tr" && dil !== "en")) return null;
  const temiz = eposta.trim();
  if (temiz.length > 254 || !EPOSTA.test(temiz)) return null;
  return { eposta: temiz, dil, tuzak: typeof website === "string" && website !== "" };
}

/**
 * Sunucu örneği başına bellek içi sınır. Örnekler arasında paylaşılmaz; kötüye kullanımı yavaşlatır,
 * kesin bir üst sınır değildir.
 */
export class HizSiniri {
  private kayitlar = new Map<string, number[]>();
  private readonly enFazla: number;
  private readonly sureMs: number;

  constructor(enFazla: number, sureMs: number) {
    this.enFazla = enFazla;
    this.sureMs = sureMs;
  }

  izinVar(anahtar: string, simdi = Date.now()): boolean {
    if (this.kayitlar.size > 5000) this.kayitlar.clear();
    const gecerli = (this.kayitlar.get(anahtar) ?? []).filter((t) => simdi - t < this.sureMs);
    const izin = gecerli.length < this.enFazla;
    if (izin) gecerli.push(simdi);
    this.kayitlar.set(anahtar, gecerli);
    return izin;
  }
}
