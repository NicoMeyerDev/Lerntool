/**
 * Tests für Rückblick, Übungsaufgaben und Heimweg-Quiz in der Oberfläche.
 */
import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'

import App from './App'
import { gesendeterInhalt, mockeApi, renderMitProvidern } from './test/hilfen'

const LEKTION = {
  id: 7,
  phase: 1,
  titel: 'Woche 1',
  slug: 'w1',
  zusammenfassung: '',
  reihenfolge: 1,
  abschnitte: [{ id: 11, titel: 'Variablen', inhalt: 'Text', reihenfolge: 1, quiz_id: null }],
  quellen: [],
  test_id: null,
}
const BASIS = {
  'GET /api/lektionen/7/': { json: LEKTION },
  'GET /api/fortschritt/': { json: [] },
}
const FRAGE = {
  id: 1,
  text: 'Was ist $a?',
  reihenfolge: 1,
  antworten: [
    { id: 10, text: 'Variable', reihenfolge: 1 },
    { id: 11, text: 'Funktion', reihenfolge: 2 },
  ],
}

describe('Rückblick', () => {
  it('zeigt Fragen zum vorigen Kapitel und wertet sie aus', async () => {
    const attrappe = mockeApi({
      ...BASIS,
      'GET /api/abschnitte/11/rueckblick/': {
        json: { vorheriges_kapitel: { id: 10, titel: 'Einstieg' }, fragen: [FRAGE] },
      },
      'POST /api/abschnitte/11/rueckblick/': {
        json: {
          punkte: 1,
          max_punkte: 1,
          fragen: [
            {
              frage_id: 1,
              gewaehlte_antwort_id: 10,
              richtige_antwort_id: 10,
              ist_richtig: true,
              erklaerung: 'Ein Name mit $.',
            },
          ],
        },
      },
    })
    renderMitProvidern(<App />, { pfad: '/lektionen/7' })

    await userEvent.click(await screen.findByText('Rückblick: Einstieg'))
    await userEvent.click(screen.getByLabelText('Variable'))
    await userEvent.click(screen.getByRole('button', { name: 'Rückblick abgeben' }))

    expect(await screen.findByText('1 von 1 richtig')).toBeInTheDocument()
    expect(gesendeterInhalt(attrappe, 'POST', '/api/abschnitte/11/rueckblick/')).toEqual({
      antworten: [{ frage: 1, antwort: 10 }],
    })
  })

  it('bleibt weg, wenn es kein voriges Kapitel gibt', async () => {
    mockeApi({
      ...BASIS,
      'GET /api/abschnitte/11/rueckblick/': { json: { vorheriges_kapitel: null, fragen: [] } },
    })
    renderMitProvidern(<App />, { pfad: '/lektionen/7' })

    expect(await screen.findByRole('heading', { name: 'Variablen' })).toBeInTheDocument()
    expect(screen.queryByText(/Rückblick/)).not.toBeInTheDocument()
  })
})

describe('Übungsaufgaben', () => {
  /**
   * Lädt die Lektion mit einer Aufgabe.
   *
   * @param aufgabe - Die Aufgabe.
   * @param ergebnis - Antwort der Prüfung.
   * @returns Die Fetch-Attrappe.
   */
  function mitAufgabe(aufgabe: object, ergebnis: object) {
    return mockeApi({
      ...BASIS,
      'GET /api/abschnitte/11/aufgaben/': { json: [aufgabe] },
      'POST /api/aufgaben/5/pruefen/': { json: ergebnis },
    })
  }

  it('Ausgabe vorhersagen: sendet die Nummer der Option', async () => {
    const attrappe = mitAufgabe(
      {
        id: 5,
        typ: 'ausgabe_vorhersagen',
        anweisung: 'Was wird ausgegeben?',
        reihenfolge: 1,
        daten: { code: 'echo 1 + 1;', optionen: ['1', '2'] },
      },
      { ist_richtig: true, loesung: 1, erklaerung: 'Zwei.' },
    )
    renderMitProvidern(<App />, { pfad: '/lektionen/7' })

    await userEvent.click(await screen.findByRole('radio', { name: '2' }))
    await userEvent.click(screen.getByRole('button', { name: 'Prüfen' }))

    expect(await screen.findByText('Richtig!')).toBeInTheDocument()
    expect(gesendeterInhalt(attrappe, 'POST', '/api/aufgaben/5/pruefen/')).toEqual({ antwort: 1 })
  })

  it('Codezeilen ordnen: sendet die Zeilen in gewählter Reihenfolge, zeigt die Lösung bei Fehler', async () => {
    const attrappe = mitAufgabe(
      {
        id: 5,
        typ: 'code_puzzle',
        anweisung: 'Ordne.',
        reihenfolge: 1,
        daten: { teile: ['echo $a;', '$a = 1;'] },
      },
      { ist_richtig: false, loesung: ['$a = 1;', 'echo $a;'], erklaerung: '' },
    )
    renderMitProvidern(<App />, { pfad: '/lektionen/7' })

    await userEvent.click(await screen.findByRole('button', { name: 'echo $a;' }))
    await userEvent.click(screen.getByRole('button', { name: '$a = 1;' }))
    await userEvent.click(screen.getByRole('button', { name: 'Prüfen' }))

    expect(await screen.findByText('Nicht ganz.')).toBeInTheDocument()
    expect(screen.getByText(/Lösung:/)).toBeInTheDocument()
    expect(gesendeterInhalt(attrappe, 'POST', '/api/aufgaben/5/pruefen/')).toEqual({
      antwort: ['echo $a;', '$a = 1;'],
    })
  })

  it('stellt Backticks in der Anweisung als Code dar', async () => {
    mitAufgabe(
      {
        id: 5,
        typ: 'ausgabe_vorhersagen',
        anweisung: 'Was liefert `1.82` hier?',
        reihenfolge: 1,
        daten: { code: 'echo 1;', optionen: ['1', '2'] },
      },
      { ist_richtig: true, loesung: 0, erklaerung: '' },
    )
    renderMitProvidern(<App />, { pfad: '/lektionen/7' })

    const code = await screen.findByText('1.82')

    expect(code.tagName).toBe('CODE')
    expect(screen.queryByText(/`1\.82`/)).not.toBeInTheDocument()
  })

  it('Ausgabe vorhersagen: zeigt bei falscher Antwort den Text der richtigen Option, nicht den Index', async () => {
    mitAufgabe(
      {
        id: 5,
        typ: 'ausgabe_vorhersagen',
        anweisung: 'Was wird ausgegeben?',
        reihenfolge: 1,
        daten: { code: 'echo 1 + 1;', optionen: ['1', 'zwei', '3'] },
      },
      { ist_richtig: false, loesung: 1, erklaerung: '' },
    )
    renderMitProvidern(<App />, { pfad: '/lektionen/7' })

    await userEvent.click(await screen.findByRole('radio', { name: '3' }))
    await userEvent.click(screen.getByRole('button', { name: 'Prüfen' }))

    expect(await screen.findByText(/Lösung:\s*zwei/)).toBeInTheDocument()
  })

  it('Fehler finden: zeigt bei falscher Antwort Zeilennummer und Zeile', async () => {
    mitAufgabe(
      {
        id: 5,
        typ: 'fehler_finden',
        anweisung: 'Wo ist der Fehler?',
        reihenfolge: 1,
        daten: { code: ['$a = 1', 'echo $a;'] },
      },
      { ist_richtig: false, loesung: 1, erklaerung: '' },
    )
    renderMitProvidern(<App />, { pfad: '/lektionen/7' })

    await userEvent.click(await screen.findByRole('radio', { name: /echo \$a;$/ }))
    await userEvent.click(screen.getByRole('button', { name: 'Prüfen' }))

    expect(await screen.findByText(/Lösung:\s*Zeile 1: \$a = 1/)).toBeInTheDocument()
  })

  it('Fehler finden: sendet die Zeilennummer ab 1', async () => {
    const attrappe = mitAufgabe(
      {
        id: 5,
        typ: 'fehler_finden',
        anweisung: 'Wo ist der Fehler?',
        reihenfolge: 1,
        daten: { code: ['$a = 1', 'echo $a;'] },
      },
      { ist_richtig: true, loesung: 1, erklaerung: 'Semikolon fehlt.' },
    )
    renderMitProvidern(<App />, { pfad: '/lektionen/7' })

    await userEvent.click(await screen.findByRole('radio', { name: /\$a = 1$/ }))
    await userEvent.click(screen.getByRole('button', { name: 'Prüfen' }))

    expect(await screen.findByText('Semikolon fehlt.')).toBeInTheDocument()
    expect(gesendeterInhalt(attrappe, 'POST', '/api/aufgaben/5/pruefen/')).toEqual({ antwort: 1 })
  })

  it('Begriff finden: sendet den eingetippten Text', async () => {
    const attrappe = mitAufgabe(
      {
        id: 5,
        typ: 'begriff_finden',
        anweisung: 'Wie heißt das?',
        reihenfolge: 1,
        daten: { modus: 'eingabe', beschreibung: 'Paketverwaltung für PHP' },
      },
      { ist_richtig: true, loesung: 'Composer', erklaerung: '' },
    )
    renderMitProvidern(<App />, { pfad: '/lektionen/7' })

    await userEvent.type(await screen.findByLabelText('Dein Begriff'), 'composer')
    await userEvent.click(screen.getByRole('button', { name: 'Prüfen' }))

    expect(await screen.findByText('Richtig!')).toBeInTheDocument()
    expect(gesendeterInhalt(attrappe, 'POST', '/api/aufgaben/5/pruefen/')).toEqual({
      antwort: 'composer',
    })
  })

  it('zeigt Prüfungsfehler an', async () => {
    mockeApi({
      ...BASIS,
      'GET /api/abschnitte/11/aufgaben/': {
        json: [
          {
            id: 5,
            typ: 'begriff_finden',
            anweisung: 'x',
            reihenfolge: 1,
            daten: { modus: 'eingabe', beschreibung: 'b' },
          },
        ],
      },
      'POST /api/aufgaben/5/pruefen/': { status: 400, json: { detail: 'Ungültig' } },
    })
    renderMitProvidern(<App />, { pfad: '/lektionen/7' })

    await userEvent.type(await screen.findByLabelText('Dein Begriff'), 'x')
    await userEvent.click(screen.getByRole('button', { name: 'Prüfen' }))

    expect(await screen.findByText(/Prüfung fehlgeschlagen/)).toBeInTheDocument()
  })
})

describe('Heimweg-Quiz', () => {
  const STATISTIK = {
    faellig: 4,
    runden_beendet: 2,
    beste_serie: 5,
    themen: [
      {
        slug: 'php',
        titel: 'PHP',
        richtig: 3,
        falsch: 1,
        trefferquote_prozent: 75,
        karten_je_fach: [1, 2, 0, 0, 0],
        faellig: 2,
      },
    ],
  }

  it('zeigt die Statistik und spielt eine Runde', async () => {
    const attrappe = mockeApi({
      'GET /api/heimweg/statistik/': { json: STATISTIK },
      'POST /api/heimweg/runden/': {
        status: 201,
        json: {
          id: 3,
          gestartet_am: '2027-04-01T10:00:00Z',
          beendet_am: null,
          serie: 0,
          beste_serie: 0,
          beantwortet: 0,
          fragen: [{ ...FRAGE, beantwortet: false }],
        },
      },
      'POST /api/heimweg/runden/3/antwort/': {
        json: {
          ist_richtig: true,
          richtige_antwort_id: 10,
          erklaerung: 'Ein Name mit $.',
          fach: 2,
          faellig_am: '2027-04-04',
          serie: 1,
          beste_serie: 1,
          beantwortet: 1,
          gesamt: 1,
          beendet: true,
          richtige: 1,
        },
      },
    })
    renderMitProvidern(<App />, { pfad: '/heimweg' })

    expect(await screen.findByText(/75 %/)).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Runde starten' }))
    await userEvent.click(await screen.findByRole('button', { name: 'Variable' }))

    expect(await screen.findByText('Richtig!')).toBeInTheDocument()
    expect(gesendeterInhalt(attrappe, 'POST', '/api/heimweg/runden/3/antwort/')).toEqual({
      frage: 1,
      antwort: 10,
    })
    await userEvent.click(screen.getByRole('button', { name: 'Weiter' }))
    expect(await screen.findByText('1 von 1 richtig.')).toBeInTheDocument()
  })

  it('erklärt, wenn nichts fällig ist (409)', async () => {
    mockeApi({
      'GET /api/heimweg/statistik/': { json: STATISTIK },
      'POST /api/heimweg/runden/': { status: 409, json: { detail: 'Nichts fällig' } },
    })
    renderMitProvidern(<App />, { pfad: '/heimweg' })

    await userEvent.click(await screen.findByRole('button', { name: 'Runde starten' }))

    expect(await screen.findByText(/nichts fällig/i)).toBeInTheDocument()
  })
})
