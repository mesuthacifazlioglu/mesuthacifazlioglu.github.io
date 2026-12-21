import Link from "next/link";
import type { CSSProperties, ReactNode } from "react";
import { bicim } from "../lib/bicim.ts";
import { METIN, type Dil } from "../lib/metinler.ts";
import { donemMetni, type SektorVerisi } from "../lib/veri.ts";
import { AdimliHikaye } from "./AdimliHikaye.tsx";

interface Adim {
  baslik: string;
  metin: ReactNode;
}

interface Anlatim {
  adimlar: [Adim, Adim, Adim];
  formul: string;
  adlar: [string, string][];
}

/** Metin veriye göre değişir; prim verisi poliçe adedi hakkında bir şey söylemez. */
function anlatim(veri: SektorVerisi, dil: Dil): Anlatim | null {
  if (!veri.reel || !veri.buyume) return null;
  const { nominal, nominalOndalik, tufe, reel } = veri.reel;
  const geride = reel < 0;
  const donemSigorta = veri.buyume.aciklama.split(",")[0];
  const donemEnf = donemMetni(veri.enflasyon, dil);
  const tutar = <strong>{veri.tutar?.deger ?? ""}</strong>;
  const artis = <strong>{bicim(nominal, dil, { ondalik: nominalOndalik })}</strong>;
  const enflasyon = <strong>{bicim(tufe, dil, { ondalik: 2, isaret: false })}</strong>;
  const gercek = <strong>{bicim(reel, dil)}</strong>;
  const n = bicim(nominal, dil, { ondalik: nominalOndalik, yuzde: false, isaret: false });
  const c = bicim(tufe, dil, { ondalik: 2, yuzde: false, isaret: false });

  if (dil === "tr") {
    return {
      adimlar: [
        {
          baslik: geride ? "Sigorta sektörü büyüyor gibi görünüyor." : "Sigorta primleri büyüyor.",
          metin: <>Türkiye&apos;de sigorta prim üretimi {donemSigorta} döneminde {tutar} oldu. Bir yıl öncesine göre artış {artis}.</>,
        },
        {
          baslik: geride ? "Ama enflasyon daha yüksek." : "Bunun bir kısmı enflasyon.",
          metin: (
            <>
              Yıllık enflasyon {enflasyon} ({donemEnf}, TÜİK).{" "}
              {geride ? "Prim büyümesi enflasyonun gerisinde kaldı." : "Prim büyümesi enflasyonun üzerinde."}
            </>
          ),
        },
        {
          baslik: geride ? "Enflasyondan arındırınca büyüme kayboluyor." : "Enflasyondan arındırınca kalan büyüme.",
          metin: <>Reel değişim yaklaşık {gercek}. Bence fark artık hasar ve tedarik tarafında yaratılacak.</>,
        },
      ],
      formul: `Hesap: (1 + ${n} / 100) ÷ (1 + ${c} / 100) − 1. Kaba bir yaklaşımdır: prim büyümesi ${donemSigorta} kümülatif, enflasyon ${donemEnf} yıllık; dönemler birebir örtüşmez. Prim verisi poliçe adedini göstermez.`,
      adlar: [
        ["Nominal prim büyümesi", `TSB, ${donemSigorta}`],
        ["Yıllık enflasyon", `TÜİK, ${donemEnf}`],
        ["Reel büyüme", "Hesaplanan, yaklaşık"],
      ],
    };
  }
  return {
    adimlar: [
      {
        baslik: geride ? "The insurance sector looks like it is growing." : "Insurance premiums are growing.",
        metin: <>Gross written premiums in Turkey reached {tutar} in {donemSigorta}. That is {artis} on a year earlier.</>,
      },
      {
        baslik: geride ? "But inflation is higher." : "Part of that is inflation.",
        metin: (
          <>
            Annual inflation was {enflasyon} ({donemEnf}, TurkStat).{" "}
            {geride ? "Premium growth lagged behind inflation." : "Premium growth outpaced inflation."}
          </>
        ),
      },
      {
        baslik: geride ? "Adjust for inflation and the growth disappears." : "What is left after inflation.",
        metin: <>Real change is roughly {gercek}. In my view, the difference now has to be made in claims and procurement.</>,
      },
    ],
    formul: `Method: (1 + ${n} / 100) ÷ (1 + ${c} / 100) − 1. A rough approximation: premium growth is cumulative for ${donemSigorta}, inflation is the ${donemEnf} annual rate, so the periods do not match exactly. Premium data does not show the number of policies.`,
    adlar: [
      ["Nominal premium growth", `TSB, ${donemSigorta}`],
      ["Annual inflation", `TurkStat, ${donemEnf}`],
      ["Real growth", "Derived, approximate"],
    ],
  };
}

function Cubuklar({ veri, dil, adlar }: { veri: SektorVerisi; dil: Dil; adlar: [string, string][] }) {
  if (!veri.reel) return null;
  const { nominal, nominalOndalik, tufe, reel } = veri.reel;
  const alt = Math.min(0, reel, nominal, tufe) - 6;
  const ust = Math.max(nominal, tufe, 0) * 1.55 + 2;
  const olcek = (v: number) => ((v - alt) / (ust - alt)) * 100;
  const sifir = olcek(0);
  const degerler = [
    { sinif: "c-nom", v: nominal, ondalik: nominalOndalik, isaret: true },
    { sinif: "c-enf", v: tufe, ondalik: 2, isaret: false },
    { sinif: "c-reel", v: reel, ondalik: 1, isaret: true },
  ];
  return (
    <div className="cubuklar">
      {degerler.map(({ sinif, v, ondalik, isaret }, i) => (
        <div key={sinif} className={`cubuk ${sinif}${v < 0 ? " negatif" : ""}`}>
          <div className="cubuk-ad">
            {adlar[i][0]}
            <small>{adlar[i][1]}</small>
          </div>
          <div
            className="iz"
            style={
              {
                "--sifir": `${sifir.toFixed(2)}%`,
                "--sol": `${olcek(Math.min(0, v)).toFixed(2)}%`,
                "--gen": `${Math.abs(olcek(v) - sifir).toFixed(2)}%`,
              } as CSSProperties
            }
          >
            <span className="dolgu" />
            <span className="deger num">{bicim(v, dil, { ondalik, isaret })}</span>
          </div>
        </div>
      ))}
    </div>
  );
}

/** Nominal ve reel prim büyümesi. kisa: ana sayfadaki adımsız özet. */
export function ReelBuyume({ veri, dil, kisa = false }: { veri: SektorVerisi; dil: Dil; kisa?: boolean }) {
  const a = anlatim(veri, dil);
  if (!a) return null;
  const tr = dil === "tr";
  const m = METIN[dil];
  const [ilk, orta, son] = a.adimlar;
  const etiket = tr ? "Nominal ve reel prim büyümesi" : "Nominal and real premium growth";
  const cubuklar = <Cubuklar veri={veri} dil={dil} adlar={a.adlar} />;
  const kaynak = (
    <figcaption className="grafik-alt">
      {veri.sigortaKaynak}; {tr ? "TÜİK. Reel büyüme bu sitede hesaplanmıştır." : "TurkStat. Real growth is calculated on this site."}
    </figcaption>
  );

  if (kisa) {
    return (
      <div className="hikaye kisa">
        <div className="adimlar">
          <div className="ozet-metin">
            <h3>{son.baslik}</h3>
            <p>
              {ilk.metin} {orta.metin}
            </p>
            <p>{son.metin}</p>
            <p>
              <Link className="baglanti" href={m.veri_yol}>
                {m.veri_tumu}
              </Link>
            </p>
          </div>
        </div>
        <figure className="grafik-sahne" aria-label={etiket}>
          <div className="grafik-yapis">
            {cubuklar}
            {kaynak}
          </div>
        </figure>
      </div>
    );
  }
  return (
    <AdimliHikaye
      etiket={etiket}
      dugmelerAdi={tr ? "Adımlar" : "Steps"}
      dugmeler={[...m.adim]}
      adimlar={a.adimlar.map((x, i) => (
        <div key={x.baslik}>
          <h3>{x.baslik}</h3>
          <p>{x.metin}</p>
          {i === 2 && <p className="formul">{a.formul}</p>}
        </div>
      ))}
      grafik={
        <>
          {cubuklar}
          {kaynak}
        </>
      }
    />
  );
}
