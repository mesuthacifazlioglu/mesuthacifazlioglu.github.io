import { readdirSync, readFileSync } from "node:fs";
import path from "node:path";
import { load } from "js-yaml";
import { KATEGORI_EN } from "./konular.ts";
import { duzMetin } from "./markdown.ts";
import type { Dil } from "./metinler.ts";

export interface Yazi {
  dosya: string;
  dil: Dil;
  tarih: string;
  /** Yayından sonra içerik değiştiyse son güncelleme günü; yoksa yayın tarihi. */
  guncelleme: string;
  slug: string;
  url: string;
  baslik: string;
  kategori: string;
  ozet: string;
  /** Arama sonucunda görünen başlık ve açıklama; boşsa baslik ve ozet kullanılır. */
  seoBaslik: string;
  seoOzet: string;
  linkedin: string;
  kapak: string;
  rakam: string;
  rakamAciklama: string;
  sira: number;
  konular: string[];
  govde: string;
  kelime: number;
  dakika: number;
}

const TR_HARF: Record<string, string> = { ç: "c", ğ: "g", ı: "i", ö: "o", ş: "s", ü: "u", â: "a", î: "i", û: "u" };

export function slugla(metin: string): string {
  return metin
    .toLowerCase()
    .replace(/[çğıöşüâîû]/g, (h) => TR_HARF[h])
    .normalize("NFKD")
    .replace(/[^\x00-\x7f]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

export function yaziCoz(ad: string, ham: string, dil: Dil): Yazi {
  const m = /^---\n([\s\S]*?)\n---\n?([\s\S]*)$/.exec(ham.replaceAll("\r\n", "\n"));
  if (!m) throw new Error(`Ön bilgi (---) bulunamadı: ${ad}`);
  if (!/^\d{4}-\d{2}-\d{2}-/.test(ad)) throw new Error(`Dosya adı YYYY-AA-GG-... ile başlamalı: ${ad}`);

  const meta = (load(m[1]) ?? {}) as Record<string, unknown>;
  const alan = (k: string) => String(meta[k] ?? "").trim();
  const zorunlu = (k: string) => {
    const v = alan(k);
    if (!v) throw new Error(`'${k}' eksik: ${ad}`);
    return v;
  };

  const baslik = zorunlu("baslik");
  let kategori = zorunlu("kategori");
  if (kategori === "Mobilite" || kategori === "Mobility") kategori = "Otomotiv"; // eski kategori adı
  kategori = Object.entries(KATEGORI_EN).find(([, en]) => en === kategori)?.[0] ?? kategori;

  const konular = Array.isArray(meta.konular) ? meta.konular.map(String) : alan("konular").split(",");
  const guncelleme = meta.guncelleme instanceof Date ? meta.guncelleme.toISOString().slice(0, 10) : alan("guncelleme");
  if (guncelleme && !/^\d{4}-\d{2}-\d{2}$/.test(guncelleme)) throw new Error(`'guncelleme' YYYY-AA-GG olmalı: ${ad}`);

  const slug = slugla(ad.slice(11)) || slugla(baslik);
  const kelime = duzMetin(m[2]).split(" ").filter(Boolean).length;
  return {
    dosya: ad,
    dil,
    tarih: ad.slice(0, 10),
    guncelleme: guncelleme || ad.slice(0, 10),
    slug,
    url: `${dil === "tr" ? "/yazilar/" : "/en/posts/"}${slug}/`,
    baslik,
    kategori,
    ozet: zorunlu("ozet"),
    seoBaslik: alan("seo_baslik"),
    seoOzet: alan("seo_ozet"),
    linkedin: alan("linkedin"),
    kapak: alan("kapak"),
    rakam: alan("rakam"),
    rakamAciklama: alan("rakam_aciklama"),
    sira: Number(meta.sira) || 0,
    konular: konular.map((k) => k.trim()).filter(Boolean),
    govde: m[2],
    kelime,
    dakika: Math.max(1, Math.ceil(kelime / 200)),
  };
}

const onbellek = new Map<Dil, Yazi[]>();

/** Bir dildeki bütün yazılar, en yenisi başta. */
export function yazilar(dil: Dil): Yazi[] {
  const kayitli = onbellek.get(dil);
  if (kayitli && process.env.NODE_ENV === "production") return kayitli;
  const klasor = path.join(process.cwd(), "icerik", dil === "en" ? "en" : "");
  const liste = readdirSync(klasor)
    .filter((f) => f.endsWith(".md"))
    .map((f) => yaziCoz(f.slice(0, -3), readFileSync(path.join(klasor, f), "utf8"), dil))
    .sort((a, b) => b.tarih.localeCompare(a.tarih) || b.sira - a.sira || (a.slug < b.slug ? 1 : -1));
  onbellek.set(dil, liste);
  return liste;
}

export function yaziBul(dil: Dil, slug: string): Yazi | undefined {
  return yazilar(dil).find((y) => y.slug === slug);
}

/** Aynı dosya adındaki öbür dil sürümü. */
export function karsiYazi(yazi: Yazi): Yazi | undefined {
  return yazilar(yazi.dil === "tr" ? "en" : "tr").find((y) => y.dosya === yazi.dosya);
}

export function ilgiliYazilar(yazi: Yazi): Yazi[] {
  const digerleri = yazilar(yazi.dil).filter((y) => y.slug !== yazi.slug);
  const yakin = (y: Yazi) => y.kategori === yazi.kategori || y.konular.some((k) => yazi.konular.includes(k));
  return [...digerleri.filter(yakin), ...digerleri.filter((y) => !yakin(y))].slice(0, 3);
}
