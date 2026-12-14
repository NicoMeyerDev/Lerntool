/**
 * Tests für G9: Wochenzusammenfassung und Lernprotokoll in der Oberfläche.
 */
import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'

import App from './App'
import { gesendeterInhalt, mockeApi, renderMitProvidern } from './test/hilfen'

const WOCHE = {
  woche_start: '2027-04-05',
  woche_ende: '2027-04-11',
  abschnitte_gelesen: 4,
  quizze_bearbeitet: 3,
  tests_bearbeitet: 1,
  projekttage_erledigt: 1,
  trefferquote_prozent: 80,
  liegen_geblieben: 2,
  lief_gut: 'Arrays',
  lief_schlecht: '',
  eigener_satz: '',
}
const DASHBOARD_FEHLT = { 'GET /api/dashboard/': { status: 500, json: {} } }

describe('Wochenzusammenfassung', () => {
  it('zeigt Zahlen und gespeicherte Texte', async () => {
    mockeApi({ ...DASHBOARD_FEHLT, 'GET /api/auswertung/woche/': { json: WOCHE } })
    renderMitProvidern(<App />, { pfad: '/auswertung' })

    expect(await screen.findByText('05.04.2027 – 11.04.2027')).toBeInTheDocument()
    expect(screen.getByText('Trefferquote: 80 % · Liegen geblieben: 2')).toBeInTheDocument()
    expect(screen.getByLabelText('Das lief gut')).toHaveValue('Arrays')
  })

  it('speichert die drei Texte', async () => {
    const attrappe = mockeApi({
      ...DASHBOARD_FEHLT,
      'GET /api/auswertung/woche/': { json: WOCHE },
      'PUT /api/auswertung/woche/': { json: { ...WOCHE, lief_schlecht: 'Zeit' } },
    })
    renderMitProvidern(<App />, { pfad: '/auswertung' })

    await userEvent.type(await screen.findByLabelText('Das lief schlecht'), 'Zeit')
    await userEvent.click(screen.getByRole('button', { name: 'Speichern' }))

    expect(await screen.findByText('Gespeichert.')).toBeInTheDocument()
    expect(gesendeterInhalt(attrappe, 'PUT', '/api/auswertung/woche/')).toEqual({
      lief_gut: 'Arrays',
      lief_schlecht: 'Zeit',
      eigener_satz: '',
    })
  })

  it('blättert zur Vorwoche', async () => {
    const attrappe = mockeApi({
      ...DASHBOARD_FEHLT,
      'GET /api/auswertung/woche/': { json: WOCHE },
      'GET /api/auswertung/woche/?datum=2027-03-29': {
        json: {
          ...WOCHE,
          woche_start: '2027-03-29',
          woche_ende: '2027-04-04',
          liegen_geblieben: null,
        },
      },
    })
    renderMitProvidern(<App />, { pfad: '/auswertung' })

    await userEvent.click(await screen.findByRole('button', { name: /Vorwoche/ }))

    expect(await screen.findByText('29.03.2027 – 04.04.2027')).toBeInTheDocument()
    expect(attrappe).toHaveBeenCalledWith(
      '/api/auswertung/woche/?datum=2027-03-29',
      expect.anything(),
    )
  })

  it('meldet Ladefehler', async () => {
    mockeApi({ ...DASHBOARD_FEHLT, 'GET /api/auswertung/woche/': { status: 500, json: {} } })
    renderMitProvidern(<App />, { pfad: '/auswertung' })

    expect(
      await screen.findByText('Die Wochenzusammenfassung konnte nicht geladen werden.'),
    ).toBeInTheDocument()
  })
})

describe('Lernprotokoll', () => {
  it('zeigt Inhalte, Ziele mit Beleg und Verbesserungsbedarf', async () => {
    const monat = new Date()
    const schluessel = `${String(monat.getFullYear())}-${String(monat.getMonth() + 1).padStart(2, '0')}`
    mockeApi({
      [`GET /api/auswertung/protokoll/?monat=${schluessel}`]: {
        json: {
          jahr: 2027,
          monat: 4,
          bearbeitet: [{ thema: 'PHP', woche: 'Woche 1', kapitel: 'Variablen', am: '2027-04-07' }],
          erreicht: [{ titel: 'Quiz: Variablen', beleg: '4 von 5 Punkten', am: '2027-04-08' }],
          verbesserung: [{ titel: 'Test: Woche 1', beleg: '1 von 4 Punkten', am: '2027-04-09' }],
          liegen_geblieben: 3,
        },
      },
    })
    renderMitProvidern(<App />, { pfad: '/auswertung/protokoll' })

    expect(await screen.findByText(/PHP, Woche 1: Variablen/)).toBeInTheDocument()
    expect(screen.getByText(/Quiz: Variablen – 4 von 5 Punkten/)).toBeInTheDocument()
    expect(screen.getByText(/Test: Woche 1 – 1 von 4 Punkten/)).toBeInTheDocument()
    expect(screen.getByText('Liegen geblieben: 3 Kapitel.')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Drucken / als PDF speichern' })).toBeInTheDocument()
  })

  it('meldet Ladefehler', async () => {
    mockeApi({})
    renderMitProvidern(<App />, { pfad: '/auswertung/protokoll' })

    expect(
      await screen.findByText('Das Lernprotokoll konnte nicht geladen werden.'),
    ).toBeInTheDocument()
  })
})
