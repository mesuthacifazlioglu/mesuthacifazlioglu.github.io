import { METIN, type Dil } from "../lib/metinler.ts";
import { yamlOku } from "../lib/veri.ts";

interface Kaynak {
  ad: string;
  url: string;
  aciklama?: string;
  aciklama_en?: string;
}

export function Kaynaklar({ dil }: { dil: Dil }) {
  const kaynaklar = yamlOku<Kaynak[]>("kaynaklar.yml") ?? [];
  if (!kaynaklar.length) return null;
  return (
    <div className="kaynaklar">
      <span>{METIN[dil].kaynaklar}:</span>
      {kaynaklar.map((k) => (
        <a key={k.url} href={k.url} target="_blank" rel="noopener">
          {k.ad} <span>{dil === "en" ? k.aciklama_en : k.aciklama}</span>
        </a>
      ))}
    </div>
  );
}
