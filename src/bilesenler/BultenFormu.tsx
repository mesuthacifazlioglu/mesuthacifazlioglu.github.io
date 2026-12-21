"use client";

import { useState, type FormEvent } from "react";
import { BULTEN_METNI, type Dil } from "../lib/metinler.ts";

type Durum = "bos" | "gonderiliyor" | "tamam" | "hata";

/**
 * Kayıt Buttondown'un açık abonelik formuna gider; kişi e-postadaki bağlantıyla onaylar. Yanıt "no-cors"
 * yüzünden okunamaz, yalnızca ağ hatası yakalanır. JavaScript kapalıysa form kendi başına çalışır.
 */
async function kaydet(form: HTMLFormElement): Promise<void> {
  await fetch(form.action, { method: "POST", body: new FormData(form), mode: "no-cors" });
}

export function BultenFormu({ dil, adres }: { dil: Dil; adres: string }) {
  const b = BULTEN_METNI[dil];
  const [durum, setDurum] = useState<Durum>("bos");

  async function gonder(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setDurum("gonderiliyor");
    try {
      await kaydet(e.currentTarget);
      setDurum("tamam");
    } catch {
      setDurum("hata");
    }
  }

  const kimlik = `bulten-eposta-${dil}`;
  return (
    <>
      <form className="bulten-form" action={adres} method="post" target="_blank" hidden={durum === "tamam"} onSubmit={gonder}>
        <label className="gizli" htmlFor={kimlik}>
          {b.yer}
        </label>
        <input id={kimlik} type="email" name="email" placeholder={b.yer} autoComplete="email" maxLength={254} required />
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
