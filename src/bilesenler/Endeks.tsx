import Link from "next/link";
import { eksiMi } from "../lib/bicim.ts";
import { METIN, type Dil } from "../lib/metinler.ts";
import { donemMetni, type SektorVerisi } from "../lib/veri.ts";

/** Ana sayfanın girişindeki üç rakam. */
export function Endeks({ veri, dil }: { veri: SektorVerisi; dil: Dil }) {
  const tr = dil === "tr";
  const m = METIN[dil];
  const { buyume, satisAy, enflasyon } = veri;
  const satirlar: [string, string, string][] = [];
  if (buyume) satirlar.push([buyume.baslik, buyume.deger, `${buyume.aciklama}, TSB`]);
  if (enflasyon.yillik) {
    satirlar.push([
      tr ? "Yıllık enflasyon (TÜFE)" : "Annual inflation (CPI)",
      tr ? `%${enflasyon.yillik}` : `${enflasyon.yillik.replace(",", ".")}%`,
      `${donemMetni(enflasyon, dil)}, ${tr ? "TÜİK" : "TurkStat"}`,
    ]);
  }
  if (satisAy) {
    const ad = tr ? `Otomobil ve hafif ticari, ${satisAy.baslik.toLocaleLowerCase("tr")}` : `Car and LCV, ${satisAy.baslik}`;
    satirlar.push([ad, satisAy.deger, `${satisAy.aciklama}, ODMD`]);
  }
  if (!satirlar.length) return null;
  return (
    <aside className="endeks" aria-labelledby="endeks-h">
      <h2 id="endeks-h">{m.endeks}</h2>
      <dl>
        {satirlar.map(([ad, deger, not]) => (
          <div className="satir" key={ad}>
            <dt>{ad}</dt>
            <dd className={eksiMi(deger) ? "num eksi" : "num"}>{deger}</dd>
            <dd className="not">{not}</dd>
          </div>
        ))}
      </dl>
      <p className="endeks-alt">
        <Link href={m.veri_yol}>{m.endeks_alt}</Link>
      </p>
    </aside>
  );
}
