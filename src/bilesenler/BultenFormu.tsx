"use client";

import { useState, type FormEvent } from "react";
import { BULTEN_METNI, type Dil } from "../lib/metinler.ts";

type Durum = "bos" | "gonderiliyor" | "tamam" | "hata";

/**
 * Kaydı önce /api/abone yapar. Sunucuda Buttondown anahtarı yoksa ya da geçici bir sorun varsa form
 * doğrudan Buttondown'a gönderilir; JavaScript kapalıysa da form tek başına çalışır.
 */
async function kaydet(form: HTMLFormElement, dil: Dil): Promise<boolean> {
  const alanlar = new FormData(form);
  const yanit = await fetch("/api/abone/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ eposta: alanlar.get("email"), dil, website: alanlar.get("website") }),
  }).catch(() => null);
  if (yanit?.ok) return true;
  if (yanit && yanit.status < 500) return false;
  alanlar.delete("website");
  await fetch(form.action, { method: "POST", body: alanlar, mode: "no-cors" });
  return true;
}

export function BultenFormu({ dil, adres }: { dil: Dil; adres: string }) {
  const b = BULTEN_METNI[dil];
  const [durum, setDurum] = useState<Durum>("bos");

  async function gonder(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setDurum("gonderiliyor");
    const oldu = await kaydet(e.currentTarget, dil).catch(() => false);
    setDurum(oldu ? "tamam" : "hata");
  }

  const kimlik = `bulten-eposta-${dil}`;
  return (
    <>
      <form className="bulten-form" action={adres} method="post" target="_blank" hidden={durum === "tamam"} onSubmit={gonder}>
        <label className="gizli" htmlFor={kimlik}>
          {b.yer}
        </label>
        <input id={kimlik} type="email" name="email" placeholder={b.yer} autoComplete="email" maxLength={254} required />
        <div className="bulten-tuzak" aria-hidden="true">
          <input type="text" name="website" tabIndex={-1} autoComplete="off" />
        </div>
        <input type="hidden" name="tag" value={dil} />
        <input type="hidden" name="embed" value="1" />
        <button type="submit" disabled={durum === "gonderiliyor"}>
          {durum === "gonderiliyor" ? b.gonderiliyor : b.dugme}
        </button>
      </form>
      <p className={`bulten-durum${durum === "tamam" ? " ok" : durum === "hata" ? " hata" : ""}`} role="status" aria-live="polite">
        {durum === "tamam" ? b.tamam : durum === "hata" ? b.hata : ""}
      </p>
    </>
  );
}
