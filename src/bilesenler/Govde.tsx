import Image from "next/image";
import type { Parca } from "../lib/markdown.ts";
import { SITE_METNI, type Dil } from "../lib/metinler.ts";
import { YaziGrafigi } from "./YaziGrafigi.tsx";

function ParcaGoster({ parca, dil }: { parca: Parca; dil: Dil }) {
  switch (parca.tur) {
    case "grafik":
      return <YaziGrafigi grafik={parca.grafik} dil={dil} sayi={SITE_METNI[dil].sayi} />;
    case "video":
      return (
        <div className="video">
          <iframe
            src={`https://www.youtube-nocookie.com/embed/${parca.id}`}
            title="YouTube video"
            loading="lazy"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowFullScreen
          />
        </div>
      );
    case "resim":
      return (
        <p>
          <Image src={parca.src} alt={parca.alt} width={parca.en} height={parca.boy} sizes="(max-width: 760px) 100vw, 720px" />
        </p>
      );
    case "html":
      return null;
  }
}

/** Yazı gövdesi. HTML yalnızca depodaki Markdown dosyalarından üretilir, ziyaretçi girdisi içermez. */
export function Govde({ parcalar, dil }: { parcalar: Parca[]; dil: Dil }) {
  return (
    <div className="metin">
      {parcalar.map((p, i) =>
        p.tur === "html" ? (
          <div key={i} className="metin-parca" dangerouslySetInnerHTML={{ __html: p.html }} />
        ) : (
          <ParcaGoster key={i} parca={p} dil={dil} />
        ),
      )}
    </div>
  );
}
