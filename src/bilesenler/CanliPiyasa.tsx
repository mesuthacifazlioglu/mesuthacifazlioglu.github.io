"use client";

import { useEffect, useState, type ReactNode } from "react";
import { bicim } from "../lib/bicim.ts";
import type { Dil } from "../lib/metinler.ts";
import type { PiyasaKodu, PiyasaVerisi } from "../lib/piyasa.ts";

const YENILEME_MS = 5 * 60 * 1000;

const KALEMLER: { kod: PiyasaKodu; ad: Record<Dil, string>; ondalik: number }[] = [
  { kod: "USD", ad: { tr: "Dolar / TL", en: "USD/TRY" }, ondalik: 4 },
  { kod: "EUR", ad: { tr: "Euro / TL", en: "EUR/TRY" }, ondalik: 4 },
  { kod: "GRA", ad: { tr: "Gram altın, TL", en: "Gold (g, TRY)" }, ondalik: 2 },
  { kod: "XU100", ad: { tr: "BIST 100", en: "BIST 100" }, ondalik: 0 },
];

interface Props {
  dil: Dil;
  ilk: PiyasaVerisi;
  metin: { baslik: string; yukleniyor: string; canli: string; hata: string };
  children: ReactNode;
}

export function CanliPiyasa({ dil, ilk, metin, children }: Props) {
  const [veri, setVeri] = useState(ilk);
  const [durum, setDurum] = useState(metin.yukleniyor);

  useEffect(() => {
    const iptal = new AbortController();
    const al = async () => {
      try {
        const yanit = await fetch("/api/piyasa/", { signal: iptal.signal });
        if (!yanit.ok) throw new Error(String(yanit.status));
        const { zaman, veri: yeni } = (await yanit.json()) as { zaman: string; veri: PiyasaVerisi };
        setVeri((eski) => ({ ...eski, ...yeni }));
        const saat = new Date(zaman).toLocaleTimeString(dil === "tr" ? "tr-TR" : "en-US", { hour: "2-digit", minute: "2-digit" });
        setDurum(metin.canli.replace("{saat}", saat));
      } catch {
        if (!iptal.signal.aborted) setDurum(metin.hata);
      }
    };
    void al();
    const sayac = setInterval(() => {
      if (!document.hidden) void al();
    }, YENILEME_MS);
    return () => {
      iptal.abort();
      clearInterval(sayac);
    };
  }, [dil, metin.canli, metin.hata]);

  return (
    <div className="piyasa" role="group" aria-labelledby="piyasa-h">
      <div className="piyasa-bas">
        <h3 id="piyasa-h">{metin.baslik}</h3>
        <span className="piyasa-durum" role="status">
          {durum}
        </span>
      </div>
      <div className="serit">
        {KALEMLER.map(({ kod, ad, ondalik }) => {
          const x = veri[kod];
          const yon = !x || x.degisim === 0 ? "" : x.degisim > 0 ? " up" : " down";
          return (
            <div className="pk" key={kod}>
              <div className="pa">
                <span className="rozet" aria-hidden="true" />
                {ad[dil]}
              </div>
              <div className="pv">
                <b className="num">{x ? bicim(x.satis, dil, { ondalik, yuzde: false, isaret: false }) : "—"}</b>
                <span className={`pd${yon}`}>{x ? bicim(x.degisim, dil, { ondalik: 2 }) : ""}</span>
              </div>
            </div>
          );
        })}
        {children}
      </div>
    </div>
  );
}
