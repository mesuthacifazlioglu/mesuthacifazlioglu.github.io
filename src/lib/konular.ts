import type { Dil } from "./metinler.ts";

/** Her konu bir veya birden fazla kategoriyi ve/veya ön bilgideki "konular:" etiketini kapsar. */
export interface Konu {
  id: string;
  en: string;
  kategoriler: readonly string[];
  ad: Record<Dil, string>;
  aciklama: Record<Dil, string>;
}

export const KONULAR: readonly Konu[] = [
  {
    id: "sigorta",
    en: "insurance",
    kategoriler: ["Sigorta"],
    ad: { tr: "Sigorta sektörü", en: "Insurance industry" },
    aciklama: {
      tr: "Prim üretimi, hasar maliyetleri ve düzenlemeler: sektör verilerinin operasyona ne söylediği.",
      en: "Premium production, claims costs and regulation, and what the sector's data means for operations.",
    },
  },
  {
    id: "otomotiv",
    en: "automotive",
    kategoriler: ["Otomotiv"],
    ad: { tr: "Otomotiv pazarı", en: "Automotive market" },
    aciklama: {
      tr: "Satış verileri, vergi ve elektrifikasyon: pazardaki değişimin servis ve hasar tarafına yansıması.",
      en: "Sales data, taxation and electrification, and how market shifts reach repair and claims.",
    },
  },
  {
    id: "tedarik",
    en: "procurement",
    kategoriler: ["Tedarik"],
    ad: { tr: "Satın alma ve tedarikçi yönetimi", en: "Procurement and supplier management" },
    aciklama: {
      tr: "Tedarikçi seçimi, maliyet baskısı, sözleşme ve kıyaslama: satın almanın masadaki gerçekleri.",
      en: "Supplier selection, cost pressure, contracts and benchmarks: procurement as it happens at the table.",
    },
  },
  {
    id: "servis-agi",
    en: "service-networks",
    kategoriler: [],
    ad: { tr: "Hizmet ağı optimizasyonu", en: "Service network optimization" },
    aciklama: {
      tr: "Anlaşmalı servis ve hizmet sağlayıcı ağlarının kapasitesi, standardı ve performansı.",
      en: "Capacity, standards and performance of contracted repair and service-provider networks.",
    },
  },
  {
    id: "liderlik",
    en: "leadership",
    kategoriler: ["Liderlik", "Pazarlama", "Ekonomi"],
    ad: { tr: "İş dünyası ve liderlik", en: "Business and leadership" },
    aciklama: {
      tr: "Ekip, gösterge sahipliği, halef planlaması ve şirketlerin değişime hazırlığı.",
      en: "Teams, KPI ownership, succession and how ready companies are for change.",
    },
  },
  {
    id: "teknoloji",
    en: "technology",
    kategoriler: ["Teknoloji"],
    ad: { tr: "Teknoloji ve yapay zekâ", en: "Technology and AI" },
    aciklama: {
      tr: "Yapay zekânın işe, zamana ve değere etkisi: teknolojiyi operasyon gözüyle okumak.",
      en: "How AI changes work, time and value, read from an operations perspective.",
    },
  },
];

/** Kategorinin bağlandığı ana konu. */
const KATEGORI_KONUSU: Record<string, string> = {
  Sigorta: "sigorta",
  Otomotiv: "otomotiv",
  Tedarik: "tedarik",
  Liderlik: "liderlik",
  Pazarlama: "liderlik",
  Ekonomi: "liderlik",
  Teknoloji: "teknoloji",
};

export const KATEGORI_EN: Record<string, string> = {
  Sigorta: "Insurance",
  Otomotiv: "Automotive",
  Tedarik: "Vendor Management",
  Liderlik: "Leadership",
  Pazarlama: "Marketing",
  Ekonomi: "Economy",
  Teknoloji: "Technology",
};

export function kategoriAdi(kategori: string, dil: Dil): string {
  return dil === "en" ? (KATEGORI_EN[kategori] ?? kategori) : kategori;
}

export function kategoriKonusu(kategori: string): Konu | undefined {
  return KONULAR.find((k) => k.id === KATEGORI_KONUSU[kategori]);
}

export function konuYolu(konu: Konu, dil: Dil): string {
  return dil === "tr" ? `/yazilar/konu/${konu.id}/` : `/en/posts/topic/${konu.en}/`;
}

type Siniflanan = { kategori: string; konular: readonly string[] };

export function konudaMi(konu: Konu, yazi: Siniflanan): boolean {
  return konu.kategoriler.includes(yazi.kategori) || yazi.konular.includes(konu.id);
}

export function konuYazilari<T extends Siniflanan>(konu: Konu, yazilar: readonly T[]): T[] {
  return yazilar.filter((y) => konudaMi(konu, y));
}
