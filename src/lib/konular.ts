import type { Dil } from "./metinler.ts";

/** Her konu bir veya birden fazla kategoriyi ve/veya ön bilgideki "konular:" etiketini kapsar. */
export interface Konu {
  id: string;
  en: string;
  kategoriler: readonly string[];
  ad: Record<Dil, string>;
  aciklama: Record<Dil, string>;
  /** Arama sonucunda görünen başlık ve açıklama. */
  seo: Record<Dil, { baslik: string; aciklama: string }>;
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
    seo: {
      tr: { baslik: "Sigorta sektörü verileri ve analizleri", aciklama: "Kasko, trafik sigortası, prim üretimi, hasar maliyetleri ve SEDDK düzenlemeleri: Türkiye sigorta sektörünü hasar operasyonu gözüyle okuyan analizler." },
      en: { baslik: "Türkiye insurance market analysis", aciklama: "Motor insurance, premiums, claims costs and SEDDK regulation: analyses of Türkiye's insurance market from a claims operations perspective." },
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
    seo: {
      tr: { baslik: "Türkiye otomotiv pazarı analizleri", aciklama: "Araç satışları, ÖTV, elektrikli ve hibrit araçlar, otomotiv ihracatı: Türkiye otomotiv pazarındaki değişimin servis ve hasar tarafına etkisi." },
      en: { baslik: "Türkiye automotive market analysis", aciklama: "Car sales, vehicle tax, EVs, hybrids and exports: how changes in Türkiye's automotive market reach repair networks and insurance claims." },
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
    seo: {
      tr: { baslik: "Tedarikçi yönetimi ve satın alma yazıları", aciklama: "Tedarikçi karnesi, KPI, fiyat revizyonu ve performansa dayalı sözleşme: satın alma ve tedarikçi yönetimi üzerine sahadan notlar." },
      en: { baslik: "Vendor management and procurement", aciklama: "Supplier scorecards, KPIs, price revisions and performance-based contracts: notes from the field on procurement and vendor management." },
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
    seo: {
      tr: { baslik: "Servis ağı yönetimi ve optimizasyonu", aciklama: "Anlaşmalı servis ağlarında kapasite, SLA, kalite standardı ve elektrikli araç hazırlığı: hizmet ağı yönetimi üzerine sahadan analizler." },
      en: { baslik: "Repair and service network management", aciklama: "Capacity, SLAs, quality standards and EV readiness in contracted repair networks: analyses on managing service-provider networks." },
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
    seo: {
      tr: { baslik: "Liderlik ve iş dünyası yazıları", aciklama: "KPI sahipliği, halef planlaması, müşteri deneyimi ve ekip yönetimi: iş dünyası ve liderlik üzerine kısa, veriye dayalı yazılar." },
      en: { baslik: "Leadership and business insights", aciklama: "KPI ownership, succession planning, customer experience and team management: short, data-based posts on business and leadership." },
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
    seo: {
      tr: { baslik: "Yapay zekâ ve sigorta teknolojisi yazıları", aciklama: "Yapay zekâ hasar yönetimini, çalışma biçimini ve değeri nasıl değiştiriyor? Teknolojiyi sigorta ve operasyon gözüyle okuyan yazılar." },
      en: { baslik: "AI in insurance and operations", aciklama: "How is AI changing claims management, work and value? Posts that read technology from an insurance and operations perspective." },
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
