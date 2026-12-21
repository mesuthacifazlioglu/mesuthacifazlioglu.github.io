import Image from "next/image";
import Link from "next/link";
import portre from "../../assets/mesut.jpg";
import { Govde } from "../bilesenler/Govde.tsx";
import { KopyalaDugmesi } from "../bilesenler/KopyalaDugmesi.tsx";
import { OkumaCubugu } from "../bilesenler/OkumaCubugu.tsx";
import { Sayfa } from "../bilesenler/Sayfa.tsx";
import { LinkedInSimge, WhatsAppSimge, XSimge } from "../bilesenler/Simgeler.tsx";
import { Kategori, YaziKarti, kapakAdresi } from "../bilesenler/YaziKarti.tsx";
import { tarihMetni } from "../lib/bicim.ts";
import { ilgiliYazilar, karsiYazi, type Yazi } from "../lib/icerik.ts";
import { kategoriAdi, kategoriKonusu, konuYolu } from "../lib/konular.ts";
import { govdeParcalari } from "../lib/markdown.ts";
import { BULTEN_METNI, METIN, SITE_METNI } from "../lib/metinler.ts";
import { LINKEDIN, SITE, YAZAR } from "../lib/site.ts";
import { mutlak, ustveri } from "../lib/ustveri.ts";

export function yaziUstveri(yazi: Yazi) {
  return ustveri({
    dil: yazi.dil,
    baslik: `${yazi.baslik} | ${YAZAR}`,
    aciklama: yazi.ozet,
    yol: yazi.url,
    karsiYol: karsiYazi(yazi)?.url,
    gorsel: kapakAdresi(yazi),
    yayin: { tarih: yazi.tarih, bolum: kategoriAdi(yazi.kategori, yazi.dil) },
  });
}

function jsonLd(yazi: Yazi): object[] {
  const { dil } = yazi;
  const url = SITE + yazi.url;
  const konu = kategoriKonusu(yazi.kategori);
  const iz = [
    { name: METIN[dil].analizler, item: SITE + SITE_METNI[dil].yazi_kok },
    ...(konu ? [{ name: konu.ad[dil], item: SITE + konuYolu(konu, dil) }] : []),
    { name: yazi.baslik, item: url },
  ];
  return [
    {
      "@context": "https://schema.org",
      "@type": "Article",
      headline: yazi.baslik,
      description: yazi.ozet,
      datePublished: yazi.tarih,
      dateModified: yazi.tarih,
      image: mutlak(kapakAdresi(yazi)),
      inLanguage: dil,
      articleSection: kategoriAdi(yazi.kategori, dil),
      wordCount: yazi.kelime,
      author: { "@type": "Person", name: YAZAR, url: `${SITE}/`, sameAs: [LINKEDIN] },
      publisher: { "@type": "Person", name: YAZAR, url: `${SITE}/` },
      mainEntityOfPage: url,
    },
    {
      "@context": "https://schema.org",
      "@type": "BreadcrumbList",
      itemListElement: iz.map((x, i) => ({ "@type": "ListItem", position: i + 1, ...x })),
    },
  ];
}

export async function YaziSayfasi({ yazi }: { yazi: Yazi }) {
  const { dil } = yazi;
  const t = SITE_METNI[dil];
  const m = METIN[dil];
  const karsi = karsiYazi(yazi);
  const konu = kategoriKonusu(yazi.kategori);
  const ilgili = ilgiliYazilar(yazi);
  const parcalar = await govdeParcalari(yazi.govde);
  const url = SITE + yazi.url;
  const paylasimMetni = encodeURIComponent(`${yazi.baslik} ${url}`);
  return (
    <>
      <OkumaCubugu />
      <Sayfa dil={dil} yol={yazi.url} karsiYol={karsi?.url} aktif="analiz" jsonLd={jsonLd(yazi)}>
        <article>
          <header className="yazi-bas">
            <div className="wrap">
              <div className="ic">
                <nav className="iz-yolu" aria-label="breadcrumb">
                  <Link href={t.yazi_kok}>{m.analizler}</Link>
                  {konu && (
                    <>
                      <span aria-hidden="true">/</span>
                      <Link href={konuYolu(konu, dil)}>{konu.ad[dil]}</Link>
                    </>
                  )}
                </nav>
                <Kategori kategori={yazi.kategori} dil={dil} />
                <h1>{yazi.baslik}</h1>
                <p className="spot">{yazi.ozet}</p>
                <div className="imza">
                  <Link className="yazar" href={t.hk}>
                    <Image src={portre} alt="" width={36} height={36} loading="eager" />
                    <div>
                      {YAZAR}
                      <span>{t.rol}</span>
                    </div>
                  </Link>
                  <time dateTime={yazi.tarih}>{tarihMetni(yazi.tarih, dil)}</time>
                  <span>
                    {yazi.dakika} {m.dk}
                  </span>
                  {karsi && (
                    <a href={karsi.url} hrefLang={karsi.dil} lang={karsi.dil}>
                      {m.diger_dil}
                    </a>
                  )}
                </div>
              </div>
            </div>
          </header>
          {yazi.kapak && (
            <figure className="yazi-kapak">
              <Image
                src={yazi.kapak}
                alt=""
                width={1600}
                height={900}
                sizes="(max-width: 1320px) 100vw, 1320px"
                loading="eager"
                fetchPriority="high"
                unoptimized={!yazi.kapak.startsWith("/resimler/")}
              />
            </figure>
          )}
          <Govde parcalar={parcalar} dil={dil} />
          <footer className="yazi-son">
            <div className="paylas">
              <span>{m.paylas}</span>
              <a href={`https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(url)}`} target="_blank" rel="noopener">
                <LinkedInSimge />
                LinkedIn
              </a>
              <a href={`https://twitter.com/intent/tweet?text=${paylasimMetni}`} target="_blank" rel="noopener">
                <XSimge />X
              </a>
              <a href={`https://wa.me/?text=${paylasimMetni}`} target="_blank" rel="noopener">
                <WhatsAppSimge />
                WhatsApp
              </a>
              <KopyalaDugmesi url={url} etiket={m.kopyala} tamam={m.kopyalandi} />
            </div>
            {yazi.linkedin && (
              <div className="li-kutu">
                <p>{t.li_kutu}</p>
                <a href={yazi.linkedin} target="_blank" rel="noopener">
                  <LinkedInSimge />
                  {t.li_gor}
                </a>
              </div>
            )}
            <div className="yazar-kutu">
              <Image src={portre} alt="" width={72} height={72} />
              <div>
                <h2>{YAZAR}</h2>
                <p>{m.yazar_acik}</p>
                <div className="linkler">
                  <Link href={t.hk}>{t.menu_hakkimda}</Link>
                  <a href={LINKEDIN} target="_blank" rel="noopener">LinkedIn</a>
                  <a href="#abone">{BULTEN_METNI[dil].dugme}</a>
                </div>
              </div>
            </div>
          </footer>
        </article>
        {ilgili.length > 0 && (
          <section className="ilgili" aria-labelledby="ilgili-h">
            <div className="wrap">
              <h2 id="ilgili-h">{m.ilgili}</h2>
              <div className="ilgili-grid">
                {ilgili.map((y) => (
                  <YaziKarti key={y.slug} yazi={y} ozet={false} />
                ))}
              </div>
            </div>
          </section>
        )}
      </Sayfa>
    </>
  );
}
