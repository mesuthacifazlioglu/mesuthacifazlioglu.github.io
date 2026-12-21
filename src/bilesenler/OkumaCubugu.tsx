"use client";

import { useEffect, useRef } from "react";

/** Sayfanın üstündeki okuma ilerlemesi. */
export function OkumaCubugu() {
  const cubuk = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    let kare = 0;
    const olc = () => {
      kare = 0;
      const metin = document.querySelector(".metin")?.getBoundingClientRect();
      if (!metin || !cubuk.current) return;
      const p = Math.min(1, Math.max(0, (window.innerHeight * 0.6 - metin.top) / metin.height));
      cubuk.current.style.setProperty("--p", p.toFixed(4));
    };
    const kaydir = () => {
      kare ||= requestAnimationFrame(olc);
    };
    olc();
    window.addEventListener("scroll", kaydir, { passive: true });
    return () => {
      window.removeEventListener("scroll", kaydir);
      cancelAnimationFrame(kare);
    };
  }, []);
  return (
    <div className="ilerleme" aria-hidden="true">
      <span ref={cubuk} />
    </div>
  );
}
