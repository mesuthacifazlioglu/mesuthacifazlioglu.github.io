import type { ReactNode } from "react";
import { METIN, SITE_METNI, type Dil } from "../lib/metinler.ts";
import { Altbilgi } from "./Altbilgi.tsx";
import { Bulten } from "./Bulten.tsx";
import { Ustbilgi, type MenuOgesi } from "./Ustbilgi.tsx";

export interface SayfaYolu {
  dil: Dil;
  yol: string;
  karsiYol?: string;
}

interface SayfaProps extends SayfaYolu {
  aktif?: MenuOgesi;
  jsonLd?: object[];
  children: ReactNode;
}

/** Üst bilgi, bülten ve alt bilgiyle birlikte tam sayfa. */
export function Sayfa({ dil, yol, karsiYol, aktif, jsonLd = [], children }: SayfaProps) {
  const karsi = karsiYol ?? SITE_METNI[dil === "tr" ? "en" : "tr"].ana;
  const yollar = { tr: dil === "tr" ? yol : karsi, en: dil === "en" ? yol : karsi };
  return (
    <>
      <a className="skip" href="#icerik">
        {METIN[dil].atla}
      </a>
      {jsonLd.map((veri, i) => (
        <script
          key={i}
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(veri).replaceAll("<", "\\u003c") }}
        />
      ))}
      <Ustbilgi dil={dil} yol={yol} yollar={yollar} aktif={aktif} />
      <main id="icerik">{children}</main>
      <Bulten dil={dil} />
      <Altbilgi dil={dil} yollar={yollar} />
    </>
  );
}
