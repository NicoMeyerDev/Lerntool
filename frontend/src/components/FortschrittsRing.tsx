/**
 * Fortschrittsring mit Prozentzahl in der Mitte.
 */

/**
 * Zeigt als Ring, wie viel von einem Ganzen erledigt ist.
 *
 * @param props.aktuell - Erledigter Teil.
 * @param props.gesamt - Gesamtzahl (bei 0 zeigt der Ring 0 %).
 * @param props.beschriftung - Text für Screenreader (z. B. „1 von 8 Bauteilen“).
 * @returns Einen zugänglichen Ring (`role="img"`).
 */
export function FortschrittsRing({
  aktuell,
  gesamt,
  beschriftung,
}: {
  aktuell: number
  gesamt: number
  beschriftung: string
}) {
  const prozent = gesamt > 0 ? Math.max(0, Math.min(100, Math.round((aktuell / gesamt) * 100))) : 0
  const radius = 52
  const umfang = 2 * Math.PI * radius
  return (
    <div
      role="img"
      aria-label={`${beschriftung}, ${String(prozent)} Prozent`}
      className="relative size-36"
    >
      <svg viewBox="0 0 120 120" className="size-full -rotate-90" aria-hidden="true">
        <circle cx="60" cy="60" r={radius} fill="none" strokeWidth="10" className="stroke-border" />
        <circle
          cx="60"
          cy="60"
          r={radius}
          fill="none"
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={umfang}
          strokeDashoffset={umfang * (1 - prozent / 100)}
          className="stroke-accent-cyan"
        />
      </svg>
      <span
        aria-hidden="true"
        className="absolute inset-0 flex items-center justify-center font-display text-3xl font-extrabold"
      >
        {prozent} %
      </span>
    </div>
  )
}
