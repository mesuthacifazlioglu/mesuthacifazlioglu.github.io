"use client";

import { useState, type ReactNode } from "react";

interface Props {
  baslik: string;
  satirlar: { anahtar: string; konular: string[]; icerik: ReactNode }[];
  secenekler: { id: string; ad: string }[];
  metin: { konular: string; hepsi: string; bos: string };
}

export function DizinListesi({ baslik, satirlar, secenekler, metin }: Props) {
  const [secili, setSecili] = useState<string | null>(null);
  const uygun = (konular: string[]) => secili === null || konular.includes(secili);
  const dugme = (id: string | null, ad: string) => (
    <button key={id ?? "*"} type="button" aria-pressed={secili === id} onClick={() => setSecili(id)}>
      {ad}
    </button>
  );
  return (
    <div className="dizin">
      <div className="dizin-bas">
        <h3>{baslik}</h3>
        {secenekler.length > 0 && (
          <div className="filtre" role="group" aria-label={metin.konular}>
            {dugme(null, metin.hepsi)}
            {secenekler.map((s) => dugme(s.id, s.ad))}
          </div>
        )}
      </div>
      <ol>
        {satirlar.map((s) => (
          <li key={s.anahtar} hidden={!uygun(s.konular)}>
            {s.icerik}
          </li>
        ))}
      </ol>
      {!satirlar.some((s) => uygun(s.konular)) && <p className="bos">{metin.bos}</p>}
    </div>
  );
}
