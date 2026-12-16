/**
 * Übungsaufgaben eines Kapitels: Ausgabe vorhersagen, Codezeilen ordnen, Fehler finden,
 * Begriff finden. Die Prüfung macht das Backend; es wird nichts gespeichert.
 */
import { useState, type SyntheticEvent } from 'react'
import { z } from 'zod'

import { useAufgabePruefen, useAufgaben } from '../api/lernen'
import type { Aufgabe } from '../api/schemas'
import { InlineText } from './InlineText'
import { Fehler } from './Zustand'

const codeSchema = z.union([z.string(), z.array(z.string())])
const ausgabeSchema = z.object({ code: codeSchema, optionen: z.array(z.string()) })
const puzzleSchema = z.object({ teile: z.array(z.string()) })
const fehlerSchema = z.object({ code: z.array(z.string()) })
const begriffSchema = z.object({
  modus: z.string(),
  beschreibung: z.string(),
  optionen: z.array(z.string()).optional(),
})

const TYP_NAME: Record<string, string> = {
  ausgabe_vorhersagen: 'Ausgabe vorhersagen',
  code_puzzle: 'Codezeilen ordnen',
  fehler_finden: 'Fehler finden',
  begriff_finden: 'Begriff finden',
}

const knopf = 'min-h-12 rounded-lg px-5 font-bold disabled:cursor-not-allowed disabled:opacity-40'
const optionKlasse =
  'flex min-h-12 w-full items-center rounded-lg border border-border bg-bg px-4 py-2 text-left font-mono text-sm'

/**
 * Code als Block.
 *
 * @param props.code - Text oder Zeilen.
 * @returns Vorformatierter Code.
 */
function Code({ code }: { code: string | string[] }) {
  return (
    <pre className="overflow-x-auto rounded-lg bg-bg p-3 font-mono text-sm">
      {Array.isArray(code) ? code.join('\n') : code}
    </pre>
  )
}

/**
 * Macht aus der Lösung des Backends einen lesbaren Text. Das Backend liefert bei „Ausgabe
 * vorhersagen“ den Index der Option und bei „Fehler finden“ die Zeilennummer ab 1.
 *
 * @param loesung - Die Lösung aus der Antwort des Backends.
 * @param optionen - Die Optionen bei „Ausgabe vorhersagen“, sonst nichts.
 * @param zeilen - Die Codezeilen bei „Fehler finden“, sonst nichts.
 * @returns Der Text, der angezeigt wird.
 */
function loesungText(
  loesung: unknown,
  optionen: string[] | undefined,
  zeilen: string[] | undefined,
): string {
  if (typeof loesung === 'number' && optionen !== undefined) {
    const option = loesung >= 0 ? optionen.at(loesung) : undefined
    return option ?? String(loesung)
  }
  if (typeof loesung === 'number' && zeilen !== undefined) {
    const zeile = loesung >= 1 ? zeilen.at(loesung - 1) : undefined
    return zeile === undefined ? `Zeile ${String(loesung)}` : `Zeile ${String(loesung)}: ${zeile}`
  }
  if (typeof loesung === 'string') {
    return loesung
  }
  if (Array.isArray(loesung)) {
    return loesung.map(String).join('\n')
  }
  return JSON.stringify(loesung)
}

/**
 * Eine Aufgabe mit Eingabe, Prüfen-Knopf und Rückmeldung.
 *
 * @param props.aufgabe - Die Aufgabe ohne Lösung.
 * @returns Die Aufgabe.
 */
function AufgabeKarte({ aufgabe }: { aufgabe: Aufgabe }) {
  const pruefen = useAufgabePruefen(aufgabe.id)
  const [gewaehlt, setGewaehlt] = useState<number | null>(null)
  const [reihenfolge, setReihenfolge] = useState<string[]>([])
  const [text, setText] = useState('')
  const ergebnis = pruefen.data

  const ausgabe =
    aufgabe.typ === 'ausgabe_vorhersagen' ? ausgabeSchema.safeParse(aufgabe.daten) : null
  const puzzle = aufgabe.typ === 'code_puzzle' ? puzzleSchema.safeParse(aufgabe.daten) : null
  const fehler = aufgabe.typ === 'fehler_finden' ? fehlerSchema.safeParse(aufgabe.daten) : null
  const begriff = aufgabe.typ === 'begriff_finden' ? begriffSchema.safeParse(aufgabe.daten) : null
  const hatAuswahl = begriff?.success === true && begriff.data.modus === 'auswahl'

  let antwort: unknown = null
  if (ausgabe?.success === true || fehler?.success === true) {
    antwort = gewaehlt
  } else if (puzzle?.success === true) {
    antwort = reihenfolge.length > 0 ? reihenfolge : null
  } else if (begriff?.success === true) {
    antwort = text.trim() === '' ? null : text
  }

  const pruefe = (event: SyntheticEvent) => {
    event.preventDefault()
    pruefen.mutate(antwort)
  }
  const bereit =
    ausgabe?.success === true ||
    puzzle?.success === true ||
    fehler?.success === true ||
    begriff?.success === true

  return (
    <form onSubmit={pruefe} className="space-y-3 rounded-lg border border-border p-4">
      <h4 className="text-sm font-semibold text-accent-cyan">
        {TYP_NAME[aufgabe.typ] ?? 'Aufgabe'}
      </h4>
      <p>
        <InlineText text={aufgabe.anweisung} />
      </p>
      {!bereit && <Fehler text="Diese Aufgabe kann nicht angezeigt werden." />}

      {ausgabe?.success === true && (
        <>
          <Code code={ausgabe.data.code} />
          <div role="radiogroup" aria-label="Optionen" className="space-y-2">
            {ausgabe.data.optionen.map((option, index) => (
              <button
                key={option}
                type="button"
                role="radio"
                aria-checked={gewaehlt === index}
                onClick={() => {
                  setGewaehlt(index)
                }}
                className={`${optionKlasse} ${gewaehlt === index ? 'border-accent-cyan' : ''}`}
              >
                {option}
              </button>
            ))}
          </div>
        </>
      )}

      {puzzle?.success === true && (
        <div className="space-y-2">
          <p className="text-sm text-text-muted">
            Tippe die Zeilen in der richtigen Reihenfolge an.
          </p>
          <ul className="space-y-2">
            {puzzle.data.teile.map((teil) => (
              <li key={teil}>
                <button
                  type="button"
                  disabled={reihenfolge.includes(teil)}
                  onClick={() => {
                    setReihenfolge((alt) => [...alt, teil])
                  }}
                  className={`${optionKlasse} disabled:opacity-40`}
                >
                  {teil}
                </button>
              </li>
            ))}
          </ul>
          <p className="text-sm font-semibold">Deine Reihenfolge:</p>
          <ol
            aria-label="Deine Reihenfolge"
            className="list-decimal space-y-1 pl-6 font-mono text-sm"
          >
            {reihenfolge.map((zeile) => (
              <li key={zeile}>{zeile}</li>
            ))}
          </ol>
          <button
            type="button"
            onClick={() => {
              setReihenfolge([])
            }}
            className={`${knopf} border border-border`}
          >
            Zurücksetzen
          </button>
        </div>
      )}

      {fehler?.success === true && (
        <div role="radiogroup" aria-label="Zeilen" className="space-y-2">
          {fehler.data.code.map((zeile, index) => (
            <button
              key={`${String(index)}-${zeile}`}
              type="button"
              role="radio"
              aria-checked={gewaehlt === index + 1}
              onClick={() => {
                setGewaehlt(index + 1)
              }}
              className={`${optionKlasse} ${gewaehlt === index + 1 ? 'border-accent-cyan' : ''}`}
            >
              <span className="mr-3 text-text-muted">{index + 1}</span>
              {zeile}
            </button>
          ))}
        </div>
      )}

      {begriff?.success === true && (
        <>
          <p>
            <InlineText text={begriff.data.beschreibung} />
          </p>
          {hatAuswahl ? (
            <div role="radiogroup" aria-label="Begriffe" className="space-y-2">
              {(begriff.data.optionen ?? []).map((option) => (
                <button
                  key={option}
                  type="button"
                  role="radio"
                  aria-checked={text === option}
                  onClick={() => {
                    setText(option)
                  }}
                  className={`${optionKlasse} ${text === option ? 'border-accent-cyan' : ''}`}
                >
                  {option}
                </button>
              ))}
            </div>
          ) : (
            <label className="block">
              <span className="text-sm text-text-muted">Dein Begriff</span>
              <input
                value={text}
                onChange={(event) => {
                  setText(event.target.value)
                }}
                className="mt-1 min-h-12 w-full rounded-lg border border-border bg-bg px-3"
              />
            </label>
          )}
        </>
      )}

      {pruefen.isError && <Fehler text={`Prüfung fehlgeschlagen: ${pruefen.error.message}`} />}
      {ergebnis !== undefined && (
        <div
          role="status"
          className={`rounded-lg border p-3 ${ergebnis.ist_richtig ? 'border-success bg-success/10' : 'border-danger bg-danger/10'}`}
        >
          <p className="font-bold">{ergebnis.ist_richtig ? 'Richtig!' : 'Nicht ganz.'}</p>
          {!ergebnis.ist_richtig && (
            <p className="mt-1 font-mono text-sm whitespace-pre-wrap">
              Lösung:{' '}
              {loesungText(
                ergebnis.loesung,
                ausgabe?.success === true ? ausgabe.data.optionen : undefined,
                fehler?.success === true ? fehler.data.code : undefined,
              )}
            </p>
          )}
          {ergebnis.erklaerung !== '' && (
            <p className="mt-1">
              <InlineText text={ergebnis.erklaerung} />
            </p>
          )}
        </div>
      )}
      <div className="flex gap-3">
        <button
          type="submit"
          disabled={!bereit || antwort === null || pruefen.isPending}
          className={`${knopf} bg-accent-cyan text-bg`}
        >
          Prüfen
        </button>
        {ergebnis !== undefined && (
          <button
            type="button"
            onClick={() => {
              pruefen.reset()
              setGewaehlt(null)
              setReihenfolge([])
              setText('')
            }}
            className={`${knopf} border border-accent-cyan text-accent-cyan`}
          >
            Nochmal
          </button>
        )}
      </div>
    </form>
  )
}

/**
 * Zeigt die Übungsaufgaben eines Kapitels. Ohne Aufgaben oder bei Fehlern bleibt der Bereich weg.
 *
 * @param props.abschnittId - ID des Kapitels.
 * @returns Der Aufgabenbereich oder nichts.
 */
export function AufgabenAnsicht({ abschnittId }: { abschnittId: number }) {
  const aufgaben = useAufgaben(abschnittId)
  if (!aufgaben.isSuccess || aufgaben.data.length === 0) {
    return null
  }
  return (
    <section
      aria-label="Übungsaufgaben"
      className="space-y-4 rounded-card border border-border bg-surface p-5"
    >
      <h3 className="text-sm font-semibold tracking-wide text-accent-cyan uppercase">Anwenden</h3>
      {aufgaben.data.map((aufgabe) => (
        <AufgabeKarte key={aufgabe.id} aufgabe={aufgabe} />
      ))}
    </section>
  )
}
