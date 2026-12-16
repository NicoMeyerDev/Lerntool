/**
 * Lernen: Themen mit ihren Wochenmodulen und der Bereich „Nachholen“.
 */
import { Link } from 'react-router'

import { useHeimwegStatistik, useNachholen, useStart, useThemen } from '../api/lernen'
import { Fortschrittsbalken } from '../components/Fortschrittsbalken'
import { Fehler, Laden } from '../components/Zustand'

/**
 * Große Karte „Weiter, wo du aufgehört hast“: das nächste Kapitel mit dem Stand der Woche.
 * Ist nichts offen, bleibt die Karte weg.
 *
 * @returns Die Karte oder nichts.
 */
function WeiterKarte() {
  const start = useStart()
  if (start.isPending) {
    return <Laden />
  }
  if (start.isError) {
    return <Fehler text="Der Stand konnte nicht geladen werden." />
  }
  const { naechstes, woche } = start.data
  if (naechstes === null) {
    return null
  }
  return (
    <section aria-labelledby="weiter" className="space-y-3">
      <h2 id="weiter" className="sr-only">
        Weiter, wo du aufgehört hast
      </h2>
      <Link
        to={`/lektionen/${String(naechstes.lektion_id)}`}
        className="block rounded-card border border-accent-cyan/60 bg-surface p-5 shadow-[0_8px_28px_rgba(34,211,238,0.18)] hover:border-accent-cyan"
      >
        <span
          aria-hidden="true"
          className="text-xs font-semibold tracking-[0.08em] text-accent-cyan uppercase"
        >
          Weiter, wo du aufgehört hast
        </span>
        <span className="mt-2 block font-display text-2xl font-bold">
          Kapitel {naechstes.nummer}: {naechstes.titel}
        </span>
        {woche !== null && (
          <span className="mt-1 block text-sm text-text-muted">{woche.titel}</span>
        )}
        <span className="mt-4 flex min-h-12 items-center justify-center rounded-xl bg-accent-cyan px-5 text-center text-[17px] font-bold text-[#06202a]">
          Weitermachen
        </span>
      </Link>
      {woche !== null && (
        <Fortschrittsbalken
          aktuell={woche.kapitel_erledigt}
          gesamt={woche.kapitel_gesamt}
          beschriftung={`${String(woche.kapitel_erledigt)} von ${String(woche.kapitel_gesamt)} Kapiteln dieser Woche`}
        />
      )}
    </section>
  )
}

/**
 * Karte zum Heimweg-Quiz mit kurzer Erklärung und der Zahl der fälligen Karten.
 *
 * @returns Der Link zum Heimweg-Quiz.
 */
function HeimwegKarte() {
  const statistik = useHeimwegStatistik()
  return (
    <Link
      to="/heimweg"
      className="flex min-h-14 items-center justify-between gap-4 rounded-card border border-accent-violet/50 bg-accent-violet/10 px-5 py-3 hover:border-accent-violet"
    >
      <span>
        <span className="block font-semibold">Heimweg-Quiz</span>
        <span className="block text-sm text-text-muted">
          Kurze Wiederholungsrunde, fällige Fragen zuerst.
          {statistik.isSuccess &&
            ` Jetzt fällig: ${String(statistik.data.faellig)} ${statistik.data.faellig === 1 ? 'Karte' : 'Karten'}.`}
        </span>
      </span>
      <span aria-hidden="true">→</span>
    </Link>
  )
}

/**
 * Zeigt „Weiter“, das Heimweg-Quiz, den Bereich „Nachholen“ und alle aktiven Themen als Karten.
 *
 * @returns Die Seite „Lernen“.
 */
export function LernenSeite() {
  const themen = useThemen()
  const nachholen = useNachholen()
  return (
    <div className="space-y-8">
      <h1 className="font-display text-3xl font-extrabold">Lernen</h1>

      <WeiterKarte />

      <HeimwegKarte />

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
