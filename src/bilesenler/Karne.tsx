import type { ReactNode } from "react";
import { ayAdi, bicim } from "../lib/bicim.ts";
import { CIZIM } from "../lib/cizim.ts";
import type { Dil } from "../lib/metinler.ts";
import { karneAylari, type KarneAyi } from "../lib/veri.ts";
import { KarneGrafigi } from "./KarneGrafigi.tsx";

type Olcek = (v: number) => number;
type Alan = Exclude<keyof KarneAyi, "yil" | "ay">;

const YOK = "—";

function metinler(dil: Dil) {
  const yuzde = (v: number | null, ondalik = 1, isaret = false) => (v === null ? YOK : bicim(v, dil, { ondalik, isaret }));
  const sayi = (v: number | null, ondalik = 0) => (v === null ? YOK : bicim(v, dil, { ondalik, yuzde: false, isaret: false }));
  const tr = dil === "tr";
  return {
    yuzde,
    sayi,
    baslik: tr ? "Ay ay sektör karnesi" : "The sector, month by month",
    aralik: (ilk: string, son: string) =>
      tr
        ? `${ilk} ile ${son} arası. Bir ayın değerini görmek için grafikte üzerine gelin ya da dokunun.`
        : `${ilk} to ${son}. Hover over or tap a month to see its figures.`,
    primBaslik: (geride: boolean) =>
      tr
        ? geride ? "Prim artışı enflasyonun altında kaldı" : "Prim artışı ve enflasyon"
        : geride ? "Premium growth stayed below inflation" : "Premium growth and inflation",
    primAciklama: tr
      ? "Yılbaşından o ay sonuna kadarki prim artışı ile yıllık enflasyon."
      : "Year-to-date premium growth against annual inflation.",
    primLejant: tr ? ["Prim artışı", "Yıllık enflasyon"] : ["Premium growth", "Annual inflation"],
    primKaynak: tr ? "TSB, TÜİK. Eksen sıfırdan başlamaz." : "TSB, TurkStat. The axis does not start at zero.",
    primOku: (x: KarneAyi) => {
      const [p, e, r] = [yuzde(x.prim_artis, 1, true), yuzde(x.tufe_yillik, 2), yuzde(x.reel, 1, true)];
      return tr ? `Prim ${p}, enflasyon ${e}, reel ${r}` : `Premiums ${p}, inflation ${e}, real ${r}`;
    },
    aracBaslik: tr ? "Her ay kaç araç satıldı?" : "How many vehicles were sold?",
    aracAciklama: tr
      ? "Otomobil ve hafif ticari araç, geçen yılın aynı ayıyla."
      : "Cars and light commercial vehicles, with the same month a year earlier.",
    aracLejant: tr ? ["Bu yıl", "Geçen yılın aynı ayı"] : ["This year", "Same month last year"],
    aracOku: (x: KarneAyi) => {
      const [a, g, d] = [sayi(x.arac), sayi(x.arac_gecen_yil), yuzde(x.arac_degisim, 1, true)];
      return tr ? `${a} adet, geçen yıl ${g} (${d})` : `${a} units, last year ${g} (${d})`;
    },
    elektrikBaslik: tr ? "Elektrifiye otomobil payı" : "Electrified share of new cars",
    elektrikAciklama: tr ? "Yılbaşından o ay sonuna kadar satılan otomobiller içinde." : "Year to date, among cars sold.",
    elektrikLejant: tr ? ["Elektrikli", "Hibrit"] : ["Electric", "Hybrid"],
    elektrikOku: (x: KarneAyi) => {
      const [t, e, h] = [yuzde(x.elektrifiye), yuzde(x.elektrikli), yuzde(x.hibrit)];
      return tr ? `Toplam ${t}: elektrikli ${e}, hibrit ${h}` : `Total ${t}: electric ${e}, hybrid ${h}`;
    },
    sutunlar: tr
      ? ["Ay", "Prim üretimi, yılbaşından (milyar TL)", "Prim artışı", "Aylık enflasyon", "Yıllık enflasyon", "Reel prim değişimi", "Araç satışı", "Geçen yıla göre", "Elektrifiye payı, yılbaşından"]
      : ["Month", "Premiums, year to date (TRY bn)", "Premium growth", "Monthly inflation", "Annual inflation", "Real premium change", "Vehicle sales", "Against last year", "Electrified share, year to date"],
    tabloAc: tr ? "Bütün rakamları tablo olarak göster" : "Show all figures as a table",
    dipnot: tr
      ? "Kaynak: TSB (basında yer alan aylık bültenler), TÜİK, ODMD aylık bültenleri. Prim ve elektrifiye payı yılbaşından itibaren birikimlidir; enflasyon ve araç satışı aylıktır. Reel değişim ve geçen yıla göre araç değişimi bu sitede hesaplanmıştır."
      : "Source: TSB (monthly releases as reported in the press), TurkStat, ODMD monthly releases. Premiums and the electrified share are cumulative from January; inflation and vehicle sales are monthly. Real change and the change in vehicle sales are calculated on this site.",
    bin: (v: number) => (v ? `${(v / 1000).toFixed(0)} ${tr ? "bin" : "k"}` : "0"),
    tamYuzde: (v: number) => bicim(v, dil, { ondalik: 0, isaret: false }),
  };
}

function aralik(bas: number, son: number, adim: number): number[] {
  return Array.from({ length: Math.floor((son - bas) / adim) + 1 }, (_, i) => bas + i * adim);
}

const dolu = (degerler: (number | null)[]) => degerler.filter((v): v is number => v !== null);

export function Karne({ dil }: { dil: Dil }) {
  const aylar = karneAylari();
  if (aylar.length < 2) return null;

  const m = metinler(dil);
  const { genislik, yukseklik, sol, ust, alt } = CIZIM;
  const adim = (genislik - sol) / aylar.length;
  const orta = (i: number) => sol + adim * (i + 0.5);
  const ayMetni = (x: KarneAyi) => `${ayAdi(x.ay, dil)} ${x.yil}`;

  /** Açıklanmayan aylarda kesilen çizgi; ucunda son değer noktası. */
  const cizgi = (alan: Alan, sinif: string, y: Olcek) => {
    const bolumler: string[][] = [[]];
    let uc: [number, number] | undefined;
    aylar.forEach((x, i) => {
      const v = x[alan];
      if (v === null) {
        bolumler.push([]);
        return;
      }
      uc = [orta(i), y(v)];
      bolumler.at(-1)?.push(uc.map((n) => n.toFixed(1)).join(" "));
    });
    return (
      <>
        {bolumler.filter((b) => b.length).map((b) => (
          <path key={b[0]} className={`kc ${sinif}`} d={`M${b.join("L")}`} />
        ))}
        {uc && <circle className={`kn ${sinif}`} cx={uc[0].toFixed(1)} cy={uc[1].toFixed(1)} r="4.5" />}
      </>
    );
  };

  const kutu = (i: number, sinif: string, tepe: number, taban: number) => {
    const en = adim * 0.6;
    return (
      <rect
        className={`kb ${sinif}`}
        x={(orta(i) - en / 2).toFixed(1)}
        y={tepe.toFixed(1)}
        width={en.toFixed(1)}
        height={Math.max(0, taban - tepe).toFixed(1)}
      />
    );
  };

  const grafik = (g: {
    baslik: string;
    aciklama: string;
    kaynak: string;
    lejant: [string, string][];
    enAz: number;
    enCok: number;
    basamak: number;
    eksen: (v: number) => string;
    okuma: (x: KarneAyi) => string;
    ciz: (y: Olcek) => ReactNode;
  }) => {
    const y: Olcek = (v) => ust + ((g.enCok - v) / (g.enCok - g.enAz)) * (yukseklik - ust - alt);
    const okumalar = aylar.map((x) => ({
      ay: ayMetni(x),
      etiket: ayAdi(x.ay, dil).slice(0, aylar.length < 12 || dil === "en" ? 3 : 1),
      okuma: g.okuma(x),
    }));
    const tam = okumalar.findLastIndex((o) => !o.okuma.includes(YOK));
    return (
      <KarneGrafigi
        baslik={g.baslik}
        aciklama={g.aciklama}
        kaynak={g.kaynak}
        lejant={g.lejant}
        cizgiler={aralik(g.enAz, g.enCok, g.basamak).map((v) => ({ y: y(v), etiket: g.eksen(v) }))}
        aylar={okumalar}
        varsayilan={tam < 0 ? aylar.length - 1 : tam}
      >
        {g.ciz(y)}
      </KarneGrafigi>
    );
  };

  const oranlar = dolu(aylar.flatMap((x) => [x.prim_artis, x.tufe_yillik]));
  const oranAlt = Math.floor(Math.min(...(oranlar.length ? oranlar : [0])) / 2) * 2;
  const oranUst = Math.max(oranAlt + 4, Math.ceil(Math.max(...(oranlar.length ? oranlar : [0])) / 2) * 2);
  const satisUst = Math.ceil(Math.max(1, ...dolu(aylar.flatMap((x) => [x.arac, x.arac_gecen_yil]))) / 50000) * 50000;
  const payUst = Math.max(60, Math.ceil(Math.max(0, ...dolu(aylar.map((x) => x.elektrifiye))) / 20) * 20);
  const farklar = dolu(aylar.map((x) => x.reel));
  const geride = farklar.length > 0 && Math.max(...farklar) < 0;

  return (
    <section className="karne" aria-labelledby="karne-h">
      <h3 id="karne-h">{m.baslik}</h3>
      <p className="karne-acik">{m.aralik(ayMetni(aylar[0]), ayMetni(aylar[aylar.length - 1]))}</p>
      <div className="karne-grid">
        {grafik({
          baslik: m.primBaslik(geride),
          aciklama: m.primAciklama,
          kaynak: m.primKaynak,
          lejant: [["k1 c", m.primLejant[0]], ["k2 c", m.primLejant[1]]],
          enAz: oranAlt,
          enCok: oranUst,
          basamak: oranUst - oranAlt <= 12 ? 2 : 10 * Math.ceil((oranUst - oranAlt) / 50),
          eksen: m.tamYuzde,
          okuma: m.primOku,
          ciz: (y) => (
            <>
              {cizgi("tufe_yillik", "k2", y)}
              {cizgi("prim_artis", "k1", y)}
            </>
          ),
        })}
        {grafik({
          baslik: m.aracBaslik,
          aciklama: m.aracAciklama,
          kaynak: "ODMD",
          lejant: [["k1", m.aracLejant[0]], ["k2 c", m.aracLejant[1]]],
          enAz: 0,
          enCok: satisUst,
          basamak: 50000,
          eksen: m.bin,
          okuma: m.aracOku,
          ciz: (y) =>
            aylar.map((x, i) => (
              <g key={ayMetni(x)}>
                {x.arac ? kutu(i, "k1", y(x.arac), y(0)) : null}
                {x.arac_gecen_yil ? (
                  <path
                    className="kc k2"
                    d={`M${(orta(i) - adim * 0.42).toFixed(1)} ${y(x.arac_gecen_yil).toFixed(1)}h${(adim * 0.84).toFixed(1)}`}
                  />
                ) : null}
              </g>
            )),
        })}
        {grafik({
          baslik: m.elektrikBaslik,
          aciklama: m.elektrikAciklama,
          kaynak: "ODMD",
          lejant: [["k1", m.elektrikLejant[0]], ["k2", m.elektrikLejant[1]]],
          enAz: 0,
          enCok: payUst,
          basamak: 20,
          eksen: m.tamYuzde,
          okuma: m.elektrikOku,
          ciz: (y) =>
            aylar.map((x, i) =>
              x.hibrit === null || x.elektrifiye === null ? null : (
                <g key={ayMetni(x)}>
                  {kutu(i, "k2", y(x.hibrit), y(0))}
                  {kutu(i, "k1", y(x.elektrifiye), y(x.hibrit) - 2)}
                </g>
              ),
            ),
        })}
      </div>
      <details className="karne-tablo">
        <summary>{m.tabloAc}</summary>
        <div className="kaydir" tabIndex={0} role="region" aria-label={m.baslik}>
          <table>
            <thead>
              <tr>
                {m.sutunlar.map((s) => (
                  <th key={s} scope="col">
                    {s}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {aylar.toReversed().map((x) => (
                <tr key={ayMetni(x)}>
                  <th scope="row">{ayMetni(x)}</th>
                  <td>{m.sayi(x.prim_toplam, 1)}</td>
                  <td>{m.yuzde(x.prim_artis, 1, true)}</td>
                  <td>{m.yuzde(x.tufe_aylik, 2)}</td>
                  <td>{m.yuzde(x.tufe_yillik, 2)}</td>
                  <td>{m.yuzde(x.reel, 1, true)}</td>
                  <td>{m.sayi(x.arac)}</td>
                  <td>{m.yuzde(x.arac_degisim, 1, true)}</td>
                  <td>{m.yuzde(x.elektrifiye)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
      <p className="panel-kaynak">{m.dipnot}</p>
    </section>
  );
}
