import Link from "next/link";
import { KONULAR, konuYolu } from "../lib/konular.ts";
import { BULTEN_METNI, METIN, SITE_METNI, type Dil } from "../lib/metinler.ts";
import { EPOSTA, LINKEDIN, YAZAR } from "../lib/site.ts";

// Basit botların adresi toplamasını zorlaştırmak için HTML karakter kodlarıyla yazılır.
const kodla = (s: string) => [...s].map((h) => `&#${h.codePointAt(0)};`).join("");

export function Altbilgi({ dil, yollar }: { dil: Dil; yollar: Record<Dil, string> }) {
  const t = SITE_METNI[dil];
  const m = METIN[dil];
  return (
    <footer className="alt">
      <div className="wrap">
        <div className="alt-grid">
          <div className="alt-marka">
            <Link className="wordmark" href={t.ana}>
              {YAZAR}
            </Link>
            <p>{m.alt_acik}</p>
          </div>
          <div className="alt-kol">
            <h2>{m.alt_site}</h2>
            <ul>
              <li><Link href={t.yazi_kok}>{m.m_analiz}</Link></li>
              <li><Link href={m.veri_yol}>{m.m_veri}</Link></li>
              <li><Link href={t.hk}>{t.menu_hakkimda}</Link></li>
              <li><Link href={t.cv}>{t.menu_cv}</Link></li>
            </ul>
          </div>
          <div className="alt-kol" style={{ gridColumn: "span 3" }}>
            <h2>{m.konular}</h2>
            <ul>
              {KONULAR.map((k) => (
                <li key={k.id}><Link href={konuYolu(k, dil)}>{k.ad[dil]}</Link></li>
              ))}
            </ul>
          </div>
          <div className="alt-kol">
            <h2>{m.alt_takip}</h2>
            <ul>
              <li><a href={LINKEDIN} target="_blank" rel="noopener">LinkedIn</a></li>
              <li dangerouslySetInnerHTML={{ __html: `<a href="${kodla(`mailto:${EPOSTA}`)}">${m.eposta}</a>` }} />
              <li><a href={t.feed}>{m.rss}</a></li>
              <li><a href="#abone">{BULTEN_METNI[dil].dugme}</a></li>
            </ul>
          </div>
          <div className="alt-kol" style={{ gridColumn: "span 1" }}>
            <h2>{m.alt_dil}</h2>
            <ul>
              <li><a href={yollar.tr} hrefLang="tr" lang="tr">Türkçe</a></li>
              <li><a href={yollar.en} hrefLang="en" lang="en">English</a></li>
            </ul>
          </div>
        </div>
        <div className="alt-dip">
          <span>© {new Date().getFullYear()} {YAZAR}</span>
          <span dangerouslySetInnerHTML={{ __html: kodla(EPOSTA) }} />
        </div>
      </div>
    </footer>
  );
}
