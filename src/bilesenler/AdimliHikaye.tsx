"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import { azHareket } from "./Izle.tsx";

interface Props {
  etiket: string;
  dugmelerAdi: string;
  dugmeler: string[];
  adimlar: ReactNode[];
  grafik: ReactNode;
}

/** Kaydırdıkça adım adım açılan grafik. Hareket azaltma tercihinde bütün adımlar baştan görünür. */
export function AdimliHikaye({ etiket, dugmelerAdi, dugmeler, adimlar, grafik }: Props) {
  const kutu = useRef<HTMLDivElement>(null);
  const [adim, setAdim] = useState<number | null>(null);

  useEffect(() => {
    if (azHareket() || !kutu.current) return;
    setAdim(0);
    const ogeler = [...kutu.current.querySelectorAll<HTMLElement>(".adim")];
    const gozlemci = new IntersectionObserver(
      (girdiler) => {
        for (const g of girdiler) if (g.isIntersecting) setAdim(ogeler.indexOf(g.target as HTMLElement));
      },
      { rootMargin: "-45% 0px -45% 0px" },
    );
    ogeler.forEach((o) => gozlemci.observe(o));
    return () => gozlemci.disconnect();
  }, []);

  return (
    <div className="hikaye" ref={kutu}>
      <div className="adimlar">
        {adimlar.map((icerik, i) => (
          <div key={i} className={adim === i ? "adim aktif" : "adim"}>
            {icerik}
          </div>
        ))}
      </div>
      <figure className="grafik-sahne" aria-label={etiket} data-adim={adim ?? undefined}>
        <div className="grafik-yapis">
          {grafik}
          <div className="adim-dugmeler" role="group" aria-label={dugmelerAdi}>
            {dugmeler.map((ad, i) => (
              <button key={ad} type="button" aria-pressed={adim === i} onClick={() => setAdim(i)}>
                {ad}
              </button>
            ))}
          </div>
        </div>
      </figure>
    </div>
  );
}
