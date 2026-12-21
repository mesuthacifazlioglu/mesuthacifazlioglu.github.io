import Image from "next/image";
import Link from "next/link";
import { tarihMetni } from "../lib/bicim.ts";
import type { Yazi } from "../lib/icerik.ts";
import { KONULAR, kategoriAdi, kategoriKonusu, konudaMi, konuYolu } from "../lib/konular.ts";
import { METIN, type Dil } from "../lib/metinler.ts";
import { DizinListesi } from "./DizinListesi.tsx";

export function Kategori({ kategori, dil }: { kategori: string; dil: Dil }) {
  const konu = kategoriKonusu(kategori);
  const sinif = `kat k-${kategori}`;
  const ad = kategoriAdi(kategori, dil);
  return konu ? (
    <Link className={sinif} href={konuYolu(konu, dil)}>
      {ad}
    </Link>
  ) : (
    <span className={sinif}>{ad}</span>
  );
}

/** Kapak yoksa derlemede üretilen paylaşım görseli kullanılır. */
export function kapakAdresi(yazi: Yazi): string {
  return yazi.kapak || `/kapak/${yazi.dil}/${yazi.slug}.png`;
}

function Gorsel({ yazi, boyutlar, oncelik }: { yazi: Yazi; boyutlar: string; oncelik: boolean }) {
  if (!yazi.kapak && yazi.rakam) {
    return (
      <span className="rakam-gorsel">
        <b>{yazi.rakam}</b>
        <span>{yazi.rakamAciklama}</span>
      </span>
    );
  }
  const src = kapakAdresi(yazi);
  return (
    <Image
      src={src}
      alt=""
      width={1600}
      height={900}
      sizes={boyutlar}
      loading={oncelik ? "eager" : "lazy"}
      fetchPriority={oncelik ? "high" : undefined}
      unoptimized={!src.startsWith("/resimler/")}
    />
  );
}

interface KartProps {
  yazi: Yazi;
  sinif?: string;
  ozet?: boolean;
  oncelik?: boolean;
  boyutlar?: string;
}

export function YaziKarti({ yazi, sinif = "", ozet = true, oncelik = false, boyutlar = "(max-width: 620px) 100vw, (max-width: 900px) 50vw, 420px" }: KartProps) {
  return (
    <article className={`yazi-kart ${sinif}`}>
      <Link className="gorsel" href={yazi.url} tabIndex={-1} aria-hidden="true">
        <Gorsel yazi={yazi} boyutlar={boyutlar} oncelik={oncelik} />
      </Link>
      <Kategori kategori={yazi.kategori} dil={yazi.dil} />
      <h3>
        <Link href={yazi.url}>{yazi.baslik}</Link>
      </h3>
      {ozet && <p className="ozet">{yazi.ozet}</p>}
      <div className="meta">
        <time dateTime={yazi.tarih}>{tarihMetni(yazi.tarih, yazi.dil)}</time>
        <span>
          {yazi.dakika} {METIN[yazi.dil].dk}
        </span>
      </div>
    </article>
  );
}

interface DizinProps {
  yazilar: Yazi[];
  dil: Dil;
  baslik: string;
  filtre?: boolean;
}

/** Tarih sırasında yazı listesi; istenirse konu filtresiyle. */
export function Dizin({ yazilar, dil, baslik, filtre = false }: DizinProps) {
  const m = METIN[dil];
  const satirlar = yazilar.map((y) => ({
    anahtar: y.slug,
    konular: KONULAR.filter((k) => konudaMi(k, y)).map((k) => k.id),
    icerik: (
      <>
        <time dateTime={y.tarih}>{tarihMetni(y.tarih, dil)}</time>
        <Kategori kategori={y.kategori} dil={dil} />
        <div>
          <h4>
            <Link href={y.url}>{y.baslik}</Link>
          </h4>
          <p>{y.ozet}</p>
        </div>
        <span className="dk">
          {y.dakika} {m.dk}
        </span>
      </>
    ),
  }));
  const secenekler = filtre
    ? KONULAR.filter((k) => yazilar.some((y) => konudaMi(k, y))).map((k) => ({ id: k.id, ad: k.ad[dil] }))
    : [];
  return (
    <DizinListesi
      baslik={baslik}
      satirlar={satirlar}
      secenekler={secenekler}
      metin={{ konular: m.konular, hepsi: m.hepsi, bos: m.bos }}
    />
  );
}
