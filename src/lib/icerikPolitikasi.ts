/**
 * GitHub Pages yanıt başlığı ayarlamaya izin vermediği için içerik politikası <meta> ile verilir
 * (bu yolla frame-ancestors çalışmaz). Next.js'in satır içi betikleri 'unsafe-inline' gerektirir.
 */
export const ICERIK_POLITIKASI = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline' https://static.cloudflareinsights.com",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: https:",
  "font-src 'self'",
  "connect-src 'self' https://cloudflareinsights.com https://buttondown.com https://finans.truncgil.com",
  "frame-src https://www.youtube-nocookie.com",
  "form-action 'self' https://buttondown.com",
  "base-uri 'self'",
  "object-src 'none'",
].join("; ");
