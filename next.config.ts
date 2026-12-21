import type { NextConfig } from "next";
import { BUYUK_BOYLAR, KUCUK_BOYLAR } from "./src/lib/gorselBoyutlari.ts";

const ayar: NextConfig = {
  output: "export", // GitHub Pages: site out/ klasörüne düz dosyalar olarak yazılır
  trailingSlash: true, // eski adresler aynen kalır: /yazilar/<slug>/
  reactStrictMode: true,
  images: {
    loader: "custom",
    loaderFile: "./src/lib/gorselYukleyici.ts",
    imageSizes: KUCUK_BOYLAR,
    deviceSizes: BUYUK_BOYLAR,
  },
  experimental: { globalNotFound: true },
};

export default ayar;
