import { readFile } from "node:fs/promises";
import path from "node:path";
import { ImageResponse } from "next/og";
import { tarihMetni } from "../../../../lib/bicim.ts";
import { yaziBul, yazilar } from "../../../../lib/icerik.ts";
import { kategoriAdi } from "../../../../lib/konular.ts";
import type { Dil } from "../../../../lib/metinler.ts";
import { YAZAR } from "../../../../lib/site.ts";

export const dynamic = "force-static";
export const dynamicParams = false;

/** Kapağı olmayan yazıların paylaşım görseli derlemede üretilir. */
export function generateStaticParams() {
  return (["tr", "en"] as const).flatMap((dil) => yazilar(dil).map(({ slug }) => ({ dil, dosya: `${slug}.png` })));
}

const yaziTipi = (ad: string) => readFile(path.join(process.cwd(), "araclar/fonts", ad));

export async function GET(_: Request, { params }: { params: Promise<{ dil: string; dosya: string }> }) {
  const { dil, dosya } = (await params) as { dil: Dil; dosya: string };
  const yazi = yaziBul(dil, dosya.replace(/\.png$/, ""));
  if (!yazi) return new Response(null, { status: 404 });
  const [baslik, metin] = await Promise.all([yaziTipi("DMSerifDisplay-Regular.ttf"), yaziTipi("SchibstedGrotesk-500.ttf")]);
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          background: "#12244A",
          color: "#EEF1F6",
          borderTop: "10px solid #F2A541",
          padding: "66px 72px 48px",
          fontFamily: "Schibsted",
        }}
      >
        <div style={{ color: "#F2A541", fontSize: 26 }}>{kategoriAdi(yazi.kategori, dil)}</div>
        <div style={{ fontFamily: "DM Serif", fontSize: yazi.baslik.length > 60 ? 54 : 66, lineHeight: 1.15, marginTop: 24 }}>
          {yazi.baslik}
        </div>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            marginTop: "auto",
            borderTop: "2px solid #2A4170",
            paddingTop: 28,
            fontSize: 26,
          }}
        >
          <span>{YAZAR}</span>
          <span style={{ color: "#A9B8D2" }}>{tarihMetni(yazi.tarih, dil)}</span>
        </div>
      </div>
    ),
    {
      width: 1200,
      height: 675,
      fonts: [
        { name: "DM Serif", data: baslik },
        { name: "Schibsted", data: metin },
      ],
    },
  );
}
