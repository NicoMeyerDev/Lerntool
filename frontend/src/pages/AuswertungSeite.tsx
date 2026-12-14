/**
 * Auswertung: Wochenzusammenfassung, Statistiken, Trefferquote, Abzeichen und Lernprotokoll.
 */
import { Link } from 'react-router'

import { DashboardUebersicht } from '../components/DashboardUebersicht'
import { WochenZusammenfassung } from '../components/WochenZusammenfassung'

/**
 * Zeigt die Wochenzusammenfassung, den Link zum Lernprotokoll und das Dashboard.
 *
 * @returns Die Seite „Auswertung“.
 */
export function AuswertungSeite() {
  return (
    <div className="space-y-8">
      <h1 className="font-display text-3xl font-extrabold">Auswertung</h1>
      <WochenZusammenfassung />
      <Link
        to="/auswertung/protokoll"
        className="flex min-h-14 items-center justify-between rounded-card border border-accent-violet/50 bg-accent-violet/10 px-5 font-semibold hover:border-accent-violet"
      >
        <span>Monatliches Lernprotokoll (PDF)</span>
        <span aria-hidden="true">→</span>
      </Link>
      <DashboardUebersicht />
    </div>
  )
}
