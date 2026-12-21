import type { ImageLoaderProps } from "next/image";
import { BOYLANAN_UZANTI } from "./gorselBoyutlari.ts";

/** GitHub Pages'te görsel küçülten sunucu yok; derlemede hazırlanan kopyanın adresi verilir. */
export default function gorselYukleyici({ src, width }: ImageLoaderProps): string {
  return BOYLANAN_UZANTI.test(src) ? `/gorsel${src}-${width}.webp` : src;
}
