/**
 * Projekt: Gesamtsteckbrief des Jahresprojekts und eine Karte pro Bauteil.
 */
import { useBauteilAbschluss, useJahresprojekt } from '../api/lernen'
import type { Bauteil } from '../api/schemas'
import { ApiError } from '../api/client'
import { FortschrittsRing } from '../components/FortschrittsRing'
import { Fehler, Laden } from '../components/Zustand'

/** Beschriftung je Status. */
const STATUS_TEXT: Record<Bauteil['status'], string> = {
  abgeschlossen: 'Abgeschlossen',
  offen: 'Bearbeitbar',
  gesperrt: 'Gesperrt bis das vorherige Bauteil fertig ist',
}

/** Kurzbeschriftung je Status für die Kacheln. */
const STATUS_KURZ: Record<Bauteil['status'], string> = {
  abgeschlossen: 'Fertig',
  offen: 'Bearbeitbar',
  gesperrt: 'Gesperrt',
}

/** Rahmen- und Textfarbe der Kachel je Status. */
const KACHEL_STIL: Record<Bauteil['status'], string> = {
  abgeschlossen: 'border-success/60 text-success',
  offen: 'border-accent-cyan/60 text-accent-cyan',
  gesperrt: 'border-border text-text-muted',
}

/** Kurzes Zeichen je Status (zusätzlich zur Farbe, damit Farbe nicht allein trägt). */
const KACHEL_ZEICHEN: Record<Bauteil['status'], string> = {
  abgeschlossen: '✓',
  offen: '→',
  gesperrt: '🔒',
}

/**
 * Kachel-Übersicht: ein Feld je Bauteil, springt zur zugehörigen Karte.
 *
 * @param props.bauteile - Alle Bauteile des Jahresprojekts.
 * @returns Die Kachelliste.
 */
function Kacheln({ bauteile }: { bauteile: Bauteil[] }) {
  return (
    <ul aria-label="Übersicht der Bauteile" className="grid grid-cols-2 gap-3 sm:grid-cols-4">
      {bauteile.map((bauteil) => (
        <li key={bauteil.id}>
          <a
            href={`#bauteil-${String(bauteil.nummer)}`}
            className={`flex min-h-20 flex-col justify-between rounded-card border bg-surface p-3 hover:bg-surface-raised ${KACHEL_STIL[bauteil.status]}`}
          >
            <span className="text-sm font-semibold text-text">
              {bauteil.nummer}. {bauteil.titel}
            </span>
            <span className="text-sm">
              <span aria-hidden="true">{KACHEL_ZEICHEN[bauteil.status]} </span>
              {STATUS_KURZ[bauteil.status]}
            </span>
          </a>
        </li>
      ))}
    </ul>
  )
}

/**
 * Eine Bauteil-Karte mit Steckbrief. Gesperrte Karten bleiben lesbar.
 *
 * @param props.bauteil - Das Bauteil.
 * @returns Die Karte.
 */
function BauteilKarte({ bauteil }: { bauteil: Bauteil }) {
  const abschluss = useBauteilAbschluss()
  return (
    <li
      id={`bauteil-${String(bauteil.nummer)}`}
      className="scroll-mt-4 rounded-card border border-border bg-surface p-5"
    >
      <details>
        <summary className="flex min-h-12 cursor-pointer flex-wrap items-center justify-between gap-2">
          <span className="font-bold">
            {bauteil.nummer}. {bauteil.titel}
          </span>
          <span
            className={
              bauteil.status === 'abgeschlossen'
                ? 'text-sm text-success'
                : bauteil.status === 'offen'
                  ? 'text-sm text-accent-cyan'
                  : 'text-sm text-text-muted'
            }
          >
            {STATUS_TEXT[bauteil.status]}
          </span>
        </summary>
        <dl className="mt-3 space-y-3">
          <div>
            <dt className="text-sm font-semibold text-accent-violet">Ziel</dt>
            <dd>{bauteil.ziel}</dd>
          </div>
          <div>
            <dt className="text-sm font-semibold text-accent-violet">Sinn und Zweck</dt>
            <dd>{bauteil.sinn}</dd>
          </div>
          <div>
            <dt className="text-sm font-semibold text-accent-violet">Teil des Gesamtprojekts</dt>
            <dd>{bauteil.abdeckung}</dd>
          </div>
          <div>
            <dt className="text-sm font-semibold text-accent-violet">Zeit (Schätzung)</dt>
            <dd>{bauteil.zeit}</dd>
          </div>
          <div>
            <dt className="text-sm font-semibold text-accent-violet">Projekttage</dt>
            <dd>
              {bauteil.projekttage_erledigt} von {bauteil.projekttage_gesamt} erledigt
            </dd>
          </div>
        </dl>
        {bauteil.bearbeitbar && (
          <button
            type="button"
            disabled={abschluss.isPending}
            onClick={() => {
              abschluss.mutate({
                id: bauteil.id,
                abgeschlossen: bauteil.status !== 'abgeschlossen',
              })
            }}
            className="mt-4 min-h-12 rounded-lg border border-accent-cyan px-4 font-semibold text-accent-cyan hover:bg-surface-raised disabled:opacity-50"
          >
            {bauteil.status === 'abgeschlossen' ? 'Wieder öffnen' : 'Als abgeschlossen markieren'}
          </button>
        )}
        {abschluss.isError && (
          <div className="mt-3">
            <Fehler text={abschluss.error.message} />
          </div>
        )}
      </details>
    </li>
  )
}

/**
 * Zeigt das Jahresprojekt.
 *
 * @returns Die Seite „Projekt“.
 */
export function JahresprojektSeite() {
  const projekt = useJahresprojekt()
  if (projekt.isPending) {
    return <Laden />
  }
  if (projekt.isError) {
    const keins = projekt.error instanceof ApiError && projekt.error.status === 404
    return (
      <Fehler
        text={
          keins
            ? 'Es ist noch kein Jahresprojekt vorhanden.'
            : 'Das Jahresprojekt konnte nicht geladen werden.'
        }
      />
    )
  }
  const daten = projekt.data
  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-3xl font-extrabold">{daten.titel}</h1>
        <p className="mt-1 text-text-muted">
          {daten.abgeschlossen} von {daten.gesamt} Bauteilen abgeschlossen
        </p>
      </div>
      <section
        aria-label="Fortschritt"
        className="flex flex-wrap items-center gap-6 rounded-card border border-border bg-surface p-5"
      >
        <FortschrittsRing
          aktuell={daten.abgeschlossen}
          gesamt={daten.gesamt}
          beschriftung={`${String(daten.abgeschlossen)} von ${String(daten.gesamt)} Bauteilen`}
        />
        <div className="min-w-0 flex-1">
          <p className="font-display text-2xl font-bold">
            {daten.abgeschlossen} von {daten.gesamt}
          </p>
          <p className="text-text-muted">Bauteile abgeschlossen</p>
        </div>
      </section>
      <Kacheln bauteile={daten.bauteile} />
      <section className="space-y-3 rounded-card border border-border bg-surface p-5">
        <h2 className="text-lg font-bold">Gesamtsteckbrief</h2>
        <p>
          <strong>Ziel:</strong> {daten.ziel}
        </p>
        <p>
          <strong>Sinn:</strong> {daten.sinn}
        </p>
        <p>
          <strong>Umfang:</strong> {daten.umfang}
        </p>
      </section>
      <ul aria-label="Bauteile" className="space-y-3">
        {daten.bauteile.map((bauteil) => (
          <BauteilKarte key={bauteil.id} bauteil={bauteil} />
        ))}
      </ul>
    </div>
  )
}
