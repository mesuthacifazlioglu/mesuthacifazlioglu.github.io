import type { NextConfig } from "next";

const gelistirme = process.env.NODE_ENV === "development";

/**
 * Sayfalar statik üretildiği için istek başına nonce verilemez; Next.js'in satır içi betikleri için
 * script-src'de 'unsafe-inline' gerekir. Betik dosyaları yalnızca bu siteden ve Cloudflare Analytics'ten yüklenir.
 */
const ICERIK_POLITIKASI = [
  "default-src 'self'",
  `script-src 'self' 'unsafe-inline'${gelistirme ? " 'unsafe-eval'" : ""} https://static.cloudflareinsights.com`,
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: https:",
  "font-src 'self'",
  `connect-src 'self'${gelistirme ? " ws:" : ""} https://cloudflareinsights.com https://buttondown.com`,
  "frame-src https://www.youtube-nocookie.com",
  "form-action 'self' https://buttondown.com",
  "frame-ancestors 'none'",
  "base-uri 'self'",
  "object-src 'none'",
].join("; ");

const BIR_YIL = "public, max-age=31536000, immutable";

const ayar: NextConfig = {
  trailingSlash: true, // eski adresler aynen kalır: /yazilar/<slug>/
  poweredByHeader: false,
  reactStrictMode: true,
  images: {
    formats: ["image/avif", "image/webp"],
    localPatterns: [{ pathname: "/resimler/**" }, { pathname: "/_next/static/media/**" }],
    minimumCacheTTL: 60 * 60 * 24 * 30,
  },
  experimental: { globalNotFound: true },
  outputFileTracingIncludes: { "/api/abone": ["./veri/bulten.yml"] },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "Content-Security-Policy", value: ICERIK_POLITIKASI },
          { key: "Strict-Transport-Security", value: "max-age=31536000" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=(), payment=(), browsing-topics=()" },
        ],
      },
      { source: "/assets/fonts/:dosya*", headers: [{ key: "Cache-Control", value: BIR_YIL }] },
    ];
  },
};

export default ayar;
