"use client";

import type { Chart } from "chart.js";
import { useEffect, useRef } from "react";
import type { GrafikVerisi } from "../lib/markdown.ts";
import type { Dil } from "../lib/metinler.ts";
import { azHareket, useGorundu } from "./Izle.tsx";

const cssDegeri = (ad: string) => getComputedStyle(document.documentElement).getPropertyValue(ad).trim();

async function ciz(tuval: HTMLCanvasElement, g: GrafikVerisi, dil: Dil, sayi: string): Promise<Chart> {
  const { BarController, BarElement, CategoryScale, Chart, Legend, LinearScale, LineController, LineElement, PointElement, Tooltip } =
    await import("chart.js");
  Chart.register(BarController, BarElement, CategoryScale, Legend, LinearScale, LineController, LineElement, PointElement, Tooltip);
  Chart.getChart(tuval)?.destroy();

  const cizgi = g.tip === "line";
  const renkler = ["--signal", "--ink", "--t-sigorta", "--t-servis-agi", "--t-liderlik"].map(cssDegeri);
  const [murekkep, soluk, kagit, eksiRengi] = ["--ink", "--ink-2", "--paper", "--down"].map(cssDegeri);
  const yaz = (v: number | string) => {
    const n = Number(v);
    const s = Math.abs(n).toLocaleString(sayi);
    const eksi = n < 0 ? "\u2212" : "";
    return g.birim === "%" && dil === "tr" ? `${eksi}%${s}` : `${eksi}${s}${g.birim}`;
  };

  Chart.defaults.font.family = cssDegeri("--sans");
  return new Chart(tuval, {
    type: g.tip,
    data: {
      labels: g.etiketler,
      datasets: g.seriler.map((s, i) => {
        const renk = renkler[i % renkler.length];
        return {
          label: s.ad,
          data: s.degerler,
          backgroundColor: cizgi ? renk : s.degerler.map((v) => (v < 0 ? eksiRengi : renk)),
          borderColor: renk,
          borderWidth: cizgi ? 2.5 : 0,
          borderRadius: 0,
          tension: 0.25,
          pointRadius: cizgi ? 3 : 0,
          maxBarThickness: 64,
        };
      }),
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: azHareket() ? false : { duration: 900, easing: "easeOutQuart" },
      plugins: {
        legend: { display: g.seriler.length > 1, align: "start", labels: { color: murekkep, boxWidth: 10, boxHeight: 10 } },
        tooltip: {
          backgroundColor: murekkep,
          titleColor: kagit,
          bodyColor: kagit,
          cornerRadius: 0,
          displayColors: false,
          callbacks: { label: (c) => (c.dataset.label ? `${c.dataset.label}: ` : "") + yaz(c.parsed.y ?? 0) },
        },
      },
      scales: {
        x: { ticks: { color: soluk }, grid: { display: false }, border: { color: murekkep } },
        y: { ticks: { color: soluk, callback: yaz }, grid: { color: cssDegeri("--rule") }, border: { display: false } },
      },
    },
  });
}

/** Yazı içindeki grafik. Chart.js yalnızca grafik ekrana yaklaşınca indirilir; tema değişince yeniden çizilir. */
export function YaziGrafigi({ grafik, dil, sayi }: { grafik: GrafikVerisi; dil: Dil; sayi: string }) {
  const [kutu, gorundu] = useGorundu<HTMLElement>("0px 0px -12% 0px");
  const tuval = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (!gorundu || !tuval.current) return;
    const hedef = tuval.current;
    let cizim: Chart | undefined;
    let sira = 0; // yalnızca en son istenen çizim kalır
    const yenile = async () => {
      const benim = ++sira;
      const yeni = await ciz(hedef, grafik, dil, sayi);
      if (benim === sira) cizim = yeni;
      else yeni.destroy();
    };
    void yenile();
    const tema = new MutationObserver(() => void yenile());
    tema.observe(document.documentElement, { attributeFilter: ["data-tema"] });
    return () => {
      sira++;
      tema.disconnect();
      cizim?.destroy();
    };
  }, [gorundu, grafik, dil, sayi]);

  const ozet = grafik.seriler
    .map((s) => `${s.ad}: ${grafik.etiketler.map((e, i) => `${e} ${s.degerler[i]?.toLocaleString(sayi)}${grafik.birim}`).join(", ")}`)
    .join(". ");
  return (
    <figure ref={kutu} className={`grafik izle${gorundu ? " gorundu" : ""}`}>
      {grafik.baslik && <div className="grafik-baslik">{grafik.baslik}</div>}
      <div className="grafik-alan">
        <canvas ref={tuval} role="img" aria-label={`${grafik.baslik}. ${ozet}`} />
      </div>
      {grafik.kaynak && (
        <div className="grafik-kaynak">
          {dil === "tr" ? "Kaynak" : "Source"}: {grafik.kaynak}
        </div>
      )}
    </figure>
  );
}
