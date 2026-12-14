/**
 * Wochenzusammenfassung: Zahlen der Woche und drei eigene Texte (lief gut, lief schlecht, ein Satz).
 */
import { useState, type SyntheticEvent } from 'react'

import { useWochentexteSpeichern, useWochenzusammenfassung } from '../api/lernen'
import type { Wochenzusammenfassung } from '../api/schemas'
import { Fehler, Laden } from './Zustand'

/**
 * Formatiert ein ISO-Datum als TT.MM.JJJJ.
 *
 * @param iso - Datum als JJJJ-MM-TT.
 * @returns Das Datum in deutscher Schreibweise.
 */
function deutsch(iso: string): string {
  const [jahr = '', monat = '', tag = ''] = iso.split('-')
  return `${tag}.${monat}.${jahr}`
}

/**
 * Verschiebt ein ISO-Datum um Tage (in UTC, ohne Zeitzonenfehler).
 *
 * @param iso - Ausgangsdatum.
 * @param tage - Anzahl Tage (auch negativ).
 * @returns Das neue Datum als JJJJ-MM-TT.
 */
function verschiebe(iso: string, tage: number): string {
  const datum = new Date(`${iso}T00:00:00Z`)
  datum.setUTCDate(datum.getUTCDate() + tage)
  return datum.toISOString().slice(0, 10)
}

/**
 * Anzeige und Formular einer geladenen Woche.
 *
 * @param props.daten - Zahlen und Texte.
 * @param props.datum - Das angefragte Datum oder `null`.
 * @returns Die Zusammenfassung mit Textfeldern.
 */
function Inhalt({ daten, datum }: { daten: Wochenzusammenfassung; datum: string | null }) {
  const speichern = useWochentexteSpeichern(datum)
  const [gut, setGut] = useState(daten.lief_gut)
  const [schlecht, setSchlecht] = useState(daten.lief_schlecht)
  const [satz, setSatz] = useState(daten.eigener_satz)
  const senden = (event: SyntheticEvent) => {
    event.preventDefault()
    speichern.mutate({ lief_gut: gut, lief_schlecht: schlecht, eigener_satz: satz })
  }
  const feld = 'mt-1 min-h-24 w-full rounded-lg border border-border bg-bg p-3'
  return (
    <form onSubmit={senden} className="space-y-4">
      <dl className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {[
          ['Kapitel gelesen', String(daten.abschnitte_gelesen)],
          ['Quizze', String(daten.quizze_bearbeitet)],
          ['Tests', String(daten.tests_bearbeitet)],
          ['Projekttage', String(daten.projekttage_erledigt)],
        ].map(([name, wert]) => (
          <div key={name} className="rounded-card border border-border bg-surface p-3">
            <dd className="text-2xl font-extrabold text-accent-cyan">{wert}</dd>
            <dt className="text-sm text-text-muted">{name}</dt>
          </div>
        ))}
      </dl>
      <p className="text-text-muted">
        Trefferquote:{' '}
        {daten.trefferquote_prozent === null
          ? 'noch kein Ergebnis'
          : `${String(daten.trefferquote_prozent)} %`}
        {daten.liegen_geblieben !== null &&
          ` · Liegen geblieben: ${String(daten.liegen_geblieben)}`}
      </p>
      <label className="block">
        <span className="font-semibold">Das lief gut</span>
        <textarea
          value={gut}
          onChange={(e) => {
            setGut(e.target.value)
          }}
          maxLength={2000}
          className={feld}
        />
      </label>
      <label className="block">
        <span className="font-semibold">Das lief schlecht</span>
        <textarea
          value={schlecht}
          onChange={(e) => {
            setSchlecht(e.target.value)
          }}
          maxLength={2000}
          className={feld}
        />
      </label>
      <label className="block">
        <span className="font-semibold">Mein Satz zur Woche</span>
        <textarea
          value={satz}
          onChange={(e) => {
            setSatz(e.target.value)
          }}
          maxLength={2000}
          className={feld}
        />
      </label>
      {speichern.isError && (
        <Fehler text={`Speichern fehlgeschlagen: ${speichern.error.message}`} />
      )}
      {speichern.isSuccess && <p role="status">Gespeichert.</p>}
      <button
        type="submit"
        disabled={speichern.isPending}
        className="min-h-12 rounded-lg bg-accent-cyan px-6 font-bold text-bg disabled:opacity-50"
      >
        Speichern
      </button>
    </form>
  )
}

/**
 * Wochenzusammenfassung mit Blättern zwischen den Wochen.
 *
 * @returns Der Bereich „Diese Woche“.
 */
export function WochenZusammenfassung() {
  const [datum, setDatum] = useState<string | null>(null)
  const woche = useWochenzusammenfassung(datum)
  return (
    <section aria-labelledby="woche" className="space-y-4">
      <h2 id="woche" className="text-xl font-bold text-accent-violet">
        Wochenzusammenfassung
      </h2>
      {woche.isPending && <Laden />}
      {woche.isError && <Fehler text="Die Wochenzusammenfassung konnte nicht geladen werden." />}
      {woche.isSuccess && (
        <>
          <div className="flex items-center justify-between gap-2">
            <button
              type="button"
              onClick={() => {
                setDatum(verschiebe(woche.data.woche_start, -7))
              }}
              className="min-h-12 rounded-lg border border-border px-4"
            >
              ← Vorwoche
            </button>
            <p className="font-semibold">
              {deutsch(woche.data.woche_start)} – {deutsch(woche.data.woche_ende)}
            </p>
            <button
              type="button"
              onClick={() => {
                setDatum(verschiebe(woche.data.woche_start, 7))
              }}
              className="min-h-12 rounded-lg border border-border px-4"
            >
              Folgewoche →
            </button>
          </div>
          <Inhalt key={woche.data.woche_start} daten={woche.data} datum={datum} />
        </>
      )}
    </section>
  )
}
