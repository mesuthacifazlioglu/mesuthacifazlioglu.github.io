import { bultenAdresi } from "../lib/bulten.ts";
import { BULTEN_METNI, METIN, type Dil } from "../lib/metinler.ts";
import { BultenFormu } from "./BultenFormu.tsx";

export function Bulten({ dil }: { dil: Dil }) {
  const adres = bultenAdresi();
  if (!adres) return null;
  return (
    <section className="bulten" id="abone" aria-labelledby="bulten-h">
      <div className="wrap bulten-grid">
        <h2 id="bulten-h">{METIN[dil].bulten_h}</h2>
        <div className="bulten-sag">
          <p>{BULTEN_METNI[dil].aciklama}</p>
          <BultenFormu dil={dil} adres={adres} />
        </div>
      </div>
    </section>
  );
}
