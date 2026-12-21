const yuvarla = (n: number) => n.toFixed(1);

function Cizim({ konu }: { konu: string }) {
  switch (konu) {
    case "sigorta":
      return [66, 48, 30].map((y) => (
        <path key={y} className="ciz" pathLength={100} d={`M10 ${y} L48 ${y + 16} L86 ${y} L48 ${y - 16}Z`} />
      ));
    case "otomotiv":
      return (
        <>
          <path className="ciz" pathLength={100} d="M18.6 75 A34 34 0 1 1 77.4 75" />
          {Array.from({ length: 9 }, (_, i) => {
            const a = ((210 - i * 30) * Math.PI) / 180;
            const nokta = (r: number) => `${yuvarla(48 + r * Math.cos(a))} ${yuvarla(58 - r * Math.sin(a))}`;
            return <path key={i} d={`M${nokta(34)} L${nokta(27)}`} />;
          })}
          <path className="ciz" pathLength={100} d="M48 58 L68 36" />
          <circle className="dolu" cx="48" cy="58" r="4" />
        </>
      );
    case "tedarik":
      return (
        <>
          <circle className="dolu" cx="48" cy="48" r="6" />
          {Array.from({ length: 6 }, (_, i) => {
            const a = ((90 + i * 60) * Math.PI) / 180;
            const x = yuvarla(48 + 34 * Math.cos(a));
            const y = yuvarla(48 - 34 * Math.sin(a));
            return (
              <g key={i}>
                <path className="ciz" pathLength={100} d={`M48 48 L${x} ${y}`} />
                <circle cx={x} cy={y} r="5" />
              </g>
            );
          })}
        </>
      );
    case "servis-agi":
      return (
        <>
          {Array.from({ length: 25 }, (_, i) => (
            <circle key={i} className="dolu" cx={12 + (i % 5) * 18} cy={12 + Math.floor(i / 5) * 18} r="2" />
          ))}
          <path className="ciz" pathLength={100} d="M12 84 L30 66 L48 66 L48 48 L66 30 L84 30 L84 12" />
          <circle cx="12" cy="84" r="5" />
          <circle cx="84" cy="12" r="5" />
        </>
      );
    case "liderlik":
      return (
        <>
          <path d="M8 88 H88" />
          <path className="ciz" pathLength={100} d="M8 80 H28 V62 H46 V44 H64 V26 H84 V10" />
        </>
      );
    case "teknoloji": {
      const dolu = new Set([1, 4, 6, 7, 9, 14]);
      return Array.from({ length: 16 }, (_, i) => (
        <rect
          key={i}
          className={dolu.has(i) ? "dolu" : ""}
          x={8 + (i % 4) * 21}
          y={8 + Math.floor(i / 4) * 21}
          width="17"
          height="17"
        />
      ));
    }
    default:
      return null;
  }
}

/** Her konunun kendi çizgi motifi; renk tek ayırt edici olmasın diye. */
export function Motif({ konu }: { konu: string }) {
  return (
    <svg className="motif" viewBox="0 0 96 96" aria-hidden="true" focusable="false">
      <Cizim konu={konu} />
    </svg>
  );
}
