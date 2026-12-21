import { Karne } from "../bilesenler/Karne.tsx";
import { Kaynaklar } from "../bilesenler/Kaynaklar.tsx";
import { Paneller } from "../bilesenler/Paneller.tsx";
import { Piyasa } from "../bilesenler/Piyasa.tsx";
import { ReelBuyume } from "../bilesenler/ReelBuyume.tsx";
import { Sayfa } from "../bilesenler/Sayfa.tsx";
import { METIN, type Dil } from "../lib/metinler.ts";
import { YAZAR } from "../lib/site.ts";
import { ustveri } from "../lib/ustveri.ts";
import { sektorVerisi } from "../lib/veri.ts";

const yollar = (dil: Dil) => ({ dil, yol: METIN[dil].veri_yol, karsiYol: METIN[dil === "tr" ? "en" : "tr"].veri_yol });

export function verilerUstveri(dil: Dil) {
  const m = METIN[dil];
  return ustveri({ ...yollar(dil), baslik: `${m.veriler} | ${YAZAR}`, aciklama: m.veri_acik });
}

export function VerilerSayfasi({ dil }: { dil: Dil }) {
  const m = METIN[dil];
  const veri = sektorVerisi(dil);
  return (
    <Sayfa {...yollar(dil)} aktif="veri">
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
