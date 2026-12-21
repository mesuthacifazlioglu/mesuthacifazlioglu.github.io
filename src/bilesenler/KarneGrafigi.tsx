"use client";

import { useState, type ReactNode } from "react";
import { CIZIM } from "../lib/cizim.ts";


export interface KarneOkumasi {
  ay: string;
  etiket: string;
  okuma: string;
}

interface Props {
  baslik: string;
  aciklama: string;
  kaynak: string;
  lejant: [sinif: string, ad: string][];
  cizgiler: { y: number; etiket: string }[];
  aylar: KarneOkumasi[];
  /** Başlangıçta okunan ay: bütün değerleri açıklanmış son ay. */
  varsayilan: number;
  children: ReactNode;
}

/** Tek karne grafiği: üzerine gelinen ya da dokunulan ayın değerleri grafiğin üstünde okunur. */
export function KarneGrafigi({ baslik, aciklama, kaynak, lejant, cizgiler, aylar, varsayilan, children }: Props) {
  const [secili, setSecili] = useState<number | null>(null);
  const { genislik, yukseklik, sol } = CIZIM;
  const adim = (genislik - sol) / aylar.length;
  const okunan = aylar[secili ?? varsayilan];
  const son = aylar[varsayilan];
  return (
    <figure className="karne-g">
      <h4>{baslik}</h4>
      <p>{aciklama}</p>
      <div className="karne-lej">
        {lejant.map(([sinif, ad]) => (
          <span key={ad} className={sinif}>
            {ad}
          </span>
        ))}
      </div>
      <div className="karne-oku">
        <b>{okunan.ay}</b>
        <span>{okunan.okuma}</span>
      </div>
      <svg
        viewBox={`0 0 ${genislik} ${yukseklik}`}
        role="img"
        aria-label={`${baslik}. ${son.ay}: ${son.okuma}`}
        onPointerLeave={(e) => e.pointerType === "mouse" && setSecili(null)}
      >
        {cizgiler.map(({ y, etiket }) => (
          <g key={etiket}>
            <path className="kg" d={`M${sol} ${y.toFixed(1)}H${genislik}`} />
            <text className="kt" x={sol - 6} y={(y + 4).toFixed(1)} textAnchor="end">
              {etiket}
            </text>
          </g>
        ))}
        {children}
        {aylar.map((a, i) => (
          <g key={a.ay}>
            <text className="kt" x={(sol + adim * (i + 0.5)).toFixed(1)} y={yukseklik - 6} textAnchor="middle">
              {a.etiket}
            </text>
            <rect
              className={secili === i ? "kh secili" : "kh"}
              x={(sol + adim * i).toFixed(1)}
              y="0"
              width={adim.toFixed(1)}
              height={yukseklik}
              onPointerOver={() => setSecili(i)}
              onClick={() => setSecili(i)}
            />
          </g>
        ))}
      </svg>
      <figcaption>{kaynak}</figcaption>
    </figure>
  );
}
