/**
 * Kurzer Text mit Inline-Code: Stücke in Backticks (`so`) werden als Code dargestellt, der Rest
 * bleibt Text. Gedacht für Fragen, Antworten und Erklärungen, die in einer Zeile stehen.
 * Längere Lerntexte mit Absätzen und Listen gehören in `Markdown`.
 */
import type { ReactNode } from 'react'

/** Gestaltung wie der Inline-Code in den Lektionstexten (siehe `Markdown`). */
const CODE_KLASSE = 'rounded bg-surface-raised px-1.5 py-0.5 font-mono text-sm text-accent-violet'

/**
 * Zerlegt einen Text an Backticks und stellt die Code-Stücke hervor.
 *
 * @param props.text - Der Text, eventuell mit `Code` in Backticks.
 * @returns Text und Code-Stücke nebeneinander, ohne eigenen Absatz.
 */
export function InlineText({ text }: { text: string }): ReactNode {
  const stuecke = text.split(/(`[^`]+`)/)
  return (
    <>
      {stuecke.map((stueck, index) =>
        stueck.length > 2 && stueck.startsWith('`') && stueck.endsWith('`') ? (
          <code key={`${String(index)}-${stueck}`} className={CODE_KLASSE}>
            {stueck.slice(1, -1)}
          </code>
        ) : (
          stueck
        ),
      )}
    </>
  )
}
