import type { CSSProperties } from "react";
import { bicim, eksiMi } from "../lib/bicim.ts";
import type { Dil } from "../lib/metinler.ts";
import type { SektorVerisi } from "../lib/veri.ts";
import { Izle } from "./Izle.tsx";

function OtomotivPaneli({ veri, dil }: { veri: SektorVerisi; dil: Dil }) {
  const tr = dil === "tr";
  const pay = veri.elektrifiyePay;
  const olculer = [veri.elektrifiye, veri.satisYil, veri.satisAy].filter((k) => k !== undefined);
  return (
    <div className="panel">
      <h3>{tr ? "Pazar küçülüyor, karışım değişiyor." : "The market shrinks, the mix changes."}</h3>
      <p>
        {tr
          ? "Satılan araç sayısı düşerken her iki yeni otomobilden biri hibrit ya da elektrikli. Her kare, satılan 100 otomobilden birini gösterir."
          : "Unit sales are falling while one in two new cars is hybrid or electric. Each square is one in every 100 cars sold."}
      </p>
      <div className="panel-ic">
        {pay !== undefined && (
          <Izle className="waffle" role="img" aria-label={`${bicim(pay, dil, { isaret: false })} ${tr ? "elektrifiye" : "electrified"}`}>
            {Array.from({ length: 100 }, (_, i) => (
              <i key={i} className={i < Math.round(pay) ? "d" : ""} style={{ "--i": i } as CSSProperties} />
            ))}
          </Izle>
        )}
        <div className="olcu">
          {olculer.map((k) => (
            <div key={k.baslik}>
              <b className={eksiMi(k.deger) ? "num eksi" : "num"}>{k.deger}</b>
              <span>
                {k.baslik}, {k.aciklama}
              </span>
            </div>
          ))}
        </div>
      </div>
      <p className="panel-kaynak">
        {veri.otomotivKaynak}. <a href="https://www.odmd.org.tr/" target="_blank" rel="noopener">odmd.org.tr</a>
      </p>
    </div>
  );
}

function SigortaPaneli({ veri, dil, pay }: { veri: SektorVerisi; dil: Dil; pay: number }) {
  const tr = dil === "tr";
  const { tutar, tutarHayatDisi, buyume, buyumeHayatDisi } = veri;
  const payMetni = bicim(pay, dil, { ondalik: 0, isaret: false });
  return (
    <div className="panel">
      <h3>{tr ? "Primin büyük kısmı hayat dışı branşlardan." : "Most premium comes from non-life lines."}</h3>
      <p>
        {tr
          ? `Toplam ${tutar?.deger} prim üretiminin ${tutarHayatDisi?.deger} kadarı hayat dışı branşlardan. Hayat dışı payı yaklaşık ${payMetni}.`
          : `Of ${tutar?.deger} in total premiums, ${tutarHayatDisi?.deger} comes from non-life lines, a share of about ${payMetni}.`}
      </p>
      <Izle className="yigin">
        <div className="yigin-cubuk" role="img" aria-label={payMetni}>
          <span className="a" style={{ width: `${pay.toFixed(1)}%` }} />
        </div>
        <div className="yigin-etiket">
          <span>
            <b className="num">{tutarHayatDisi?.deger}</b>
            {tr ? "Hayat dışı" : "Non-life"}
          </span>
          <span style={{ textAlign: "right" }}>
            <b className="num">{bicim(100 - pay, dil, { ondalik: 0, isaret: false })}</b>
            {tr ? "Hayat (kalan)" : "Life (remainder)"}
          </span>
        </div>
      </Izle>
      {buyume && buyumeHayatDisi && (
        <div className="olcu" style={{ marginTop: 28, gridTemplateColumns: "1fr 1fr" }}>
          {[buyume, buyumeHayatDisi].map((k) => (
            <div key={k.baslik}>
              <b className="num">{k.deger}</b>
              <span>{k.baslik}</span>
            </div>
          ))}
        </div>
      )}
      <p className="panel-kaynak">
        {veri.sigortaKaynak}, {tutar?.aciklama}. {tr ? "Pay hesaplanmıştır." : "Share is calculated."}{" "}
        <a href="https://www.tsb.org.tr/" target="_blank" rel="noopener">tsb.org.tr</a>
      </p>
    </div>
  );
}

export function Paneller({ veri, dil }: { veri: SektorVerisi; dil: Dil }) {
  const otomotiv = veri.satisYil !== undefined || veri.elektrifiye !== undefined;
  if (!otomotiv && veri.hayatDisiPay === undefined) return null;
  return (
    <div className="paneller">
      {otomotiv && <OtomotivPaneli veri={veri} dil={dil} />}
      {veri.hayatDisiPay !== undefined && <SigortaPaneli veri={veri} dil={dil} pay={veri.hayatDisiPay} />}
    </div>
  );
}
