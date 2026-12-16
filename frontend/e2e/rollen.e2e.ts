/**
 * Durchläufe in Rollen: neuer Lernender, Lernender mit Rückstand, Handy und PC (Projekt „pc“
 * und „handy“ in `playwright.config.ts`). Alle API-Antworten sind erfundene Beispieldaten.
 */
import { expect, test, type Page } from '@playwright/test'

const THEMA = {
  id: 1,
  titel: 'PHP/Laravel',
  slug: 'php',
  beschreibung: 'Grundlagen',
  reihenfolge: 1,
}
const BAUTEIL = {
  ziel: 'Ziel des Teils',
  sinn: 'Sinn des Teils',
  abdeckung: 'Abdeckung des Teils',
  zeit: 'Woche 1',
  stufe: 1,
  abgeschlossen_am: null,
  projekttage_erledigt: 0,
  projekttage_gesamt: 0,
}
const PROJEKT = {
  titel: 'Team-Analyse',
  ziel: 'Gesamtziel',
  sinn: 'Gesamtsinn',
  umfang: 'Gesamtumfang',
  abgeschlossen: 0,
  gesamt: 2,
  bauteile: [
    {
      ...BAUTEIL,
      id: 1,
      nummer: 1,
      slug: 'a',
      titel: 'Erstes Teil',
      status: 'offen',
      bearbeitbar: true,
    },
    {
      ...BAUTEIL,
      id: 2,
      nummer: 2,
      slug: 'b',
      titel: 'Zweites Teil',
      status: 'gesperrt',
      bearbeitbar: false,
    },
  ],
}
const WOCHE = {
  woche_start: '2027-04-05',
  woche_ende: '2027-04-11',
  abschnitte_gelesen: 0,
  quizze_bearbeitet: 0,
  tests_bearbeitet: 0,
  projekttage_erledigt: 0,
  trefferquote_prozent: null,
  liegen_geblieben: 0,
  lief_gut: '',
  lief_schlecht: '',
  eigener_satz: '',
}
const EINTRAG = {
  abschnitt_id: 5,
  lektion_id: 7,
  nummer: 2,
  titel: 'Arrays',
  woche_titel: 'Woche 2',
  thema_titel: 'PHP/Laravel',
  faellig_am: '2027-04-06',
}

/**
 * Meldet den Nutzer an und beantwortet alle API-Aufrufe mit Beispieldaten.
 *
 * @param page - Die Seite.
 * @param nachholen - Anzahl liegengebliebener Kapitel (0 = nichts liegt zurück).
 */
async function vorbereiten(page: Page, nachholen: number) {
  await page.addInitScript(() => {
    localStorage.setItem('lerntool.token', 'test')
  })
  await page.route(/^https?:\/\/[^/]+\/api\//, async (route) => {
    const pfad = new URL(route.request().url()).pathname
    const antworten: Record<string, unknown> = {
      '/api/health/': { status: 'ok', datenbank: 'ok' },
      '/api/start/': {
        woche: null,
        woche_gesamt: 48,
        naechstes:
          nachholen > 0 ? { abschnitt_id: 5, lektion_id: 7, nummer: 2, titel: 'Arrays' } : null,
        zuletzt: null,
        liegen_geblieben: nachholen,
      },
      '/api/nachholen/': {
        anzahl: nachholen,
        eintraege: nachholen > 0 ? [EINTRAG] : [],
      },
      '/api/themen/': [THEMA],
      '/api/heimweg/statistik/': { faellig: 0, runden_beendet: 0, beste_serie: 0, themen: [] },
      '/api/jahresprojekt/': PROJEKT,
      '/api/auswertung/woche/': WOCHE,
      '/api/dashboard/': { detail: 'nicht im Test' },
    }
    const inhalt = antworten[pfad]
    await route.fulfill({
      status: inhalt === undefined || pfad === '/api/dashboard/' ? 404 : 200,
      contentType: 'application/json',
      body: JSON.stringify(inhalt ?? { detail: 'nicht im Test' }),
    })
  })
}

test.describe('Neuer Lernender', () => {
  test('sieht den Start, nichts Liegengebliebenes und kommt zu allen fünf Bereichen', async ({
    page,
  }) => {
    await vorbereiten(page, 0)
    await page.goto('/')

    await expect(page.getByRole('heading', { name: 'Willkommen zurück' })).toBeVisible()
    await expect(page.getByText('Nichts liegt zurück.')).toBeVisible()
    await expect(page.getByRole('link', { name: 'Weiter mit dem Lernen' })).toBeVisible()

    const leiste = page.getByRole('navigation', { name: 'Hauptnavigation' })
    await leiste.getByRole('link', { name: 'Lernen' }).click()
    await expect(page.getByRole('heading', { name: 'Lernen', level: 1 })).toBeVisible()
    await expect(page.getByRole('link', { name: /PHP\/Laravel/ })).toBeVisible()

    await leiste.getByRole('link', { name: 'Projekt' }).click()
    await expect(page.getByRole('heading', { name: 'Team-Analyse' })).toBeVisible()

    await leiste.getByRole('link', { name: 'Auswertung' }).click()
    await expect(page.getByRole('heading', { name: 'Auswertung', level: 1 })).toBeVisible()
    await expect(page.getByText('05.04.2027 – 11.04.2027')).toBeVisible()
  })

  test('sieht im Projekt alle Karten, aber nur das erste ist bearbeitbar', async ({ page }) => {
    await vorbereiten(page, 0)
    await page.goto('/projekt')

    const karten = page.getByRole('list', { name: 'Bauteile', exact: true })
    await expect(karten.getByText('Erstes Teil')).toBeVisible()
    await expect(karten.getByText('Zweites Teil')).toBeVisible()
    await expect(page.getByText(/Gesperrt bis das vorherige/)).toBeVisible()
    await karten.getByText('Erstes Teil').click()
    await karten.getByText('Zweites Teil').click()
    await expect(page.getByText('Ziel des Teils')).toHaveCount(2)
    await expect(page.getByRole('button', { name: 'Als abgeschlossen markieren' })).toHaveCount(1)
  })
})

test.describe('Lernender mit Rückstand', () => {
  test('sieht, was liegen geblieben ist, und der Weiter-Knopf führt dorthin', async ({ page }) => {
    await vorbereiten(page, 3)
    await page.goto('/')

    await expect(page.getByText('3 Kapitel warten auf dich.')).toBeVisible()
    const weiter = page.getByRole('link', { name: 'Weiter mit Kapitel 2: Arrays' })
    await expect(weiter).toHaveAttribute('href', '/lektionen/7')

    await page.goto('/lernen')
    await expect(page.getByText(/3 Kapitel sind liegen geblieben/)).toBeVisible()
    await expect(page.getByText(/Der Plan verschiebt sich nicht/)).toBeVisible()
  })
})

test.describe('Bedienung', () => {
  test('die Reiterleiste bleibt sichtbar und bedienbar (Handy und PC)', async ({ page }) => {
    await vorbereiten(page, 0)
    await page.goto('/')

    const leiste = page.getByRole('navigation', { name: 'Hauptnavigation' })
    await expect(leiste.getByRole('link')).toHaveCount(5)
    for (const link of await leiste.getByRole('link').all()) {
      const box = await link.boundingBox()
      expect(box).not.toBeNull()
      expect(box?.height ?? 0).toBeGreaterThanOrEqual(44)
    }
    const breite = await page.evaluate(() => document.documentElement.scrollWidth)
    const fenster = await page.evaluate(() => window.innerWidth)
    expect(breite).toBeLessThanOrEqual(fenster)
  })

  test('ohne Anmeldung landet man beim Login', async ({ page }) => {
    await page.goto('/')

    await expect(page.getByRole('button', { name: 'Anmelden' })).toBeVisible()
  })
})
