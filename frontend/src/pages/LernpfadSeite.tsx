/**
 * Lernpfad: der Weg durch alle Stufen, Wochen als Stationen.
 */
import { Link } from 'react-router'

import { useStart, useThema, useThemen } from '../api/lernen'
import type { ThemaDetail } from '../api/schemas'
import { Fortschrittsbalken } from '../components/Fortschrittsbalken'
import { Fehler, Laden } from '../components/Zustand'

/** Eine Woche der Gliederung, wie sie die API liefert. */
type Woche = ThemaDetail['phasen'][number]['lektionen'][number]

/**
 * Eine Wochen-Karte mit Status (erledigt, als Nächstes, offen) und Fortschrittsbalken.
 * Der ganze Kasten ist klickbar; der Link trägt nur den Wochentitel als Namen.
 *
 * @param props.woche - Die Woche mit Kapitelzahlen.
 * @param props.naechste - Ob dies die Woche ist, in der es als Nächstes weitergeht.
 * @returns Die Karte als Listeneintrag.
 */
function WochenKarte({ woche, naechste }: { woche: Woche; naechste: boolean }) {
  const fertig = woche.kapitel_gesamt > 0 && woche.kapitel_erledigt >= woche.kapitel_gesamt
  const rahmen = fertig
    ? 'border-success/60'
    : naechste
      ? 'border-accent-cyan'
      : 'border-border hover:border-accent-cyan'
  return (
    <li
      className={`relative space-y-2 rounded-lg border bg-surface px-4 py-3 ${rahmen}`}
      aria-current={naechste ? 'step' : undefined}
    >
      <div className="flex min-h-12 flex-wrap items-center justify-between gap-2">
        <Link
          to={`/lektionen/${String(woche.id)}`}
          className="font-semibold after:absolute after:inset-0 after:content-['']"
        >
          {woche.titel}
        </Link>
        <span className={fertig ? 'text-sm text-success' : 'text-sm text-text-muted'}>
          {fertig ? (
            <>
              <span aria-hidden="true">✓ </span>Erledigt
            </>
          ) : naechste ? (
            <span className="font-semibold text-accent-cyan">Als Nächstes</span>
          ) : null}
        </span>
      </div>
      {woche.kapitel_gesamt > 0 && (
        <Fortschrittsbalken
          aktuell={woche.kapitel_erledigt}
          gesamt={woche.kapitel_gesamt}
          beschriftung={`${String(woche.kapitel_erledigt)} von ${String(woche.kapitel_gesamt)} Kapiteln`}
        />
      )}
    </li>
  )
}

/**
 * Zeigt die Stufen und Wochen eines Themas als Weg.
 *
 * @param props.slug - Kurzname des Themas.
 * @param props.naechsteWoche - ID der Woche, in der es weitergeht, oder null.
 * @returns Die Stationen des Themas.
 */
function Weg({ slug, naechsteWoche }: { slug: string; naechsteWoche: number | null }) {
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
              <WochenKarte key={woche.id} woche={woche} naechste={woche.id === naechsteWoche} />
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
  // Die Woche, in der es weitergeht, bestimmt das Backend (wie auf der Startseite).
  const start = useStart()
  const naechsteWoche = start.data?.woche?.lektion_id ?? null
  return (
    <div className="space-y-8">
      <h1 className="font-display text-3xl font-extrabold">Lernpfad</h1>
      {themen.isPending && <Laden />}
      {themen.isError && <Fehler text="Die Themen konnten nicht geladen werden." />}
      {themen.isSuccess && themen.data.length === 0 && (
        <p className="text-text-muted">Noch keine Lerninhalte vorhanden.</p>
      )}
      {themen.isSuccess &&
        themen.data.map((thema) => (
          <Weg key={thema.id} slug={thema.slug} naechsteWoche={naechsteWoche} />
        ))}
    </div>
  )
}
