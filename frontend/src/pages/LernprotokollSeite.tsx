/**
 * Lernprotokoll eines Monats: Entwurf aus den gespeicherten Ergebnissen. Der Lernende prüft und
 * ergänzt ihn und druckt ihn als PDF (Druckdialog des Browsers, „Als PDF speichern“).
 */
import { useState } from 'react'

import { useLernprotokoll } from '../api/lernen'
import type { Lernprotokoll } from '../api/schemas'
import { Fehler, Laden } from '../components/Zustand'

/**
 * Gibt den heutigen Monat als `JJJJ-MM` zurück.
 *
 * @returns Der laufende Monat.
 */
function laufenderMonat(): string {
  const heute = new Date()
  return `${String(heute.getFullYear())}-${String(heute.getMonth() + 1).padStart(2, '0')}`
}

/**
 * Eine Liste mit Beleg oder ein Hinweis, wenn sie leer ist.
 *
 * @param props.eintraege - Einträge mit Titel, Beleg und Datum.
 * @returns Die Liste.
 */
function Liste({ eintraege }: { eintraege: { titel: string; beleg: string; am: string }[] }) {
  if (eintraege.length === 0) {
    return <p className="text-text-muted">Keine Einträge.</p>
  }
  return (
    <ul className="list-disc space-y-1 pl-6">
      {eintraege.map((e) => (
        <li key={`${e.titel}-${e.am}`}>
          {e.titel} – {e.beleg} ({e.am})
        </li>
      ))}
    </ul>
  )
}

/**
 * Das Protokoll mit Ergänzungsfeldern.
 *
 * @param props.protokoll - Die Datenbasis.
 * @returns Der druckbare Entwurf.
 */
function Inhalt({ protokoll }: { protokoll: Lernprotokoll }) {
  const [ergaenzung, setErgaenzung] = useState('')
  return (
    <article className="space-y-6">
      <section>
        <h2 className="text-xl font-bold">Bearbeitete Inhalte</h2>
        {protokoll.bearbeitet.length === 0 ? (
          <p className="text-text-muted">Keine Einträge.</p>
        ) : (
          <ul className="list-disc space-y-1 pl-6">
            {protokoll.bearbeitet.map((k) => (
              <li key={`${k.woche}-${k.kapitel}-${k.am}`}>
                {k.thema}, {k.woche}: {k.kapitel} ({k.am})
              </li>
            ))}
          </ul>
        )}
      </section>
      <section>
        <h2 className="text-xl font-bold">Erreichte Ziele (mit Beleg)</h2>
        <Liste eintraege={protokoll.erreicht} />
      </section>
      <section>
        <h2 className="text-xl font-bold">Verbesserungsbedarf</h2>
        <Liste eintraege={protokoll.verbesserung} />
        {protokoll.liegen_geblieben !== null && protokoll.liegen_geblieben > 0 && (
          <p className="mt-2">Liegen geblieben: {protokoll.liegen_geblieben} Kapitel.</p>
        )}
      </section>
      <section>
        <label>
          <span className="text-xl font-bold">Meine Ergänzungen</span>
          <textarea
            value={ergaenzung}
            onChange={(e) => {
              setErgaenzung(e.target.value)
            }}
            className="mt-2 min-h-32 w-full rounded-lg border border-border bg-bg p-3 print:border-0"
          />
        </label>
      </section>
    </article>
  )
}

/**
 * Seite „Lernprotokoll“ mit Monatsauswahl und Druckknopf.
 *
 * @returns Die Seite.
 */
export function LernprotokollSeite() {
  const [monat, setMonat] = useState(laufenderMonat())
  const protokoll = useLernprotokoll(monat)
  return (
    <div className="space-y-6">
      <h1 className="font-display text-3xl font-extrabold">Lernprotokoll</h1>
      <p className="text-text-muted print:hidden">
        Das ist ein Entwurf aus deinen gespeicherten Ergebnissen. Prüfe ihn, ergänze ihn und
        speichere ihn dann über „Drucken“ als PDF.
      </p>
      <div className="flex flex-wrap items-end gap-3 print:hidden">
        <label className="block">
          <span className="text-sm text-text-muted">Monat</span>
          <input
            type="month"
            value={monat}
            onChange={(e) => {
              if (e.target.value !== '') {
                setMonat(e.target.value)
              }
            }}
            className="mt-1 min-h-12 rounded-lg border border-border bg-bg px-3"
          />
        </label>
        <button
          type="button"
          onClick={() => {
            window.print()
          }}
          className="min-h-12 rounded-lg bg-accent-cyan px-6 font-bold text-bg"
        >
          Drucken / als PDF speichern
        </button>
      </div>
      {protokoll.isPending && <Laden />}
      {protokoll.isError && <Fehler text="Das Lernprotokoll konnte nicht geladen werden." />}
      {protokoll.isSuccess && <Inhalt key={monat} protokoll={protokoll.data} />}
    </div>
  )
}
