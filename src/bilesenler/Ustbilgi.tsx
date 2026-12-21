"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { METIN, SITE_METNI, type Dil } from "../lib/metinler.ts";
import { CEVIRI_HOST, DIGER_DILLER, YAZAR } from "../lib/site.ts";
import { AySimge, GunesSimge, KureSimge } from "./Simgeler.tsx";

export type MenuOgesi = "analiz" | "konu" | "veri" | "hk" | "cv";

interface Props {
  dil: Dil;
  yol: string;
  yollar: Record<Dil, string>;
  aktif?: MenuOgesi;
}

function TemaDugmesi({ etiket }: { etiket: string }) {
  const [koyu, setKoyu] = useState(false);
  useEffect(() => setKoyu(document.documentElement.dataset.tema === "koyu"), []);
  const degistir = () => {
    const yeni = document.documentElement.dataset.tema === "koyu" ? "acik" : "koyu";
    document.documentElement.dataset.tema = yeni;
    try {
      localStorage.setItem("tema", yeni);
    } catch {
      // depolama kapalıysa tercih yalnızca bu sayfada geçerli olur
    }
    setKoyu(yeni === "koyu");
  };
  return (
    <button className="ikon-dugme" id="tema" type="button" aria-label={etiket} title={etiket} aria-pressed={koyu} onClick={degistir}>
      <AySimge />
      <GunesSimge />
    </button>
  );
}

function DilSecici({ dil, yol, yollar }: Omit<Props, "aktif">) {
  const kutu = useRef<HTMLDetailsElement>(null);
  const t = SITE_METNI[dil];
  useEffect(() => {
    const kapat = (e: MouseEvent) => {
      if (kutu.current && !kutu.current.contains(e.target as Node)) kutu.current.open = false;
    };
    document.addEventListener("click", kapat);
    return () => document.removeEventListener("click", kapat);
  }, []);
  return (
    <details className="dil-secici" ref={kutu}>
      <summary aria-label={`${t.dil_menu}: ${dil.toUpperCase()}`}>
        <KureSimge />
        <span>{dil.toUpperCase()}</span>
      </summary>
      <div className="dil-liste">
        <a href={yollar.tr} hrefLang="tr" lang="tr" className={dil === "tr" ? "secili" : ""}>
          Türkçe
        </a>
        <a href={yollar.en} hrefLang="en" lang="en" className={dil === "en" ? "secili" : ""}>
          English
        </a>
        <div className="dil-ayrac">{t.diger_diller}</div>
        {DIGER_DILLER.map(([kod, ad]) => (
          <a
            key={kod}
            href={`${CEVIRI_HOST}${yol}?_x_tr_sl=${dil}&_x_tr_tl=${kod}&_x_tr_hl=${kod}`}
            rel="nofollow noopener"
            target="_blank"
            lang={kod}
          >
            {ad}
          </a>
        ))}
      </div>
    </details>
  );
}

export function Ustbilgi({ dil, yol, yollar, aktif }: Props) {
  const t = SITE_METNI[dil];
  const m = METIN[dil];
  const [acik, setAcik] = useState(false);
  const [kaydi, setKaydi] = useState(false);

  useEffect(() => {
    const kaydir = () => setKaydi(window.scrollY > 8);
    const tus = (e: KeyboardEvent) => e.key === "Escape" && setAcik(false);
    kaydir();
    window.addEventListener("scroll", kaydir, { passive: true });
    document.addEventListener("keydown", tus);
    return () => {
      window.removeEventListener("scroll", kaydir);
      document.removeEventListener("keydown", tus);
    };
  }, []);

  const menu: [MenuOgesi, string, string][] = [
    ["analiz", t.yazi_kok, m.m_analiz],
    ["konu", `${t.ana}#konular`, m.m_konu],
    ["veri", m.veri_yol, m.m_veri],
    ["hk", t.hk, t.menu_hakkimda],
    ["cv", t.cv, t.menu_cv],
  ];
  return (
    <header className={kaydi ? "mast kaydi" : "mast"}>
      <div className="wrap mast-in">
        <Link href={t.ana} className="wordmark">
          {YAZAR}
        </Link>
        <nav className={acik ? "nav acik" : "nav"} id="nav" aria-label={m.menu}>
          {menu.map(([oge, href, ad]) => (
            <Link key={oge} href={href} aria-current={aktif === oge ? "page" : undefined} onClick={() => setAcik(false)}>
              {ad}
            </Link>
          ))}
        </nav>
        <div className="araclar">
          <TemaDugmesi etiket={t.tema} />
          <DilSecici dil={dil} yol={yol} yollar={yollar} />
          <button
            className="ikon-dugme burger"
            id="burger"
            type="button"
            aria-label={m.menu}
            aria-expanded={acik}
            aria-controls="nav"
            onClick={() => setAcik(!acik)}
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" aria-hidden="true">
              <path d="M4 8h16M4 16h16" />
            </svg>
          </button>
        </div>
      </div>
    </header>
  );
}
