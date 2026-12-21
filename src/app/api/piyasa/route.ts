import { piyasaGetir } from "../../../lib/piyasa.ts";

export const dynamic = "force-dynamic";

/** Piyasa verisi. Ziyaretçi dış kaynağa bağlanmaz; yanıt CDN'de 5 dakika saklanır, kaynak düşerse eskisi sunulur. */
export async function GET() {
  try {
    const veri = await piyasaGetir("no-store");
    if (Object.keys(veri).length === 0) throw new Error("Piyasa kaynağından okunabilir değer gelmedi");
    return Response.json(
      { zaman: new Date().toISOString(), veri },
      { headers: { "Cache-Control": "public, max-age=60, s-maxage=300, stale-while-revalidate=3600, stale-if-error=86400" } },
    );
  } catch (hata) {
    console.error("piyasa:", hata);
    return Response.json({ hata: "kaynak_yok" }, { status: 502, headers: { "Cache-Control": "no-store" } });
  }
}
