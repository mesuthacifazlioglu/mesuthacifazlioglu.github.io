import { yazilar } from "./icerik.ts";
import { kategoriAdi } from "./konular.ts";
import { SITE_METNI, type Dil } from "./metinler.ts";
import { SITE, YAZAR } from "./site.ts";

const kacis = (s: string) =>
  s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");

export function rss(dil: Dil): Response {
  const t = SITE_METNI[dil];
  const ogeler = yazilar(dil)
    .slice(0, 30)
    .map(
      (y) => `    <item>
      <title>${kacis(y.baslik)}</title>
      <link>${SITE}${y.url}</link>
      <guid>${SITE}${y.url}</guid>
      <pubDate>${new Date(`${y.tarih}T09:00:00Z`).toUTCString()}</pubDate>
      <category>${kacis(kategoriAdi(y.kategori, dil))}</category>
      <description>${kacis(y.ozet)}</description>
    </item>
`,
    )
    .join("");
  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>${YAZAR}</title>
    <link>${SITE}${t.ana}</link>
    <description>${kacis(t.rss_aciklama)}</description>
    <language>${dil}</language>
    <atom:link href="${SITE}${t.feed}" rel="self" type="application/rss+xml"/>
${ogeler}  </channel>
</rss>
`;
  return new Response(xml, { headers: { "Content-Type": "application/rss+xml; charset=utf-8" } });
}
