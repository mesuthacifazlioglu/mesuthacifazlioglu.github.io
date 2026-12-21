import Script from "next/script";
import type { ReactNode } from "react";
import "../app/temel.css";
import "../../assets/style.css";
import type { Dil } from "../lib/metinler.ts";
import { ICERIK_POLITIKASI } from "../lib/icerikPolitikasi.ts";
import { CLOUDFLARE_ANALIZ_ANAHTARI } from "../lib/site.ts";

// Boyamadan önce çalışır: tema tercihini uygular ve "js" sınıfını ekler (ilk çizimde renk sıçraması olmaz).
const ILK_BETIK =
  'document.documentElement.classList.add("js");try{var t=localStorage.getItem("tema");if(t)document.documentElement.dataset.tema=t}catch(e){}';

// Google Çeviri'nin aynasında (translate.goog) politika eklenmez; yoksa çeviri betikleri engellenirdi.
const POLITIKA_BETIGI = `if(!/\\.translate\\.goog$/.test(location.hostname)){var m=document.createElement("meta");m.httpEquiv="Content-Security-Policy";m.content=${JSON.stringify(ICERIK_POLITIKASI)};document.head.appendChild(m)}`;

/** İki dilin ortak <html> kabuğu. */
export function Kabuk({ dil, children }: { dil: Dil; children: ReactNode }) {
  return (
    <html lang={dil} data-tema="acik" suppressHydrationWarning>
      <head>
        {process.env.NODE_ENV === "production" && <script dangerouslySetInnerHTML={{ __html: POLITIKA_BETIGI }} />}
        <link rel="preload" href="/assets/fonts/dm-serif-display-latin-400-normal.woff2" as="font" type="font/woff2" crossOrigin="" />
        <link rel="preload" href="/assets/fonts/schibsted-grotesk-latin-400-normal.woff2" as="font" type="font/woff2" crossOrigin="" />
        <script dangerouslySetInnerHTML={{ __html: ILK_BETIK }} />
      </head>
      <body>
        {children}
        <Script
          src="https://static.cloudflareinsights.com/beacon.min.js"
          data-cf-beacon={JSON.stringify({ token: CLOUDFLARE_ANALIZ_ANAHTARI })}
          strategy="afterInteractive"
        />
      </body>
    </html>
  );
}
