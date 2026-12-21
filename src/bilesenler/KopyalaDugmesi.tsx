"use client";

import { useState } from "react";
import { BaglantiSimge } from "./Simgeler.tsx";

export function KopyalaDugmesi({ url, etiket, tamam }: { url: string; etiket: string; tamam: string }) {
  const [oldu, setOldu] = useState(false);
  const kopyala = async () => {
    try {
      await navigator.clipboard.writeText(url);
      setOldu(true);
      setTimeout(() => setOldu(false), 2400);
    } catch {
      window.prompt("Link:", url);
    }
  };
  return (
    <button type="button" className="kopyala" onClick={kopyala}>
      <BaglantiSimge />
      <span aria-live="polite">{oldu ? tamam : etiket}</span>
    </button>
  );
}
