/**
 * Rückblick am Kapitelstart: kurze Fragen zum vorigen Kapitel. Wird nicht gespeichert.
 */
import { useState, type SyntheticEvent } from 'react'

import { useRueckblick, useRueckblickAbgabe } from '../api/lernen'
import type { Rueckblick } from '../api/schemas'
import { ErgebnisKopf, FragenListe } from './FragenListe'
import { Fehler } from './Zustand'

/**
 * Formular mit den Rückblick-Fragen.
 *
 * @param props.abschnittId - Das Kapitel, das begonnen wird.
 * @param props.rueckblick - Kapitel und Fragen.
 * @returns Das Formular samt Auswertung.
 */
function RueckblickFormular({
  abschnittId,
  rueckblick,
}: {
  abschnittId: number
  rueckblick: Rueckblick
}) {
  const [auswahl, setAuswahl] = useState<Record<number, number>>({})
  const abgabe = useRueckblickAbgabe(abschnittId)
  const alle = rueckblick.fragen.every((frage) => frage.id in auswahl)
  const abgeben = (event: SyntheticEvent) => {
    event.preventDefault()
    abgabe.mutate(
      Object.entries(auswahl).map(([frage, antwort]) => ({ frage: Number(frage), antwort })),
    )
  }
  return (
    <form onSubmit={abgeben} className="space-y-4">
      {abgabe.data !== undefined && <ErgebnisKopf ergebnis={abgabe.data} />}
      <FragenListe
        fragen={rueckblick.fragen}
        auswahl={auswahl}
        onWaehle={(frageId, antwortId) => {
          setAuswahl((alt) => ({ ...alt, [frageId]: antwortId }))
        }}
        ergebnis={abgabe.data}
      />
      {abgabe.isError && <Fehler text={`Abgabe fehlgeschlagen: ${abgabe.error.message}`} />}
      {abgabe.data === undefined && (
        <button
          type="submit"
          disabled={!alle || abgabe.isPending}
          className="min-h-12 rounded-lg bg-accent-violet px-6 font-bold text-bg disabled:cursor-not-allowed disabled:opacity-40"
        >
          Rückblick abgeben
        </button>
      )}
    </form>
  )
}

/**
 * Zeigt den Rückblick zum vorigen Kapitel, wenn es einen gibt. Er ist eine Wiederholung ohne
 * Wertung: Fehler oder fehlende Fragen blenden ihn einfach aus.
 *
 * @param props.abschnittId - Das Kapitel, das begonnen wird.
 * @returns Der aufklappbare Rückblick oder nichts.
 */
export function RueckblickAnsicht({ abschnittId }: { abschnittId: number }) {
  const rueckblick = useRueckblick(abschnittId)
  if (!rueckblick.isSuccess || rueckblick.data.fragen.length === 0) {
    return null
  }
  return (
    <details className="rounded-card border border-accent-violet/50 bg-surface p-5">
      <summary className="min-h-12 cursor-pointer font-semibold text-accent-violet">
        Rückblick: {rueckblick.data.vorheriges_kapitel?.titel ?? 'voriges Kapitel'}
      </summary>
      <div className="mt-4">
        <RueckblickFormular abschnittId={abschnittId} rueckblick={rueckblick.data} />
      </div>
    </details>
  )
}
