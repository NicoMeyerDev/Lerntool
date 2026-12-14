/**
 * Lernen: Themen mit ihren Wochenmodulen und der Bereich „Nachholen“.
 */
import { Link } from 'react-router'

import { useNachholen, useThemen } from '../api/lernen'
import { Fehler, Laden } from '../components/Zustand'

/**
 * Zeigt den Bereich „Nachholen“ und alle aktiven Themen als Karten.
 *
 * @returns Die Seite „Lernen“.
 */
export function LernenSeite() {
  const themen = useThemen()
  const nachholen = useNachholen()
  return (
    <div className="space-y-8">
      <h1 className="font-display text-3xl font-extrabold">Lernen</h1>

      <Link
        to="/heimweg"
        className="flex min-h-14 items-center justify-between rounded-card border border-accent-violet/50 bg-accent-violet/10 px-5 font-semibold hover:border-accent-violet"
      >
        <span>Heimweg-Quiz</span>
        <span aria-hidden="true">→</span>
      </Link>

      <section aria-labelledby="nachholen">
        <h2 id="nachholen" className="text-xl font-bold text-accent-violet">
          Nachholen
        </h2>
        {nachholen.isPending && <Laden />}
        {nachholen.isError && <Fehler text="Die Nachhol-Liste konnte nicht geladen werden." />}
        {nachholen.isSuccess && nachholen.data.anzahl === 0 && (
          <p className="mt-2 text-text-muted">Nichts liegt zurück.</p>
        )}
        {nachholen.isSuccess && nachholen.data.anzahl > 0 && (
          <>
            <p className="mt-2 text-text-muted">
              {nachholen.data.anzahl === 1
                ? '1 Kapitel ist liegen geblieben.'
                : `${String(nachholen.data.anzahl)} Kapitel sind liegen geblieben.`}{' '}
              Der Plan verschiebt sich nicht.
            </p>
            <ul className="mt-3 space-y-2">
              {nachholen.data.eintraege.map((eintrag) => (
                <li key={eintrag.abschnitt_id}>
                  <Link
                    to={`/lektionen/${String(eintrag.lektion_id)}`}
                    className="block min-h-12 rounded-lg border border-border bg-surface px-4 py-3 hover:border-accent-cyan"
                  >
                    <span className="font-semibold">
                      Kapitel {eintrag.nummer}: {eintrag.titel}
                    </span>
                    <span className="block text-sm text-text-muted">
                      {eintrag.woche_titel}, dran seit {eintrag.faellig_am}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </>
        )}
      </section>

      <section aria-labelledby="themen">
        <h2 id="themen" className="text-xl font-bold text-accent-violet">
          Deine Themen
        </h2>
        {themen.isPending && <Laden />}
        {themen.isError && <Fehler text="Die Themen konnten nicht geladen werden." />}
        {themen.isSuccess && themen.data.length === 0 && (
          <p className="mt-2 text-text-muted">Noch keine Lerninhalte vorhanden.</p>
        )}
        {themen.isSuccess && (
          <ul className="mt-3 grid gap-4 sm:grid-cols-2">
            {themen.data.map((thema) => (
              <li key={thema.id}>
                <Link
                  to={`/themen/${thema.slug}`}
                  className="block h-full rounded-card border border-border bg-surface p-5 transition-colors hover:border-accent-cyan"
                >
                  <h3 className="text-lg font-bold">{thema.titel}</h3>
                  {thema.beschreibung !== '' && (
                    <p className="mt-2 text-text-muted">{thema.beschreibung}</p>
                  )}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  )
}
