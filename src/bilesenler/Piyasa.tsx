import { METIN, type Dil } from "../lib/metinler.ts";
import { piyasaGetir, type PiyasaVerisi } from "../lib/piyasa.ts";
import { donemMetni, yamlOku, type Enflasyon } from "../lib/veri.ts";
import { CanliPiyasa } from "./CanliPiyasa.tsx";

/** Kurlar, altın ve BIST canlı (tarayıcı kaynaktan alır); enflasyon veri/piyasa.yml dosyasından, aylık. */
export async function Piyasa({ dil }: { dil: Dil }) {
  const m = METIN[dil];
  const enf = yamlOku<{ enflasyon?: Enflasyon }>("piyasa.yml")?.enflasyon ?? {};
  // Derleme anındaki değerler; sayfa açılınca tarayıcı canlı değerle günceller.
  const ilk: PiyasaVerisi = await piyasaGetir("force-cache").catch((hata: unknown) => {
    console.warn("Piyasa verisi derlemede alınamadı:", hata);
    return {};
  });
  const tr = dil === "tr";
  const aylik: [string, string | undefined][] = [
    [tr ? "Enflasyon, aylık" : "CPI, monthly", enf.aylik],
    [tr ? "Enflasyon, yıllık" : "CPI, annual", enf.yillik],
  ];
  return (
    <CanliPiyasa
      dil={dil}
      ilk={ilk}
      metin={{ baslik: m.piyasa, yukleniyor: m.piyasa_yukleniyor, canli: m.piyasa_canli, hata: m.piyasa_hata }}
    >
      {aylik.map(
        ([ad, deger]) =>
          deger && (
            <div className="pk" key={ad}>
              <div className="pa">
                <span className="rozet aylik" aria-hidden="true" />
                {ad}
              </div>
              <div className="pv">
                <b className="num">{tr ? `%${deger}` : `${deger.replace(",", ".")}%`}</b>
                <span className="pd">
                  {donemMetni(enf, dil)}, {tr ? "TÜİK" : "TurkStat"}
                </span>
              </div>
            </div>
          ),
      )}
    </CanliPiyasa>
  );
}
