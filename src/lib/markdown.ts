import path from "node:path";
import { load } from "js-yaml";
import { Marked, type Tokens } from "marked";
import sharp from "sharp";

export interface GrafikVerisi {
  tip: "bar" | "line";
  baslik: string;
  kaynak: string;
  birim: string;
  etiketler: string[];
  seriler: { ad: string; degerler: number[] }[];
}

export type Parca =
  | { tur: "html"; html: string }
  | { tur: "grafik"; grafik: GrafikVerisi }
  | { tur: "video"; id: string }
  | { tur: "resim"; src: string; alt: string; en: number; boy: number };

const YOUTUBE =
  /^\s*(?:https?:\/\/)?(?:www\.|m\.)?(?:youtube\.com\/(?:watch\?v=|shorts\/|embed\/)|youtu\.be\/)([\w-]{11})[^\s<"]*\s*$/;

const kacis = (s: string) =>
  s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");

function grafikOku(kod: string): GrafikVerisi {
  const g = (load(kod) ?? {}) as Record<string, unknown>;
  const seriler = (g.seriler ?? []) as { ad?: unknown; degerler?: unknown[] }[];
  return {
    tip: g.tip === "line" ? "line" : "bar",
    baslik: String(g.baslik ?? ""),
    kaynak: String(g.kaynak ?? ""),
    birim: String(g.birim ?? ""),
    etiketler: ((g.etiketler ?? []) as unknown[]).map(String),
    seriler: seriler.map((s) => ({ ad: String(s.ad ?? ""), degerler: (s.degerler ?? []).map(Number) })),
  };
}

const YEREL_RESIM = /^\/resimler\/[^?#]+\.(jpe?g|png|webp)$/i;

/** Depodaki resmin ölçüsü önceden bilinirse resim inerken metin kaymaz. */
async function olcu(src: string): Promise<{ en: number; boy: number } | null> {
  if (!YEREL_RESIM.test(src)) return null;
  try {
    const { width, height } = await sharp(path.join(process.cwd(), "resimler", decodeURIComponent(src.slice("/resimler/".length)))).metadata();
    return { en: width, boy: height };
  } catch {
    return null;
  }
}

/** Markdown gövdesini HTML, grafik, video ve resim parçalarına ayırır. */
export async function govdeParcalari(md: string): Promise<Parca[]> {
  const ozel: Parca[] = [];
  const olculer = new Map<string, { en: number; boy: number }>();
  const yerTutucu = (p: Parca) => `<!--parca:${ozel.push(p) - 1}-->`;

  const marked = new Marked({
    async: true,
    gfm: true,
    async walkTokens(t) {
      if (t.type !== "image") return;
      const { href } = t as Tokens.Image;
      const o = await olcu(href);
      if (o) olculer.set(href, o);
    },
    renderer: {
      code({ text, lang }) {
        if (lang !== "grafik") return false;
        return yerTutucu({ tur: "grafik", grafik: grafikOku(text) });
      },
      paragraph(t) {
        const video = YOUTUBE.exec(t.tokens.length === 1 && t.tokens[0].type === "link" ? t.tokens[0].href : t.text);
        if (video) return yerTutucu({ tur: "video", id: video[1] });
        const tek = t.tokens.length === 1 ? t.tokens[0] : undefined;
        const o = tek?.type === "image" ? olculer.get(tek.href) : undefined;
        if (tek?.type === "image" && o) return yerTutucu({ tur: "resim", src: tek.href, alt: tek.text, ...o });
        const ic = this.parser.parseInline(t.tokens);
        const kaynakca = /^<em>(?:Kaynak|Kaynaklar|Source|Sources)\s*:/.test(ic);
        return `<p${kaynakca ? ' class="kaynakca"' : ""}>${ic}</p>\n`;
      },
      link({ href, title, tokens }) {
        const dis = /^https?:\/\//.test(href) ? ' target="_blank" rel="noopener"' : "";
        const ek = title ? ` title="${kacis(title)}"` : "";
        return `<a href="${kacis(href)}"${ek}${dis}>${this.parser.parseInline(tokens)}</a>`;
      },
      image({ href, title, text }) {
        const ek = title ? ` title="${kacis(title)}"` : "";
        return `<img src="${kacis(href)}" alt="${kacis(text)}"${ek} loading="lazy" decoding="async">`;
      },
    },
  });

  const html = (await marked.parse(md))
    .replaceAll("<table>", '<div class="tablo" tabindex="0"><table>')
    .replaceAll("</table>", "</table></div>");

  return html
    .split(/<!--parca:(\d+)-->/)
    .map((p, i): Parca => (i % 2 ? ozel[Number(p)] : { tur: "html", html: p }))
    .filter((p) => p.tur !== "html" || p.html.trim());
}

/** Okuma süresi ve kelime sayısı için işaretlemesiz metin. */
export function duzMetin(md: string): string {
  return md
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/[#*_>[\]()!-]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}
