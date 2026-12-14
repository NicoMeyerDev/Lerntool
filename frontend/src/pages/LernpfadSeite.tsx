/**
 * Lernpfad: der Weg durch alle Stufen, Wochen als Stationen.
 */
import { Link } from 'react-router'

import { useThema, useThemen } from '../api/lernen'
import { Fehler, Laden } from '../components/Zustand'

/**
 * Zeigt die Stufen und Wochen eines Themas als Weg.
 *
 * @param props.slug - Kurzname des Themas.
 * @returns Die Stationen des Themas.
 */
function Weg({ slug }: { slug: string }) {
  const thema = useThema(slug)
  if (thema.isPending) {
    return <Laden />
  }
  if (thema.isError) {
    return <Fehler text="Der Lernpfad konnte nicht geladen werden." />
  }
  return (
    <section aria-labelledby={`pfad-${slug}`} className="space-y-6">
      <h2 id={`pfad-${slug}`} className="text-xl font-bold">
        {thema.data.titel}
      </h2>
      {thema.data.phasen.map((stufe) => (
        <div key={stufe.id}>
          <h3 className="font-bold text-accent-violet">
            Stufe {stufe.reihenfolge}: {stufe.titel}
          </h3>
          <ol className="mt-3 space-y-2 border-l-2 border-border pl-4">
            {stufe.lektionen.map((woche) => (
              <li key={woche.id}>
                <Link
                  to={`/lektionen/${String(woche.id)}`}
                  className="flex min-h-12 items-center rounded-lg border border-border bg-surface px-4 py-3 hover:border-accent-cyan"
                >
                  <span className="font-semibold">{woche.titel}</span>
                </Link>
              </li>
            ))}
            {stufe.projektaufgaben.map((projekt) => (
              <li key={projekt.id}>
                <Link
                  to={`/projekte/${String(projekt.id)}`}
                  className="flex min-h-12 items-center rounded-lg border border-accent-violet/50 bg-surface px-4 py-3 hover:border-accent-violet"
                >
                  <span className="font-semibold">Meilenstein: {projekt.titel}</span>
                </Link>
              </li>
            ))}
          </ol>
        </div>
      ))}
    </section>
  )
}

/**
 * Zeigt den Lernpfad aller aktiven Themen.
 *
 * @returns Die Seite „Lernpfad“.
 */
export function LernpfadSeite() {
  const themen = useThemen()
  return (
    <div className="space-y-8">
      <h1 className="font-display text-3xl font-extrabold">Lernpfad</h1>
      {themen.isPending && <Laden />}
      {themen.isError && <Fehler text="Die Themen konnten nicht geladen werden." />}
      {themen.isSuccess && themen.data.length === 0 && (
        <p className="text-text-muted">Noch keine Lerninhalte vorhanden.</p>
      )}
      {themen.isSuccess && themen.data.map((thema) => <Weg key={thema.id} slug={thema.slug} />)}
    </div>
  )
}
