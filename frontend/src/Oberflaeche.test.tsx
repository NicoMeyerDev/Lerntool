/**
 * Tests für G8: Reiterleiste, Start, Lernen, Lernpfad, Projekt und Auswertung.
 */
import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'

import App from './App'
import { mockeApi, renderMitProvidern } from './test/hilfen'

const HEALTH = { 'GET /api/health/': { json: { status: 'ok', datenbank: 'ok' } } }
const LEER = { json: { anzahl: 0, eintraege: [] } }
const START_LEER = {
  json: { woche: null, woche_gesamt: 48, naechstes: null, zuletzt: null, liegen_geblieben: 0 },
}
const EINTRAG = {
  abschnitt_id: 5,
  lektion_id: 7,
  nummer: 2,
  titel: 'Arrays',
  woche_titel: 'Woche 2',
  thema_titel: 'PHP',
  faellig_am: '2027-04-06',
}

/**
 * Baut ein Bauteil für das Jahresprojekt.
 *
 * @param nummer - Position.
 * @param status - Status des Bauteils.
 * @returns Ein Bauteil im API-Format.
 */
function bauteil(nummer: number, status: 'abgeschlossen' | 'offen' | 'gesperrt') {
  return {
    id: nummer,
    nummer,
    slug: `teil-${String(nummer)}`,
    titel: `Teil ${String(nummer)}`,
    ziel: 'Ziel des Teils',
    sinn: 'Sinn des Teils',
    abdeckung: 'Abdeckung des Teils',
    zeit: 'Woche 1',
    stufe: 1,
    status,
    bearbeitbar: status !== 'gesperrt',
    abgeschlossen_am: null,
    projekttage_erledigt: 0,
    projekttage_gesamt: 0,
  }
}

describe('Reiterleiste', () => {
  it('zeigt die fünf Reiter und wechselt den Bereich', async () => {
    mockeApi({
      ...HEALTH,
      'GET /api/start/': START_LEER,
      'GET /api/themen/': { json: [] },
      'GET /api/nachholen/': LEER,
    })
    renderMitProvidern(<App />)

    const leiste = await screen.findByRole('navigation', { name: 'Hauptnavigation' })
    const namen = within(leiste)
      .getAllByRole('link')
      .map((link) => link.textContent)
    expect(namen).toEqual(['Start', 'Lernen', 'Lernpfad', 'Projekt', 'Auswertung'])

    await userEvent.click(within(leiste).getByRole('link', { name: 'Lernen' }))
    expect(await screen.findByRole('heading', { name: 'Lernen', level: 1 })).toBeInTheDocument()
  })
})

describe('Start', () => {
  it('zeigt Woche, zuletzt erledigtes Kapitel und führt mit dem großen Knopf zum nächsten Kapitel', async () => {
    mockeApi({
      ...HEALTH,
      'GET /api/start/': {
        json: {
          woche: {
            lektion_id: 7,
            titel: 'Woche 1: Variablen',
            woche: 1,
            kapitel_erledigt: 2,
            kapitel_gesamt: 5,
            projekttag: 'Trainingswerte bewerten',
          },
          woche_gesamt: 48,
          naechstes: { abschnitt_id: 5, lektion_id: 7, nummer: 3, titel: 'Vergleiche' },
          zuletzt: { abschnitt_id: 4, lektion_id: 7, nummer: 2, titel: 'Strings' },
          liegen_geblieben: 3,
        },
      },
    })
    renderMitProvidern(<App />)

    const knopf = await screen.findByRole('link', { name: 'Weiter mit Kapitel 3: Vergleiche' })
    expect(knopf).toHaveAttribute('href', '/lektionen/7')
    expect(screen.getByText('Lernwoche 1 von 48')).toBeInTheDocument()
    expect(screen.getByText('Woche 1: Variablen')).toBeInTheDocument()
    expect(screen.getByRole('progressbar', { name: '2 von 5 Kapiteln' })).toBeInTheDocument()
    expect(screen.getByText('Kapitel 2 · Strings')).toBeInTheDocument()
    expect(screen.getByText(/Projekttag am Freitag: Trainingswerte bewerten/)).toBeInTheDocument()
    expect(screen.getByText('3 Kapitel warten auf dich.')).toBeInTheDocument()
  })

  it('führt ohne offene Woche zum Lernen', async () => {
    mockeApi({ ...HEALTH, 'GET /api/start/': START_LEER })
    renderMitProvidern(<App />)

    expect(await screen.findByRole('link', { name: 'Weiter mit dem Lernen' })).toHaveAttribute(
      'href',
      '/lernen',
    )
    expect(screen.getByText('Nichts liegt zurück.')).toBeInTheDocument()
  })

  it('meldet Fehler beim Laden', async () => {
    mockeApi({ ...HEALTH, 'GET /api/start/': { status: 500, json: {} } })
    renderMitProvidern(<App />)

    expect(await screen.findByText('Der Stand konnte nicht geladen werden.')).toBeInTheDocument()
  })
})

const HEIMWEG_STATISTIK = {
  json: { faellig: 4, runden_beendet: 2, beste_serie: 5, themen: [] },
}

describe('Lernen', () => {
  it('zeigt die Weiter-Karte mit dem nächsten Kapitel und dem Stand der Woche', async () => {
    mockeApi({
      'GET /api/start/': {
        json: {
          woche: {
            lektion_id: 7,
            titel: 'Woche 1: Variablen',
            woche: 1,
            kapitel_erledigt: 2,
            kapitel_gesamt: 5,
            projekttag: null,
          },
          woche_gesamt: 48,
          naechstes: { abschnitt_id: 5, lektion_id: 7, nummer: 3, titel: 'Vergleiche' },
          zuletzt: null,
          liegen_geblieben: 0,
        },
      },
      'GET /api/heimweg/statistik/': HEIMWEG_STATISTIK,
      'GET /api/nachholen/': LEER,
      'GET /api/themen/': { json: [] },
    })
    renderMitProvidern(<App />, { pfad: '/lernen' })

    const karte = await screen.findByRole('link', { name: /Kapitel 3: Vergleiche/ })
    expect(karte).toHaveAttribute('href', '/lektionen/7')
    expect(within(karte).getByText('Kapitel 3: Vergleiche')).toBeInTheDocument()
    expect(
      screen.getByRole('progressbar', { name: /2 von 5 Kapiteln dieser Woche/ }),
    ).toBeInTheDocument()
  })

  it('lässt die Weiter-Karte weg, wenn nichts offen ist', async () => {
    mockeApi({
      'GET /api/start/': START_LEER,
      'GET /api/heimweg/statistik/': HEIMWEG_STATISTIK,
      'GET /api/nachholen/': LEER,
      'GET /api/themen/': { json: [] },
    })
    renderMitProvidern(<App />, { pfad: '/lernen' })

    expect(await screen.findByText('Nichts liegt zurück.')).toBeInTheDocument()
    expect(screen.queryByText('Weitermachen')).not.toBeInTheDocument()
  })

  it('erklärt das Heimweg-Quiz und nennt die fälligen Karten', async () => {
    mockeApi({
      'GET /api/start/': START_LEER,
      'GET /api/heimweg/statistik/': HEIMWEG_STATISTIK,
      'GET /api/nachholen/': LEER,
      'GET /api/themen/': { json: [] },
    })
    renderMitProvidern(<App />, { pfad: '/lernen' })

    const karte = await screen.findByRole('link', { name: /Heimweg-Quiz/ })
    expect(karte).toHaveAttribute('href', '/heimweg')
    expect(await within(karte).findByText(/Jetzt fällig: 4 Karten/)).toBeInTheDocument()
  })

  it('nennt bei einer fälligen Karte den Singular', async () => {
    mockeApi({
      'GET /api/start/': START_LEER,
      'GET /api/heimweg/statistik/': {
        json: { faellig: 1, runden_beendet: 0, beste_serie: 0, themen: [] },
      },
      'GET /api/nachholen/': LEER,
      'GET /api/themen/': { json: [] },
    })
    renderMitProvidern(<App />, { pfad: '/lernen' })

    expect(await screen.findByText(/Jetzt fällig: 1 Karte\./)).toBeInTheDocument()
  })

  it('zeigt das Heimweg-Quiz auch ohne Statistik, nur ohne Zahl', async () => {
    mockeApi({
      'GET /api/start/': START_LEER,
      'GET /api/heimweg/statistik/': { status: 500, json: {} },
      'GET /api/nachholen/': LEER,
      'GET /api/themen/': { json: [] },
    })
    renderMitProvidern(<App />, { pfad: '/lernen' })

    const karte = await screen.findByRole('link', { name: /Heimweg-Quiz/ })
    expect(karte).toHaveAttribute('href', '/heimweg')
    expect(within(karte).queryByText(/Jetzt fällig/)).not.toBeInTheDocument()
  })

  it('meldet, wenn der Stand nicht geladen werden kann', async () => {
    mockeApi({
      'GET /api/start/': { status: 500, json: {} },
      'GET /api/heimweg/statistik/': HEIMWEG_STATISTIK,
      'GET /api/nachholen/': LEER,
      'GET /api/themen/': { json: [] },
    })
    renderMitProvidern(<App />, { pfad: '/lernen' })

    expect(await screen.findByText('Der Stand konnte nicht geladen werden.')).toBeInTheDocument()
  })

  it('zeigt Nachholen und die Themen', async () => {
    mockeApi({
      'GET /api/start/': START_LEER,
      'GET /api/heimweg/statistik/': HEIMWEG_STATISTIK,
      'GET /api/nachholen/': { json: { anzahl: 1, eintraege: [EINTRAG] } },
      'GET /api/themen/': {
        json: [{ id: 1, titel: 'PHP', slug: 'php', beschreibung: 'Grundlagen', reihenfolge: 1 }],
      },
    })
    renderMitProvidern(<App />, { pfad: '/lernen' })

    expect(await screen.findByText(/1 Kapitel ist liegen geblieben/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Kapitel 2: Arrays/ })).toHaveAttribute(
      'href',
      '/lektionen/7',
    )
    expect(await screen.findByRole('link', { name: /PHP/ })).toHaveAttribute('href', '/themen/php')
  })
})

describe('Lernpfad', () => {
  it('zeigt Stufen mit Wochen und Meilensteinen', async () => {
    mockeApi({
      'GET /api/start/': START_LEER,
      'GET /api/themen/': {
        json: [{ id: 1, titel: 'PHP', slug: 'php', beschreibung: '', reihenfolge: 1 }],
      },
      'GET /api/themen/php/': {
        json: {
          id: 1,
          titel: 'PHP',
          slug: 'php',
          beschreibung: '',
          reihenfolge: 1,
          phasen: [
            {
              id: 1,
              titel: 'Grundlagen',
              slug: 'g',
              beschreibung: '',
              reihenfolge: 1,
              lektionen: [
                {
                  id: 7,
                  titel: 'Woche 1',
                  slug: 'w1',
                  zusammenfassung: '',
                  reihenfolge: 1,
                  kapitel_gesamt: 5,
                  kapitel_erledigt: 2,
                },
              ],
              projektaufgaben: [{ id: 3, titel: 'Einkaufsliste', reihenfolge: 1 }],
            },
          ],
        },
      },
    })
    renderMitProvidern(<App />, { pfad: '/lernpfad' })

    expect(await screen.findByText('Stufe 1: Grundlagen')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Woche 1' })).toHaveAttribute('href', '/lektionen/7')
    expect(screen.getByRole('link', { name: 'Meilenstein: Einkaufsliste' })).toBeInTheDocument()
  })
})

describe('Projekt', () => {
  const PROJEKT = {
    titel: 'Team-Analyse',
    ziel: 'Gesamtziel',
    sinn: 'Gesamtsinn',
    umfang: 'Gesamtumfang',
    abgeschlossen: 0,
    gesamt: 2,
    bauteile: [bauteil(1, 'offen'), bauteil(2, 'gesperrt')],
  }

  it('zeigt Gesamtsteckbrief, alle Karten lesbar und Sperre am zweiten Bauteil', async () => {
    mockeApi({ 'GET /api/jahresprojekt/': { json: PROJEKT } })
    renderMitProvidern(<App />, { pfad: '/projekt' })

    expect(await screen.findByRole('heading', { name: 'Team-Analyse' })).toBeInTheDocument()
    expect(screen.getByText('0 von 2 Bauteilen abgeschlossen')).toBeInTheDocument()
    expect(screen.getAllByText('Ziel des Teils')).toHaveLength(2)
    expect(screen.getByText(/Gesperrt bis das vorherige/)).toBeInTheDocument()
    expect(screen.getAllByRole('button', { name: 'Als abgeschlossen markieren' })).toHaveLength(1)
  })

  it('schließt das offene Bauteil ab und gibt das nächste frei', async () => {
    const danach = {
      ...PROJEKT,
      abgeschlossen: 1,
      bauteile: [bauteil(1, 'abgeschlossen'), bauteil(2, 'offen')],
    }
    mockeApi({
      'GET /api/jahresprojekt/': { json: PROJEKT },
      'PUT /api/jahresprojekt/bauteile/1/abschluss/': { json: danach },
    })
    renderMitProvidern(<App />, { pfad: '/projekt' })

    await userEvent.click(
      await screen.findByRole('button', { name: 'Als abgeschlossen markieren' }),
    )

    expect(await screen.findByText('1 von 2 Bauteilen abgeschlossen')).toBeInTheDocument()
    expect(screen.getAllByRole('button', { name: 'Als abgeschlossen markieren' })).toHaveLength(1)
    expect(screen.getByRole('button', { name: 'Wieder öffnen' })).toBeInTheDocument()
  })

  it('zeigt Fortschrittsring und je Bauteil eine Kachel mit Status und Sprungziel', async () => {
    const stand = {
      ...PROJEKT,
      abgeschlossen: 1,
      bauteile: [bauteil(1, 'abgeschlossen'), bauteil(2, 'offen')],
    }
    mockeApi({ 'GET /api/jahresprojekt/': { json: stand } })
    renderMitProvidern(<App />, { pfad: '/projekt' })

    expect(
      await screen.findByRole('img', { name: '1 von 2 Bauteilen, 50 Prozent' }),
    ).toBeInTheDocument()
    const kacheln = within(screen.getByRole('list', { name: 'Übersicht der Bauteile' }))
    const erste = kacheln.getByRole('link', { name: /1\. Teil 1/ })
    expect(erste).toHaveAttribute('href', '#bauteil-1')
    expect(within(erste).getByText('Fertig')).toBeInTheDocument()
    expect(kacheln.getByRole('link', { name: /2\. Teil 2/ })).toHaveTextContent('Bearbeitbar')
  })

  it('zeigt 100 Prozent und die Kachel „Gesperrt“', async () => {
    mockeApi({
      'GET /api/jahresprojekt/': {
        json: {
          ...PROJEKT,
          abgeschlossen: 2,
          bauteile: [bauteil(1, 'abgeschlossen'), bauteil(2, 'gesperrt')],
        },
      },
    })
    renderMitProvidern(<App />, { pfad: '/projekt' })

    expect(
      await screen.findByRole('img', { name: '2 von 2 Bauteilen, 100 Prozent' }),
    ).toBeInTheDocument()
    const kacheln = within(screen.getByRole('list', { name: 'Übersicht der Bauteile' }))
    expect(kacheln.getByRole('link', { name: /2\. Teil 2/ })).toHaveTextContent('Gesperrt')
  })

  it('zeigt 0 Prozent, wenn es keine Bauteile gibt', async () => {
    mockeApi({
      'GET /api/jahresprojekt/': { json: { ...PROJEKT, gesamt: 0, bauteile: [] } },
    })
    renderMitProvidern(<App />, { pfad: '/projekt' })

    expect(
      await screen.findByRole('img', { name: '0 von 0 Bauteilen, 0 Prozent' }),
    ).toBeInTheDocument()
  })

  it('meldet, wenn es noch kein Jahresprojekt gibt', async () => {
    mockeApi({ 'GET /api/jahresprojekt/': { status: 404, json: { detail: 'weg' } } })
    renderMitProvidern(<App />, { pfad: '/projekt' })

    expect(await screen.findByText('Es ist noch kein Jahresprojekt vorhanden.')).toBeInTheDocument()
  })

  /**
   * Antworten für einen Lernpfad mit drei Wochen: eine erledigt, eine angefangen, eine offen.
   *
   * @param naechste - Woche, in der es laut `GET /api/start/` weitergeht (oder null).
   * @returns Die Mock-Routen.
   */
  function pfadMitStand(naechste: number | null) {
    const woche = (id: number, erledigt: number) => ({
      id,
      titel: `Woche ${String(id)}`,
      slug: `w${String(id)}`,
      zusammenfassung: '',
      reihenfolge: id,
      kapitel_gesamt: 5,
      kapitel_erledigt: erledigt,
    })
    return {
      'GET /api/start/': {
        json:
          naechste === null
            ? START_LEER.json
            : {
                woche: {
                  lektion_id: naechste,
                  titel: `Woche ${String(naechste)}`,
                  woche: naechste,
                  kapitel_erledigt: 2,
                  kapitel_gesamt: 5,
                  projekttag: null,
                },
                woche_gesamt: 48,
                naechstes: { abschnitt_id: 9, lektion_id: naechste, nummer: 3, titel: 'X' },
                zuletzt: null,
                liegen_geblieben: 0,
              },
      },
      'GET /api/themen/': {
        json: [{ id: 1, titel: 'PHP', slug: 'php', beschreibung: '', reihenfolge: 1 }],
      },
      'GET /api/themen/php/': {
        json: {
          id: 1,
          titel: 'PHP',
          slug: 'php',
          beschreibung: '',
          reihenfolge: 1,
          phasen: [
            {
              id: 1,
              titel: 'Grundlagen',
              slug: 'g',
              beschreibung: '',
              reihenfolge: 1,
              lektionen: [woche(1, 5), woche(2, 2), woche(3, 0)],
              projektaufgaben: [],
            },
          ],
        },
      },
    }
  }

  it('zeigt je Woche Status und Fortschritt und markiert die nächste Woche', async () => {
    mockeApi(pfadMitStand(2))
    renderMitProvidern(<App />, { pfad: '/lernpfad' })

    const erste = (await screen.findByRole('link', { name: 'Woche 1' })).closest('li')
    const zweite = screen.getByRole('link', { name: 'Woche 2' }).closest('li')
    const dritte = screen.getByRole('link', { name: 'Woche 3' }).closest('li')
    expect(erste).not.toBeNull()
    expect(zweite).not.toBeNull()
    expect(dritte).not.toBeNull()
    if (erste === null || zweite === null || dritte === null) return

    expect(within(erste).getByText('Erledigt')).toBeInTheDocument()
    expect(within(erste).getByRole('progressbar', { name: '5 von 5 Kapiteln' })).toBeInTheDocument()
    expect(within(zweite).getByText('Als Nächstes')).toBeInTheDocument()
    expect(zweite).toHaveAttribute('aria-current', 'step')
    expect(
      within(zweite).getByRole('progressbar', { name: '2 von 5 Kapiteln' }),
    ).toBeInTheDocument()
    expect(within(dritte).queryByText('Als Nächstes')).not.toBeInTheDocument()
    expect(within(dritte).queryByText('Erledigt')).not.toBeInTheDocument()
    expect(dritte).not.toHaveAttribute('aria-current')
  })

  it('markiert keine Woche, wenn der Stand fehlt', async () => {
    mockeApi({ ...pfadMitStand(null), 'GET /api/start/': { status: 500, json: {} } })
    renderMitProvidern(<App />, { pfad: '/lernpfad' })

    expect(await screen.findByRole('link', { name: 'Woche 2' })).toBeInTheDocument()
    expect(screen.queryByText('Als Nächstes')).not.toBeInTheDocument()
  })

  it('markiert nichts, wenn alles erledigt ist', async () => {
    mockeApi(pfadMitStand(null))
    renderMitProvidern(<App />, { pfad: '/lernpfad' })

    expect(await screen.findByRole('link', { name: 'Woche 1' })).toBeInTheDocument()
    expect(screen.queryByText('Als Nächstes')).not.toBeInTheDocument()
  })
})
