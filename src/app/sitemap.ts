import type { MetadataRoute } from "next";
import { karsiYazi, yazilar } from "../lib/icerik.ts";
import { KONULAR, konuYolu } from "../lib/konular.ts";
import { METIN, SITE_METNI } from "../lib/metinler.ts";
import { SITE } from "../lib/site.ts";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  const [tr, en] = [yazilar("tr"), yazilar("en")];
  const son = [...tr, ...en].map((y) => y.tarih).sort().at(-1);
  const kayit = (yol: string, tarih: string | undefined, diller?: { tr: string; en: string }) => ({
    url: SITE + yol,
    lastModified: tarih,
    ...(diller && { alternates: { languages: { tr: SITE + diller.tr, en: SITE + diller.en } } }),
  });

  const [a, b] = [SITE_METNI.tr, SITE_METNI.en];
  const ciftler: [string, string][] = [
    [a.ana, b.ana],
    [a.cv, b.cv],
    [a.hk, b.hk],
    [METIN.tr.veri_yol, METIN.en.veri_yol],
    [a.yazi_kok, b.yazi_kok],
    ...KONULAR.map((k): [string, string] => [konuYolu(k, "tr"), konuYolu(k, "en")]),
  ];
  return [
    ...ciftler.flatMap(([x, y]) => [kayit(x, son, { tr: x, en: y }), kayit(y, son, { tr: x, en: y })]),
    ...[...tr, ...en].map((y) => {
      const karsi = karsiYazi(y);
      const diller = karsi && (y.dil === "tr" ? { tr: y.url, en: karsi.url } : { tr: karsi.url, en: y.url });
      return kayit(y.url, y.tarih, diller);
    }),
  ];
}
