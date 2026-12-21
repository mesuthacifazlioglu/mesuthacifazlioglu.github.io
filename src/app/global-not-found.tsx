import type { Metadata } from "next";
import { Kabuk } from "../bilesenler/Kabuk.tsx";
import { Sayfa } from "../bilesenler/Sayfa.tsx";

export const metadata: Metadata = { title: "Sayfa bulunamadı | Page not found", robots: { index: false } };

export default function BulunamadiSayfasi() {
  return (
    <Kabuk dil="tr">
      <Sayfa dil="tr" yol="/">
        <header className="sayfa-bas bulunamadi">
          <div className="wrap">
            <h1>Sayfa bulunamadı</h1>
            <p>
              Aradığınız sayfa taşınmış ya da hiç olmamış olabilir. <a className="baglanti" href="/yazilar/">Bütün yazılar</a>
            </p>
            <p lang="en">
              This page does not exist. <a className="baglanti" href="/en/posts/">All posts</a>
            </p>
          </div>
        </header>
      </Sayfa>
    </Kabuk>
  );
}
