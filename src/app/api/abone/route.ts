import type { NextRequest } from "next/server";
import { abonelikCoz, HizSiniri } from "../../../lib/abonelik.ts";
import { bultenAdresi } from "../../../lib/bulten.ts";

const EN_FAZLA_BAYT = 2048;
const sinir = new HizSiniri(5, 10 * 60 * 1000);

const yanit = (durum: number, govde: object) =>
  Response.json(govde, { status: durum, headers: { "Cache-Control": "no-store" } });

function ayniSiteden(istek: NextRequest): boolean {
  const kaynak = istek.headers.get("origin");
  if (!kaynak || !URL.canParse(kaynak)) return false;
  return new URL(kaynak).host === (istek.headers.get("x-forwarded-host") ?? istek.headers.get("host"));
}

/**
 * Bülten kaydı. Buttondown anahtarı yalnızca sunucuda durur (BUTTONDOWN_API_KEY).
 * 5xx yanıtlarında tarayıcıdaki form Buttondown'un açık abonelik formuna geri döner.
 */
export async function POST(istek: NextRequest) {
  if (!ayniSiteden(istek)) return yanit(403, { hata: "izin_yok" });
  if (!istek.headers.get("content-type")?.startsWith("application/json")) return yanit(415, { hata: "tur" });
  if (Number(istek.headers.get("content-length") ?? 0) > EN_FAZLA_BAYT) return yanit(413, { hata: "buyuk" });

  const ip = istek.headers.get("x-real-ip") ?? istek.headers.get("x-forwarded-for")?.split(",")[0].trim() ?? "";
  if (!sinir.izinVar(ip || "bilinmiyor")) return yanit(429, { hata: "cok_istek" });

  const metin = await istek.text();
  if (metin.length > EN_FAZLA_BAYT) return yanit(413, { hata: "buyuk" });
  let ham: unknown;
  try {
    ham = JSON.parse(metin);
  } catch {
    return yanit(400, { hata: "gecersiz" });
  }
  const abone = abonelikCoz(ham);
  if (!abone) return yanit(400, { hata: "gecersiz" });
  if (abone.tuzak) return yanit(200, { tamam: true }); // bota başarılı görünür, kayıt yapılmaz

  const anahtar = process.env.BUTTONDOWN_API_KEY;
  if (!anahtar || !bultenAdresi()) return yanit(503, { hata: "kapali" });

  try {
    const sonuc = await fetch("https://api.buttondown.com/v1/subscribers", {
      method: "POST",
      headers: { Authorization: `Token ${anahtar}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        email_address: abone.eposta,
        tags: [abone.dil],
        type: "unactivated", // çift onay: kişi e-postadaki bağlantıya basmadan bülten gitmez
        ...(ip && { ip_address: ip }),
      }),
      signal: AbortSignal.timeout(8000),
    });
    if (sonuc.ok) return yanit(200, { tamam: true });

    const kod = ((await sonuc.json().catch(() => null)) as { code?: string } | null)?.code ?? "";
    // Adresin zaten kayıtlı olduğu dışarı söylenmez.
    if (/already_exists|already_premium/.test(kod)) return yanit(200, { tamam: true });
    console.error("abone: Buttondown", sonuc.status, kod);
    return yanit(kod === "email_invalid" ? 400 : 502, { hata: "kaydedilemedi" });
  } catch (hata) {
    console.error("abone:", hata instanceof Error ? hata.name : "bilinmeyen hata");
    return yanit(502, { hata: "kaydedilemedi" });
  }
}
