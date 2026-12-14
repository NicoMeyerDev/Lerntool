/**
 * Rahmen für alle Seiten nach der Anmeldung: Kopfzeile mit Logo, Navigation mit den fünf
 * Bereichen (Start, Lernen, Lernpfad, Projekt, Auswertung) und Abmelden, darunter der Inhalt.
 */
import { Link, Navigate, NavLink, Outlet } from 'react-router'

import { useAuth } from '../auth/kontext'

/** Die fünf Bereiche in fester Reihenfolge. */
const REITER = [
  { pfad: '/', name: 'Start', ende: true },
  { pfad: '/lernen', name: 'Lernen', ende: false },
  { pfad: '/lernpfad', name: 'Lernpfad', ende: false },
  { pfad: '/projekt', name: 'Projekt', ende: false },
  { pfad: '/auswertung', name: 'Auswertung', ende: false },
] as const

/**
 * Geschützter Bereich: ohne Anmeldung Weiterleitung zum Login, sonst Kopfzeile und Seite.
 *
 * @returns Das Layout mit der aktuellen Unterseite oder eine Weiterleitung.
 */
export function GeschuetzterBereich() {
  const { angemeldet, abmelden } = useAuth()
  if (!angemeldet) {
    return <Navigate to="/login" replace />
  }
  return (
    <div className="min-h-dvh">
      <header className="sticky top-0 z-10 border-b border-border bg-bg/90 backdrop-blur print:hidden">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-x-4 px-4 py-2">
          <Link to="/" className="inline-flex min-h-12 items-center gap-2.5">
            <svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true">
              <rect width="32" height="32" rx="9" fill="#22D3EE" />
              <path
                d="M10 11l-4 5 4 5M22 11l4 5-4 5M18 9l-4 14"
                stroke="#06202A"
                strokeWidth="2.5"
                fill="none"
                strokeLinecap="round"
              />
            </svg>
            <span className="font-display text-xl font-bold">Lerntool</span>
          </Link>
          <nav
            aria-label="Hauptnavigation"
            className="order-last -mx-1 w-full overflow-x-auto sm:order-none sm:mx-0 sm:w-auto"
          >
            <ul className="flex gap-1">
              {REITER.map((reiter) => (
                <li key={reiter.pfad}>
                  <NavLink
                    to={reiter.pfad}
                    end={reiter.ende}
                    className={({ isActive }) =>
                      `inline-flex min-h-11 items-center rounded-[10px] px-2.5 text-sm font-medium whitespace-nowrap sm:px-3.5 sm:text-[15px] ${
                        isActive
                          ? 'bg-surface-raised text-text'
                          : 'text-[#c7cedd] hover:bg-surface hover:text-text'
                      }`
                    }
                  >
                    {reiter.name}
                  </NavLink>
                </li>
              ))}
            </ul>
          </nav>
          <button
            type="button"
            onClick={() => void abmelden()}
            className="min-h-11 rounded-[10px] px-3.5 text-text-muted hover:bg-surface hover:text-text"
          >
            Abmelden
          </button>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-4 py-8">
        <Outlet />
      </main>
    </div>
  )
}
