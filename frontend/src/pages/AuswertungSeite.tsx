/**
 * Auswertung: Statistiken, Trefferquote, Fortschritt, Abzeichen und Meilensteine.
 */
import { DashboardUebersicht } from '../components/DashboardUebersicht'

/**
 * Zeigt das Dashboard als eigenen Bereich.
 *
 * @returns Die Seite „Auswertung“.
 */
export function AuswertungSeite() {
  return (
    <div className="space-y-6">
      <h1 className="font-display text-3xl font-extrabold">Auswertung</h1>
      <DashboardUebersicht />
    </div>
  )
}
