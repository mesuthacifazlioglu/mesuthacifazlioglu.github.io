import Link from "next/link";
import { Motif } from "../bilesenler/Motif.tsx";
import { Sayfa } from "../bilesenler/Sayfa.tsx";
import { Dizin } from "../bilesenler/YaziKarti.tsx";
import { yazilar } from "../lib/icerik.ts";
import { KONULAR, konuYazilari, konuYolu, type Konu } from "../lib/konular.ts";
import { METIN, SITE_METNI, type Dil } from "../lib/metinler.ts";
import { SITE, YAZAR } from "../lib/site.ts";
import { ustveri } from "../lib/ustveri.ts";

const oteki = (dil: Dil): Dil => (dil === "tr" ? "en" : "tr");
const ALT_BOSLUK = { paddingBottom: "clamp(48px,6vw,96px)" };

function KonuMenusu({ dil, secili }: { dil: Dil; secili?: Konu }) {
  return (
    <nav className="konu-nav" aria-label={METIN[dil].konular}>
      {KONULAR.map((k) => (
        <Link key={k.id} className={`k-${k.id}`} href={konuYolu(k, dil)} aria-current={k === secili ? "page" : undefined}>
          {k.ad[dil]}
        </Link>
      ))}
    </nav>
  );
}

const listeYollari = (dil: Dil) => ({ dil, yol: SITE_METNI[dil].yazi_kok, karsiYol: SITE_METNI[oteki(dil)].yazi_kok });

export function listeUstveri(dil: Dil) {
  const m = METIN[dil];
  return ustveri({ ...listeYollari(dil), baslik: `${m.analizler} | ${YAZAR}`, aciklama: m.liste_acik });
}

export function ListeSayfasi({ dil }: { dil: Dil }) {
  const m = METIN[dil];
  const liste = yazilar(dil);
  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    name: m.analizler,
    url: SITE + SITE_METNI[dil].yazi_kok,
    inLanguage: dil,
    hasPart: liste.slice(0, 30).map((y) => ({ "@type": "Article", headline: y.baslik, url: SITE + y.url })),
  };
  return (
    <Sayfa {...listeYollari(dil)} aktif="analiz" jsonLd={[jsonLd]}>
      <header className="sayfa-bas">
        <div className="wrap">
          <h1>{m.analizler}</h1>
          <p>{m.liste_acik}</p>
          <KonuMenusu dil={dil} />
        </div>
      </header>
      <div className="wrap" style={ALT_BOSLUK}>
        <Dizin yazilar={liste} dil={dil} baslik={m.yazi_sayisi.replace("{n}", String(liste.length))} filtre />
      </div>
    </Sayfa>
  );
}

const konuYollari = (konu: Konu, dil: Dil) => ({ dil, yol: konuYolu(konu, dil), karsiYol: konuYolu(konu, oteki(dil)) });

export function konuUstveri(konu: Konu, dil: Dil) {
  return ustveri({ ...konuYollari(konu, dil), baslik: `${konu.ad[dil]} | ${YAZAR}`, aciklama: konu.aciklama[dil] });
}

export function KonuSayfasi({ konu, dil }: { konu: Konu; dil: Dil }) {
  const m = METIN[dil];
  const liste = konuYazilari(konu, yazilar(dil));
  return (
    <Sayfa {...konuYollari(konu, dil)} aktif="konu">
      <header className={`sayfa-bas k-${konu.id}`}>
        <div className="wrap">
          <Motif konu={konu.id} />
          <h1>{konu.ad[dil]}</h1>
          <p>{konu.aciklama[dil]}</p>
          <KonuMenusu dil={dil} secili={konu} />
        </div>
      </header>
      <div className="wrap" style={ALT_BOSLUK}>
        {liste.length ? (
          <Dizin yazilar={liste} dil={dil} baslik={m.yazi_sayisi.replace("{n}", String(liste.length))} />
        ) : (
          <p className="bos">{m.bos}</p>
        )}
      </div>
    </Sayfa>
  );
}
