import { SITE_METNI, type Dil } from "./metinler.ts";
import { LINKEDIN, PORTRE, SITE, YAZAR } from "./site.ts";

// Arama motorlarına ve yapay zekâ araçlarına sayfanın kime ait olduğunu ve ne içerdiğini anlatan schema.org verisi.
// Kişi ve site her sayfada aynı @id ile geçer, böylece bütün sayfalar tek bir yazara bağlanır.

const KISI_ID = `${SITE}/#person`;
const SITE_ID = `${SITE}/#website`;

/** Sayfalarda (Hakkımda, Özgeçmiş) zaten yazılı olan bilgiler. */
export function kisi(dil: Dil) {
  const tr = dil === "tr";
  const t = SITE_METNI[dil];
  return {
    "@type": "Person",
    "@id": KISI_ID,
    name: YAZAR,
    url: `${SITE}/`,
    image: SITE + PORTRE,
    jobTitle: "Vendor Management Senior Business Manager",
    description: t.hakkinda1,
    worksFor: { "@type": "Organization", name: "Allianz Türkiye", url: "https://www.allianz.com.tr/" },
    alumniOf: (tr ? ["Anadolu Üniversitesi", "Karadeniz Teknik Üniversitesi"] : ["Anadolu University", "Karadeniz Technical University"]).map(
      (name) => ({ "@type": "CollegeOrUniversity", name }),
    ),
    knowsAbout: t.chips,
    knowsLanguage: ["tr", "en"],
    sameAs: [LINKEDIN],
  };
}

export function website(dil: Dil) {
  const t = SITE_METNI[dil];
  return {
    "@type": "WebSite",
    "@id": SITE_ID,
    url: `${SITE}/`,
    name: YAZAR,
    description: t.site_aciklama,
    inLanguage: ["tr", "en"],
    publisher: { "@id": KISI_ID },
  };
}

/** Birden fazla düğümü tek @graph altında, kişi ve siteyle birlikte verir. */
export function graf(dil: Dil, ...dugumler: object[]) {
  return { "@context": "https://schema.org", "@graph": [...dugumler, kisi(dil), website(dil)] };
}

export const yazarRef = { "@type": "Person", "@id": KISI_ID, name: YAZAR, url: `${SITE}/` };
export const siteRef = { "@id": SITE_ID };

/** Ana sayfadan başlayan gezinme yolu. */
export function izYolu(dil: Dil, adimlar: { ad: string; yol: string }[]) {
  return {
    "@type": "BreadcrumbList",
    itemListElement: [{ ad: YAZAR, yol: SITE_METNI[dil].ana }, ...adimlar].map((x, i) => ({
      "@type": "ListItem",
      position: i + 1,
      name: x.ad,
      item: SITE + x.yol,
    })),
  };
}
