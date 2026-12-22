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
  yayin?: { tarih: string; guncelleme: string; bolum: string };
  /** Paylaşım kartında arama başlığı ve açıklaması yerine kullanılacak metin. */
  paylasim?: { baslik: string; aciklama: string };
}

const EN_FAZLA_BASLIK = 65;

/** Google uzun başlıkları keser; ad yalnızca sığıyorsa eklenir (site adı sonuçta ayrıca görünür). */
export function sayfaBasligi(baslik: string): string {
  const adli = `${baslik} | ${YAZAR}`;
  return adli.length <= EN_FAZLA_BASLIK ? adli : baslik;
}

export function paylasimGorseli(dil: Dil): string {
  return `/assets/${dil === "en" ? "og-en" : "og"}.png?v=6`;
}

export function mutlak(yol: string): string {
  return yol.startsWith("http") ? yol : SITE + yol;
}

export function ustveri({ dil, baslik, aciklama, yol, karsiYol, gorsel, tur = "website", yayin, paylasim }: SayfaBilgisi): Metadata {
  const url = SITE + yol;
  const [tr, en] = dil === "tr" ? [yol, karsiYol] : [karsiYol, yol];
  const [genislik, yukseklik] = !yayin ? [1200, 627] : gorsel?.startsWith("/resimler/") ? [1600, 900] : [1200, 675];
  const resim = { url: mutlak(gorsel ?? paylasimGorseli(dil)), width: genislik, height: yukseklik };
  const kart = paylasim ?? { baslik, aciklama };
  const ortak = {
    siteName: YAZAR,
    locale: dil === "tr" ? "tr_TR" : "en_US",
    title: kart.baslik,
    description: kart.aciklama,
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
      ? { ...ortak, type: "article", publishedTime: yayin.tarih, modifiedTime: yayin.guncelleme, section: yayin.bolum, authors: [SITE] }
      : { ...ortak, type: tur === "profile" ? "profile" : "website" },
    twitter: { card: "summary_large_image", title: kart.baslik, description: kart.aciklama, images: [resim.url] },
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
