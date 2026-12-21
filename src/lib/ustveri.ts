import type { Metadata } from "next";
import { SITE_METNI, type Dil } from "./metinler.ts";
import { SITE, YAZAR } from "./site.ts";

interface SayfaBilgisi {
  dil: Dil;
  baslik: string;
  aciklama: string;
  yol: string;
  /** Öbür dildeki karşılığı; yoksa hreflang yazılmaz. */
  karsiYol?: string;
  gorsel?: string;
  tur?: "website" | "article" | "profile";
  yayin?: { tarih: string; bolum: string };
}

export function paylasimGorseli(dil: Dil): string {
  return `/assets/${dil === "en" ? "og-en" : "og"}.png?v=6`;
}

export function mutlak(yol: string): string {
  return yol.startsWith("http") ? yol : SITE + yol;
}

export function ustveri({ dil, baslik, aciklama, yol, karsiYol, gorsel, tur = "website", yayin }: SayfaBilgisi): Metadata {
  const url = SITE + yol;
  const [tr, en] = dil === "tr" ? [yol, karsiYol] : [karsiYol, yol];
  const resim = { url: mutlak(gorsel ?? paylasimGorseli(dil)), width: 1200, height: yayin ? 675 : 627 };
  const ortak = {
    siteName: YAZAR,
    locale: dil === "tr" ? "tr_TR" : "en_US",
    title: baslik,
    description: aciklama,
    url,
    images: [resim],
  };
  return {
    metadataBase: new URL(SITE),
    title: baslik,
    description: aciklama,
    authors: [{ name: YAZAR, url: SITE }],
    alternates: {
      canonical: url,
      ...(tr && en ? { languages: { tr: SITE + tr, en: SITE + en, "x-default": SITE + tr } } : {}),
      types: { "application/rss+xml": [{ url: SITE_METNI[dil].feed, title: YAZAR }] },
    },
    openGraph: yayin
      ? { ...ortak, type: "article", publishedTime: yayin.tarih, modifiedTime: yayin.tarih, section: yayin.bolum, authors: [SITE] }
      : { ...ortak, type: tur === "profile" ? "profile" : "website" },
    twitter: { card: "summary_large_image", title: baslik, description: aciklama, images: [resim.url] },
    robots: { index: true, follow: true, "max-image-preview": "large", "max-snippet": -1 },
    icons: {
      icon: [
        { url: "/favicon.ico?v=3", sizes: "48x48" },
        { url: "/assets/favicon.svg?v=3", type: "image/svg+xml" },
        { url: "/assets/favicon-192.png?v=3", type: "image/png", sizes: "192x192" },
      ],
      apple: "/assets/apple-touch-icon.png?v=3",
    },
  };
}

export const TEMA_RENGI = [
  { media: "(prefers-color-scheme: light)", color: "#F2F3F0" },
  { media: "(prefers-color-scheme: dark)", color: "#0B1528" },
];
