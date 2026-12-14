/**
 * Start (Hub): wo stehe ich, zuletzt erledigtes Kapitel, Liegengebliebenes und ein großer Knopf
 * zum Weitermachen. Gestaltet nach dem Entwurf (Neuplanung 2027, Abschnitt 10).
 */
import { Link } from 'react-router'

import { useStart } from '../api/lernen'
import { Fortschrittsbalken } from '../components/Fortschrittsbalken'
import { HealthStatus } from '../components/HealthStatus'
import { Fehler, Laden } from '../components/Zustand'

/** Kleine Überschrift über den Karten. */
const KARTENKOPF = 'text-xs font-semibold tracking-[0.08em] text-accent-cyan uppercase'

/**
 * Zeigt Begrüßung, „Wo du stehst“ und „Liegen geblieben“.
 *
 * @returns Die Startseite.
 */
export function StartSeite() {
  const start = useStart()
  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <div>
        {start.data?.woche?.woche != null && (
          <p className="text-[13px] text-text-muted">
            Lernwoche {start.data.woche.woche} von {start.data.woche_gesamt}
          </p>
        )}
        <h1 className="mt-1 font-display text-3xl font-bold tracking-tight sm:text-4xl">
          Willkommen zurück
        </h1>
        <p className="mt-2 text-sm text-accent-violet italic">
          „Verstehen vor Tempo. Ein Kapitel nach dem anderen.“
        </p>
      </div>

      {start.isPending && <Laden />}
      {start.isError && <Fehler text="Der Stand konnte nicht geladen werden." />}
      {start.isSuccess && (
        <>
          <section
            aria-labelledby="wo-du-stehst"
            className="space-y-3 rounded-[20px] border border-border bg-surface p-5"
          >
            <h2 id="wo-du-stehst" className={KARTENKOPF}>
              Wo du stehst
            </h2>
            {start.data.woche === null ? (
              <p>Gerade ist nichts offen. Neue Inhalte erscheinen, sobald sie fertig sind.</p>
            ) : (
              <>
                <p className="font-display text-[21px] font-bold">{start.data.woche.titel}</p>
                <Fortschrittsbalken
                  aktuell={start.data.woche.kapitel_erledigt}
                  gesamt={start.data.woche.kapitel_gesamt}
                  beschriftung={`${String(start.data.woche.kapitel_erledigt)} von ${String(start.data.woche.kapitel_gesamt)} Kapiteln`}
                />
                {start.data.woche.projekttag !== null && (
                  <p className="text-[13px] text-text-muted">
                    Projekttag am Freitag: {start.data.woche.projekttag}
                  </p>
                )}
              </>
            )}
            {start.data.zuletzt !== null && (
              <p className="text-sm text-[#c7cedd]">
                Zuletzt abgeschlossen:{' '}
                <b className="text-text">
                  Kapitel {start.data.zuletzt.nummer} · {start.data.zuletzt.titel}
                </b>
              </p>
            )}
            <Link
              to={
                start.data.naechstes === null
                  ? '/lernen'
                  : `/lektionen/${String(start.data.naechstes.lektion_id)}`
              }
              className="mt-1 flex min-h-[52px] items-center justify-center rounded-xl bg-accent-cyan px-5 text-center text-[17px] font-bold text-[#06202a] shadow-[0_8px_28px_rgba(34,211,238,0.28)]"
            >
              {start.data.naechstes === null
                ? 'Weiter mit dem Lernen'
                : `Weiter mit Kapitel ${String(start.data.naechstes.nummer)}: ${start.data.naechstes.titel}`}
            </Link>
          </section>

          <Link
            to="/lernen"
            className="flex min-h-[68px] items-center gap-3.5 rounded-[20px] border border-border bg-surface px-4 py-3.5 hover:border-[#3b4a75]"
          >
            <span
              aria-hidden="true"
              className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-[#2a2110] text-warning"
            >
              !
            </span>
            <span className="min-w-0 flex-1">
              <span className="block text-[15px] font-semibold">Liegen geblieben</span>
              <span className="mt-0.5 block text-[13px] text-text-muted">
                {start.data.liegen_geblieben === 0
                  ? 'Nichts liegt zurück.'
                  : `${String(start.data.liegen_geblieben)} Kapitel warten auf dich.`}
              </span>
            </span>
            <span aria-hidden="true" className="text-text-muted">
              ›
            </span>
          </Link>
        </>
      )}
      <HealthStatus />
    </div>
  )
}
