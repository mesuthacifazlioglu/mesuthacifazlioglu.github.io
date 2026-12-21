"use client";

import { useEffect, useRef, useState, type ComponentPropsWithoutRef } from "react";

export function azHareket(): boolean {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

/** Öğe ekrana ilk girdiğinde true olur ve öyle kalır. */
export function useGorundu<T extends Element>(kenar: string) {
  const ref = useRef<T>(null);
  const [gorundu, setGorundu] = useState(false);
  useEffect(() => {
    if (!ref.current) return;
    if (azHareket()) {
      setGorundu(true);
      return;
    }
    const gozlemci = new IntersectionObserver(
      ([g]) => {
        if (!g.isIntersecting) return;
        setGorundu(true);
        gozlemci.disconnect();
      },
      { rootMargin: kenar },
    );
    gozlemci.observe(ref.current);
    return () => gozlemci.disconnect();
  }, [kenar]);
  return [ref, gorundu] as const;
}

/** Görününce bir kez canlanan kutu (style.css içindeki .izle ve .gorundu). */
export function Izle({ className = "", ...kalan }: ComponentPropsWithoutRef<"div">) {
  const [ref, gorundu] = useGorundu<HTMLDivElement>("0px 0px -12% 0px");
  return <div ref={ref} className={`${className} izle${gorundu ? " gorundu" : ""}`} {...kalan} />;
}
