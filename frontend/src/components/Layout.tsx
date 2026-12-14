/**
 * Rahmen für alle Seiten nach der Anmeldung: Kopfzeile mit Abmelden, Inhalt und
 * Reiterleiste mit den fünf Bereichen (Start, Lernen, Lernpfad, Projekt, Auswertung).
 */
import { Link, Navigate, NavLink, Outlet } from 'react-router'

import { useAuth } from '../auth/kontext'

/** Die fünf Reiter in fester Reihenfolge. */
const REITER = [
  { pfad: '/', name: 'Start', ende: true },
  { pfad: '/lernen', name: 'Lernen', ende: false },
  { pfad: '/lernpfad', name: 'Lernpfad', ende: false },
  { pfad: '/projekt', name: 'Projekt', ende: false },
  { pfad: '/auswertung', name: 'Auswertung', ende: false },
] as const

/**
 * Geschützter Bereich: ohne Anmeldung Weiterleitung zum Login, sonst Kopfzeile, Seite und Reiter.
 *
 * @returns Das Layout mit der aktuellen Unterseite oder eine Weiterleitung.
 */
export function GeschuetzterBereich() {
  const { angemeldet, abmelden } = useAuth()
  if (!angemeldet) {
    return <Navigate to="/login" replace />
  }
  return (
    <div className="min-h-dvh pb-24">
      <header className="border-b print:hidden border-border bg-surface/80">
        <div className="mx-auto flex max-w-3xl items-center justify-between px-4 py-2">
          <Link
            to="/"
            className="inline-flex min-h-12 items-center bg-linear-to-r from-accent-cyan to-accent-violet bg-clip-text font-display text-xl font-extrabold text-transparent"
          >
            Lerntool
          </Link>
          <button
            type="button"
            onClick={() => void abmelden()}
            className="min-h-12 rounded-lg px-4 text-text-muted hover:bg-surface-raised hover:text-text"
          >
            Abmelden
          </button>
        </div>
      </header>
      <main className="mx-auto max-w-3xl px-4 py-6">
        <Outlet />
      </main>
      <nav
        aria-label="Hauptnavigation"
        className="print:hidden fixed inset-x-0 bottom-0 border-t border-border bg-surface/95 backdrop-blur"
      >
        <ul className="mx-auto grid max-w-3xl grid-cols-5">
          {REITER.map((reiter) => (
            <li key={reiter.pfad}>
              <NavLink
                to={reiter.pfad}
                end={reiter.ende}
                className={({ isActive }) =>
                  `flex min-h-14 items-center justify-center px-1 text-xs font-semibold sm:text-sm ${
                    isActive
                      ? 'border-t-2 border-accent-cyan text-accent-cyan'
                      : 'border-t-2 border-transparent text-text-muted hover:text-text'
                  }`
                }
              >
                {reiter.name}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
    </div>
  )
}
