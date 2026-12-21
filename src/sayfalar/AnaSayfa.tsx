import Image from "next/image";
import Link from "next/link";
import portre from "../../assets/mesut.jpg";
import { Endeks } from "../bilesenler/Endeks.tsx";
import { Motif } from "../bilesenler/Motif.tsx";
import { Piyasa } from "../bilesenler/Piyasa.tsx";
import { ReelBuyume } from "../bilesenler/ReelBuyume.tsx";
import { Sayfa } from "../bilesenler/Sayfa.tsx";
import { Dizin, YaziKarti } from "../bilesenler/YaziKarti.tsx";
import { yazilar } from "../lib/icerik.ts";
import { KONULAR, konuYazilari, konuYolu } from "../lib/konular.ts";
import { METIN, SITE_METNI, type Dil } from "../lib/metinler.ts";
import { LINKEDIN, SITE, YAZAR } from "../lib/site.ts";
import { ustveri } from "../lib/ustveri.ts";
import { sektorVerisi } from "../lib/veri.ts";

const PDF: Record<Dil, string> = {
  tr: "/assets/Mesut-Hacifazlioglu-Ozgecmis.pdf",
  en: "/assets/Mesut-Hacifazlioglu-CV.pdf",
};

const yollar = (dil: Dil) => ({ dil, yol: SITE_METNI[dil].ana, karsiYol: SITE_METNI[dil === "tr" ? "en" : "tr"].ana });

export function anaSayfaUstveri(dil: Dil) {
  const t = SITE_METNI[dil];
  return ustveri({ ...yollar(dil), baslik: t.site_baslik, aciklama: t.site_aciklama });
}

function jsonLd(dil: Dil) {
  const t = SITE_METNI[dil];
  return {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "WebSite",
        "@id": `${SITE}/#website`,
        url: SITE + t.ana,
        name: YAZAR,
        description: t.site_aciklama,
        inLanguage: t.sayi,
        publisher: { "@id": `${SITE}/#person` },
      },
      {
        "@type": "Person",
        "@id": `${SITE}/#person`,
        name: YAZAR,
        url: `${SITE}/`,
        image: `${SITE}/assets/mesut.jpg`,
        jobTitle: t.rol,
        sameAs: [LINKEDIN],
        knowsAbout: t.chips,
      },
    ],
  };
}

export function AnaSayfa({ dil }: { dil: Dil }) {
  const t = SITE_METNI[dil];
  const m = METIN[dil];
  const liste = yazilar(dil);
  const [manset, ...digerleri] = liste;
  const veri = sektorVerisi(dil);
  return (
    <Sayfa {...yollar(dil)} jsonLd={[jsonLd(dil)]}>
      <section className="hero" aria-labelledby="hero-h">
        <div className="wrap">
          <div className="hero-grid">
            <Image className="hero-foto" src={portre} alt={YAZAR} width={480} height={480} sizes="(max-width: 700px) 72px, 300px" loading="eager" />
            <p className="hero-kim">{t.rol}</p>
            <div className="hero-ana">
              <h1 id="hero-h" className={t.h1.length > 90 ? "uzun" : undefined}>
                {t.h1}
              </h1>
              <p className="hero-lead">{t.lead}</p>
            </div>
          </div>
          <Endeks veri={veri} dil={dil} />
        </div>
      </section>

      <section className="sec" id="yazilar" aria-labelledby="yazilar-h">
        <div className="wrap">
          <div className="sec-bas">
            <h2 id="yazilar-h">{m.analizler}</h2>
            <span className="sag">
              <Link className="baglanti" href={t.yazi_kok}>
                {m.tum_analizler} ({liste.length})
              </Link>
            </span>
          </div>
          {manset && (
            <div className="manset">
              <YaziKarti yazi={manset} sinif="bas-yazi" oncelik boyutlar="(max-width: 900px) 100vw, 750px" />
              <div className="yan-yazilar">
                {digerleri.slice(0, 2).map((y) => (
                  <YaziKarti key={y.slug} yazi={y} />
                ))}
              </div>
            </div>
          )}
          {digerleri.length > 2 && <Dizin yazilar={digerleri.slice(2, 7)} dil={dil} baslik={m.son_yazilar} />}
        </div>
      </section>

      <section className="sec gece" id="veri" aria-labelledby="veri-h">
        <div className="wrap">
          <div className="sec-bas">
            <h2 id="veri-h">{m.veriler}</h2>
            <p>{m.veri_ozet}</p>
          </div>
          <ReelBuyume veri={veri} dil={dil} kisa />
          <Piyasa dil={dil} />
        </div>
      </section>

      <section className="sec" id="konular" aria-labelledby="konular-h">
        <div className="wrap">
          <div className="sec-bas">
            <h2 id="konular-h">{m.konular}</h2>
            <p>{m.konu_acik}</p>
          </div>
          <div className="konular">
            {KONULAR.map((k) => {
              const ky = konuYazilari(k, liste);
              return (
                <Link key={k.id} className={`konu k-${k.id}`} href={konuYolu(k, dil)}>
                  <Motif konu={k.id} />
                  <h3>{k.ad[dil]}</h3>
                  <p>{k.aciklama[dil]}</p>
                  <div className="konu-alt">
                    {m.yazi_sayisi.replace("{n}", String(ky.length))}.{" "}
                    {ky.length ? (
                      <>
                        {m.son}
                        <b>{ky[0].baslik}</b>
                      </>
                    ) : (
                      m.bos
                    )}
                  </div>
                </Link>
              );
            })}
          </div>
        </div>
      </section>

      <section className="sec hakkinda" id="hakkimda" aria-labelledby="hk-h">
        <div className="wrap hk-grid">
          <div className="hk-bas">
            <h2 id="hk-h">{m.hakkinda}</h2>
            <p className="hk-rol">{t.rol}</p>
          </div>
          <div className="hk-metin">
            <div className="hk-kolon">
              <p>{t.hakkinda1}</p>
              <p>{t.hakkinda2}</p>
            </div>
            <ul className="uzmanlik">
              {t.chips.map((c) => (
                <li key={c}>{c}</li>
              ))}
            </ul>
            <div className="hk-linkler">
              <a className="baglanti" href={LINKEDIN} target="_blank" rel="noopener">{m.linkedin}</a>
              <Link className="baglanti" href={t.cv}>{m.cv_sayfa}</Link>
              <a className="baglanti" href={PDF[dil]} download>{m.cv_pdf}</a>
              <Link className="baglanti" href={t.hk}>{t.menu_hakkimda}</Link>
            </div>
          </div>
        </div>
      </section>
    </Sayfa>
  );
}
