import Image from "next/image";
import Link from "next/link";
import type { ReactNode } from "react";
import { Sayfa } from "../bilesenler/Sayfa.tsx";
import { LinkedInSimge } from "../bilesenler/Simgeler.tsx";
import { Dizin } from "../bilesenler/YaziKarti.tsx";
import { yazilar } from "../lib/icerik.ts";
import { METIN, SITE_METNI, type Dil } from "../lib/metinler.ts";
import { LINKEDIN, PORTRE, SITE, YAZAR } from "../lib/site.ts";
import { ustveri } from "../lib/ustveri.ts";
import { yamlOku } from "../lib/veri.ts";
import { graf, izYolu, siteRef, yazarRef } from "../lib/yapisalVeri.ts";

type IkiDilli<K extends string, T> = Record<`${K}_${Dil}`, T>;

type Is = { sirket: string } & IkiDilli<"rol" | "tarih", string> & Partial<IkiDilli<"maddeler", string[]>>;
type Okul = { yil: string | number } & IkiDilli<"okul" | "bolum", string>;
type Ozgecmis = { linkedin: string; deneyim?: Is[]; egitim?: Okul[] } & IkiDilli<"konum" | "unvan" | "ozet", string> &
  Partial<IkiDilli<"yetkinlikler" | "sertifikalar" | "diller", string[]>>;
type Hakkimda = { isler?: IkiDilli<"baslik" | "metin", string>[] } & IkiDilli<"giris" | "iletisim", string> &
  Partial<IkiDilli<"one_cikanlar" | "uluslararasi" | "gelisim", string[]>>;

function zorunlu<T>(dosya: string): T {
  const veri = yamlOku<T>(dosya);
  if (!veri) throw new Error(`veri/${dosya} bulunamadı`);
  return veri;
}

const oteki = (dil: Dil): Dil => (dil === "tr" ? "en" : "tr");
const cvYollari = (dil: Dil) => ({ dil, yol: SITE_METNI[dil].cv, karsiYol: SITE_METNI[oteki(dil)].cv });
const hkYollari = (dil: Dil) => ({ dil, yol: SITE_METNI[dil].hk, karsiYol: SITE_METNI[oteki(dil)].hk });

function profilVerisi(dil: Dil, ad: string, yol: string) {
  return graf(
    dil,
    { "@type": "ProfilePage", url: SITE + yol, name: `${ad} | ${YAZAR}`, inLanguage: dil, isPartOf: siteRef, mainEntity: yazarRef },
    izYolu(dil, [{ ad, yol }]),
  );
}

function Profil({ yan, children }: { yan: ReactNode; children: ReactNode }) {
  return (
    <div className="wrap profil">
      <aside className="profil-yan">
        <Image src={PORTRE} alt={YAZAR} width={260} height={260} sizes="(max-width: 900px) 120px, 260px" loading="eager" />
        {yan}
      </aside>
      <div className="profil-ana">{children}</div>
    </div>
  );
}

function KucukBaslik({ children }: { children: ReactNode }) {
  return <h2 style={{ fontSize: "var(--t-s)", fontWeight: 600, color: "var(--ink-2)", marginBottom: 12 }}>{children}</h2>;
}

function DuzListe({ ogeler = [] }: { ogeler?: string[] }) {
  return (
    <ul className="duz-liste">
      {ogeler.map((x) => (
        <li key={x}>{x}</li>
      ))}
    </ul>
  );
}

/* ---------- Özgeçmiş ---------- */

export function cvUstveri(dil: Dil) {
  return ustveri({
    ...cvYollari(dil),
    baslik: `${YAZAR} ${dil === "tr" ? "Özgeçmiş: Tedarik ve Hizmet Ağı Yönetimi" : "CV: Vendor and Network Management"}`,
    aciklama: SITE_METNI[dil].cv_aciklama,
    tur: "profile",
  });
}

export function CvSayfasi({ dil }: { dil: Dil }) {
  const T = (tr: string, en: string) => (dil === "tr" ? tr : en);
  const cv = zorunlu<Ozgecmis>("ozgecmis.yml");
  return (
    <Sayfa {...cvYollari(dil)} aktif="cv" jsonLd={[profilVerisi(dil, SITE_METNI[dil].menu_cv, SITE_METNI[dil].cv)]}>
      <header className="sayfa-bas">
        <div className="wrap">
          <h1>{YAZAR}</h1>
          <p>{cv[`unvan_${dil}`]}</p>
        </div>
      </header>
      <Profil
        yan={
          <div className="linkler yazdir-gizle">
            <a className="dugme" href={T("/assets/Mesut-Hacifazlioglu-Ozgecmis.pdf", "/assets/Mesut-Hacifazlioglu-CV.pdf")} download>
              {T("PDF olarak indir", "Download CV (PDF)")}
            </a>
            <a className="baglanti" href={cv.linkedin} target="_blank" rel="noopener">LinkedIn</a>
            <span className="uyari">{cv[`konum_${dil}`]}</span>
          </div>
        }
      >
        <section id="about" className="blok">
          <h2>{T("Özet", "Summary")}</h2>
          <p>{cv[`ozet_${dil}`]}</p>
        </section>
        <section id="experience" className="blok">
          <h2>{T("Deneyim", "Experience")}</h2>
          {cv.deneyim?.map((d) => (
            <div className="is" key={d.rol_en + d.tarih_en}>
              <div className="is-ust">
                <div>
                  <strong>{d[`rol_${dil}`]}</strong>
                  <span>{d.sirket}</span>
                </div>
                <div className="is-tarih">{d[`tarih_${dil}`]}</div>
              </div>
              <ul>
                {d[`maddeler_${dil}`]?.map((x) => (
                  <li key={x}>{x}</li>
                ))}
              </ul>
            </div>
          ))}
        </section>
        <section className="blok">
          <h2>{T("Eğitim", "Education")}</h2>
          {cv.egitim?.map((o) => (
            <div className="is" key={o.okul_en + o.yil}>
              <div className="is-ust">
                <div>
                  <strong>{o[`okul_${dil}`]}</strong>
                  <span>{o[`bolum_${dil}`]}</span>
                </div>
                <div className="is-tarih">{o.yil}</div>
              </div>
            </div>
          ))}
        </section>
        <section className="blok">
          <h2>{T("Yetkinlikler", "Skills")}</h2>
          <div className="etiketler">
            {cv[`yetkinlikler_${dil}`]?.map((y) => (
              <span key={y}>{y}</span>
            ))}
          </div>
        </section>
        <section className="blok iki">
          <div>
            <KucukBaslik>{T("Sertifikalar", "Certifications")}</KucukBaslik>
            <p>{cv[`sertifikalar_${dil}`]?.join(", ")}</p>
          </div>
          <div>
            <KucukBaslik>{T("Diller", "Languages")}</KucukBaslik>
            <p>{cv[`diller_${dil}`]?.join(", ")}</p>
          </div>
        </section>
        <section id="writing" className="blok yazdir-gizle">
          <h2>{T("Son yazılar", "Latest posts")}</h2>
          <Dizin yazilar={yazilar(dil).slice(0, 4)} dil={dil} baslik={T("Analizler", "Analyses")} />
        </section>
      </Profil>
    </Sayfa>
  );
}

/* ---------- Hakkımda ---------- */

export function hakkimdaUstveri(dil: Dil) {
  return ustveri({
    ...hkYollari(dil),
    baslik: `${YAZAR} ${dil === "tr" ? "kimdir?" : "| About"}`,
    aciklama: SITE_METNI[dil].hk_aciklama,
    tur: "profile",
  });
}

const IS_RENKLERI = ["k-servis-agi", "k-sigorta", "k-tedarik"];

export function HakkimdaSayfasi({ dil }: { dil: Dil }) {
  const T = (tr: string, en: string) => (dil === "tr" ? tr : en);
  const t = SITE_METNI[dil];
  const hk = zorunlu<Hakkimda>("hakkimda.yml");
  return (
    <Sayfa {...hkYollari(dil)} aktif="hk" jsonLd={[profilVerisi(dil, t.menu_hakkimda, t.hk)]}>
      <header className="sayfa-bas">
        <div className="wrap">
          <h1>{T("Hakkımda", "About me")}</h1>
          <p>
            {YAZAR}. {t.rol}
          </p>
        </div>
      </header>
      <Profil
        yan={
          <div className="linkler">
            <a className="dugme" href={LINKEDIN} target="_blank" rel="noopener">
              <LinkedInSimge />
              LinkedIn
            </a>
            <Link className="baglanti" href={t.cv}>{t.cv_gor}</Link>
          </div>
        }
      >
        <section className="blok">
          <h2>{T("Kısaca", "In short")}</h2>
          <p>{hk[`giris_${dil}`]}</p>
        </section>
        <section className="blok">
          <h2>{T("Ne yapıyorum?", "What I do")}</h2>
          <div className="isler">
            {hk.isler?.map((x, i) => (
              <div key={x.baslik_en} className={IS_RENKLERI[i % IS_RENKLERI.length]}>
                <strong>{x[`baslik_${dil}`]}</strong>
                <span>{x[`metin_${dil}`]}</span>
              </div>
            ))}
          </div>
        </section>
        <section className="blok">
          <h2>{T("Öne çıkanlar", "Highlights")}</h2>
          <DuzListe ogeler={hk[`one_cikanlar_${dil}`]} />
        </section>
        <section className="blok iki">
          <div>
            <KucukBaslik>{T("Uluslararası çalışma", "International work")}</KucukBaslik>
            <DuzListe ogeler={hk[`uluslararasi_${dil}`]} />
          </div>
          <div>
            <KucukBaslik>{T("Eğitim ve gelişim", "Education & development")}</KucukBaslik>
            <DuzListe ogeler={hk[`gelisim_${dil}`]} />
          </div>
        </section>
        <section className="blok">
          <h2>{T("Burada ne yazıyorum?", "What I write about")}</h2>
          <p>{t.lead}</p>
          <Dizin yazilar={yazilar(dil).slice(0, 3)} dil={dil} baslik={T("Son yazılar", "Latest posts")} />
          <p style={{ marginTop: 20 }}>
            <Link className="baglanti" href={t.yazi_kok}>{METIN[dil].tum_analizler}</Link>
          </p>
        </section>
        <section className="blok">
          <h2>{T("İletişim", "Get in touch")}</h2>
          <p>{hk[`iletisim_${dil}`]}</p>
          <p className="uyari">
            {T("Bu sitedeki görüşler kişiseldir ve Allianz'ı temsil etmez.", "Views on this site are my own and do not represent Allianz.")}
          </p>
        </section>
      </Profil>
    </Sayfa>
  );
}
