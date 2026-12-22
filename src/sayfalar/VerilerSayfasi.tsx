import { Karne } from "../bilesenler/Karne.tsx";
import { Kaynaklar } from "../bilesenler/Kaynaklar.tsx";
import { Paneller } from "../bilesenler/Paneller.tsx";
import { Piyasa } from "../bilesenler/Piyasa.tsx";
import { ReelBuyume } from "../bilesenler/ReelBuyume.tsx";
import { Sayfa } from "../bilesenler/Sayfa.tsx";
import { ayAdi, bicim } from "../lib/bicim.ts";
import { METIN, type Dil } from "../lib/metinler.ts";
import { SITE } from "../lib/site.ts";
import { ustveri } from "../lib/ustveri.ts";
import { karneAylari, sektorVerisi } from "../lib/veri.ts";
import { graf, izYolu, siteRef, yazarRef } from "../lib/yapisalVeri.ts";

const yollar = (dil: Dil) => ({ dil, yol: METIN[dil].veri_yol, karsiYol: METIN[dil === "tr" ? "en" : "tr"].veri_yol });

export function verilerUstveri(dil: Dil) {
  return ustveri({ ...yollar(dil), ...aramaMetni(dil) });
}

/** Başlık ve açıklama karnedeki son aydan üretilir; her ay kendiliğinden güncellenir. */
function aramaMetni(dil: Dil): { baslik: string; aciklama: string } {
  const son = karneAylari().at(-1);
  const tr = dil === "tr";
  const donem = son ? `${ayAdi(son.ay, dil)} ${son.yil}` : "";
  const parcalar = son
    ? [
        son.prim_artis !== null && `${tr ? "sigorta prim üretimi artışı" : "insurance premium growth"} ${bicim(son.prim_artis, dil, { isaret: false })}`,
        son.tufe_yillik !== null && `${tr ? "yıllık enflasyon" : "annual inflation"} ${bicim(son.tufe_yillik, dil, { ondalik: 2, isaret: false })}`,
        son.arac !== null &&
          `${tr ? "araç satışı" : "vehicle sales"} ${bicim(son.arac, dil, { ondalik: 0, yuzde: false, isaret: false })}`,
      ].filter(Boolean)
    : [];
  return {
    baslik: `${tr ? "Türkiye sigorta ve otomotiv verileri" : "Türkiye insurance and car sales data"}${donem && `: ${donem}`}`,
    aciklama: parcalar.length
      ? `${donem}: ${parcalar.join(", ")}. ${tr ? "TSB, ODMD ve TÜİK verileri ay ay, tablo ve grafiklerle." : "Monthly TSB, ODMD and TurkStat figures in tables and charts."}`
      : METIN[dil].veri_acik,
  };
}

function jsonLd(dil: Dil) {
  const aylar = karneAylari();
  const tr = dil === "tr";
  const m = METIN[dil];
  const url = SITE + m.veri_yol;
  const donem = (x: { yil: number; ay: number }) => `${x.yil}-${String(x.ay).padStart(2, "0")}`;
  const { baslik, aciklama } = aramaMetni(dil);
  return graf(
    dil,
    { "@type": "WebPage", url, name: baslik, description: aciklama, inLanguage: dil, isPartOf: siteRef, author: yazarRef },
    ...(aylar.length
      ? [
          {
            "@type": "Dataset",
            "@id": `${url}#dataset`,
            name: tr ? "Türkiye sigorta ve otomotiv sektörü aylık karnesi" : "Türkiye insurance and automotive monthly scorecard",
            description: tr
              ? "Türkiye'de sigorta prim üretimi ve artışı, TÜFE enflasyonu, reel prim değişimi, otomobil ve hafif ticari araç satışları ile elektrikli ve hibrit otomobil payı. TSB, TÜİK ve ODMD aylık bültenlerinden derlenmiştir."
              : "Insurance premiums and growth, CPI inflation, real premium change, car and light commercial vehicle sales, and the electric and hybrid share of new cars in Türkiye, compiled from TSB, TurkStat and ODMD monthly releases.",
            url,
            inLanguage: dil,
            isAccessibleForFree: true,
            creator: yazarRef,
            temporalCoverage: `${donem(aylar[0])}/${donem(aylar[aylar.length - 1])}`,
            spatialCoverage: { "@type": "Country", name: "Türkiye" },
            isBasedOn: ["https://www.tsb.org.tr/", "https://data.tuik.gov.tr/", "https://www.odmd.org.tr/"],
            variableMeasured: tr
              ? ["Prim üretimi", "Prim artışı", "Aylık enflasyon", "Yıllık enflasyon", "Reel prim değişimi", "Araç satışı", "Elektrikli otomobil payı", "Hibrit otomobil payı"]
              : ["Gross written premiums", "Premium growth", "Monthly inflation", "Annual inflation", "Real premium change", "Vehicle sales", "Electric car share", "Hybrid car share"],
          },
        ]
      : []),
    izYolu(dil, [{ ad: m.veriler, yol: m.veri_yol }]),
  );
}

export function VerilerSayfasi({ dil }: { dil: Dil }) {
  const m = METIN[dil];
  const veri = sektorVerisi(dil);
  return (
    <Sayfa {...yollar(dil)} aktif="veri" jsonLd={[jsonLd(dil)]}>
      <header className="sayfa-bas">
        <div className="wrap">
          <h1>{m.veriler}</h1>
          <p>{m.veri_acik}</p>
        </div>
      </header>
      <section className="sec gece" aria-label={m.veriler}>
        <div className="wrap">
          <div className="veri-not">
            <span className="rozet">{m.canli}</span>
            <span className="rozet aylik">{m.aylik}</span>
          </div>
          <ReelBuyume veri={veri} dil={dil} />
          <Karne dil={dil} />
          <Paneller veri={veri} dil={dil} />
          <Piyasa dil={dil} />
          <Kaynaklar dil={dil} />
        </div>
      </section>
    </Sayfa>
  );
}
