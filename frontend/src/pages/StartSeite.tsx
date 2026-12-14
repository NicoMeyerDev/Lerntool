/**
 * Start (Hub): wo stehe ich, was liegt liegen und ein großer Knopf zum Weitermachen.
 */
import { Link } from 'react-router'

import { useNachholen } from '../api/lernen'
import { HealthStatus } from '../components/HealthStatus'
import { Fehler, Laden } from '../components/Zustand'

/**
 * Zeigt Begrüßung, Liegengebliebenes und den Weiter-Knopf.
 *
 * Der Knopf führt zum ältesten liegengebliebenen Kapitel, sonst zum Bereich „Lernen“.
 *
 * @returns Die Startseite.
 */
export function StartSeite() {
  const nachholen = useNachholen()
  const erstes = nachholen.data?.eintraege[0]
  return (
    <div className="space-y-6">
      <h1 className="font-display text-3xl font-extrabold">Willkommen zurück</h1>
      <p className="text-text-muted">Ein Kapitel nach dem anderen. Das reicht.</p>
      {nachholen.isPending && <Laden />}
      {nachholen.isError && <Fehler text="Der Stand konnte nicht geladen werden." />}
      {nachholen.isSuccess && (
        <>
          <Link
            to={erstes === undefined ? '/lernen' : `/lektionen/${String(erstes.lektion_id)}`}
            className="flex min-h-16 items-center justify-center rounded-card bg-linear-to-r from-accent-cyan to-accent-violet px-6 py-4 text-center text-lg font-extrabold text-bg"
          >
            {erstes === undefined
              ? 'Weiter mit dem Lernen'
              : `Weiter mit Kapitel ${String(erstes.nummer)}: ${erstes.titel}`}
          </Link>
          <section
            aria-labelledby="liegengeblieben"
            className="rounded-card border border-border bg-surface p-5"
          >
            <h2 id="liegengeblieben" className="text-lg font-bold">
              Liegengeblieben
            </h2>
            <p className="mt-1 text-text-muted">
              {nachholen.data.anzahl === 0
                ? 'Nichts liegt zurück.'
                : `${String(nachholen.data.anzahl)} Kapitel warten auf dich.`}
            </p>
          </section>
        </>
      )}
      <HealthStatus />
    </div>
  )
}
