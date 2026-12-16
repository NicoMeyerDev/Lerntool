/**
 * Heimweg-Quiz: kurze Runde mit fälligen und neuen Fragen (Leitner-Prinzip), Statistik je Thema.
 */
import { useState } from 'react'

import { useHeimwegAntwort, useHeimwegStart, useHeimwegStatistik } from '../api/lernen'
import { ApiError } from '../api/client'
import type { HeimwegRunde } from '../api/schemas'
import { InlineText } from '../components/InlineText'
import { Fehler, Laden } from '../components/Zustand'

/**
 * Eine laufende Runde: Frage für Frage beantworten.
 *
 * @param props.runde - Die gestartete Runde.
 * @returns Die Frage mit Rückmeldung oder die Zusammenfassung.
 */
function Runde({ runde }: { runde: HeimwegRunde }) {
  const antworten = useHeimwegAntwort(runde.id)
  const [index, setIndex] = useState(0)
  const [richtige, setRichtige] = useState(0)
  const frage = runde.fragen.at(index)
  const ergebnis = antworten.data

  if (frage === undefined) {
    return (
      <section role="status" className="rounded-card border border-success/50 bg-success/10 p-5">
        <h2 className="text-xl font-bold">Runde beendet</h2>
        <p className="mt-1">
          {richtige} von {runde.fragen.length} richtig.
        </p>
      </section>
    )
  }
  return (
    <section className="space-y-4 rounded-card border border-border bg-surface p-5">
      <p className="text-sm text-text-muted">
        Frage {index + 1} von {runde.fragen.length}
        {ergebnis !== undefined && ` · Serie ${String(ergebnis.serie)}`}
      </p>
      <h2 className="text-xl font-bold">
        <InlineText text={frage.text} />
      </h2>
      <ul className="space-y-2">
        {frage.antworten.map((antwort) => {
          const richtig = ergebnis?.richtige_antwort_id === antwort.id
          return (
            <li key={antwort.id}>
              <button
                type="button"
                disabled={ergebnis !== undefined || antworten.isPending}
                onClick={() => {
                  antworten.mutate(
                    { frage: frage.id, antwort: antwort.id },
                    {
                      onSuccess: (neu) => {
                        if (neu.ist_richtig) {
                          setRichtige((alt) => alt + 1)
                        }
                      },
                    },
                  )
                }}
                className={`min-h-12 w-full rounded-lg border px-4 py-2 text-left ${richtig ? 'border-success bg-success/10' : 'border-border bg-bg'}`}
              >
                <InlineText text={antwort.text} />
              </button>
            </li>
          )
        })}
      </ul>
      {antworten.isError && <Fehler text={`Antwort fehlgeschlagen: ${antworten.error.message}`} />}
      {ergebnis !== undefined && (
        <div role="status" className="space-y-2">
          <p className="font-bold">{ergebnis.ist_richtig ? 'Richtig!' : 'Nicht ganz.'}</p>
          {ergebnis.erklaerung !== '' && (
            <p>
              <InlineText text={ergebnis.erklaerung} />
            </p>
          )}
          <button
            type="button"
            onClick={() => {
              antworten.reset()
              setIndex((alt) => alt + 1)
            }}
            className="min-h-12 rounded-lg bg-accent-cyan px-5 font-bold text-bg"
          >
            Weiter
          </button>
        </div>
      )}
    </section>
  )
}

/**
 * Seite des Heimweg-Quiz mit Start-Knopf und Statistik.
 *
 * @returns Die Heimweg-Seite.
 */
export function HeimwegSeite() {
  const start = useHeimwegStart()
  const statistik = useHeimwegStatistik()
  const nichtsZuTun = start.error instanceof ApiError && start.error.status === 409
  return (
    <div className="space-y-6">
      <h1 className="font-display text-3xl font-extrabold">Heimweg-Quiz</h1>
      {start.data === undefined && (
        <>
          <p className="text-text-muted">Eine kurze Runde, zum Beispiel auf dem Heimweg.</p>
          <button
            type="button"
            disabled={start.isPending}
            onClick={() => {
              start.mutate()
            }}
            className="min-h-14 w-full rounded-card bg-linear-to-r from-accent-cyan to-accent-violet px-6 text-lg font-extrabold text-bg disabled:opacity-50"
          >
            Runde starten
          </button>
          {nichtsZuTun && (
            <p role="status" className="text-text-muted">
              Gerade ist nichts fällig und nichts Neues freigeschaltet. Lies zuerst ein Kapitel.
            </p>
          )}
          {start.isError && !nichtsZuTun && (
            <Fehler text="Die Runde konnte nicht gestartet werden." />
          )}
        </>
      )}
      {start.data !== undefined && <Runde runde={start.data} />}

      <section aria-labelledby="statistik">
        <h2 id="statistik" className="text-xl font-bold text-accent-violet">
          Statistik
        </h2>
        {statistik.isPending && <Laden />}
        {statistik.isError && <Fehler text="Die Statistik konnte nicht geladen werden." />}
        {statistik.isSuccess && (
          <>
            <p className="mt-2 text-text-muted">
              {statistik.data.faellig} Karten fällig · {statistik.data.runden_beendet} Runden
              beendet
            </p>
            <ul className="mt-3 space-y-2">
              {statistik.data.themen.map((thema) => (
                <li key={thema.slug} className="rounded-lg border border-border bg-surface p-4">
                  <p className="font-semibold">{thema.titel}</p>
                  <p className="text-sm text-text-muted">
                    Trefferquote:{' '}
                    {thema.trefferquote_prozent === null
                      ? 'noch kein Ergebnis'
                      : `${String(thema.trefferquote_prozent)} %`}
                    {' · '}Fächer: {thema.karten_je_fach.join(' / ')}
                  </p>
                </li>
              ))}
            </ul>
          </>
        )}
      </section>
    </div>
  )
}
