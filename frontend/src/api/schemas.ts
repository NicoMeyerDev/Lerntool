/**
 * zod-Schemas der API-Antworten. Sie prüfen zur Laufzeit, dass das Backend liefert,
 * was die Oberfläche erwartet, und erzeugen daraus die TypeScript-Typen.
 *
 * Feldnamen entsprechen dem Backend (backend/lernen/serializers.py).
 */
import { z } from 'zod'

/** Antwort von `POST /api/auth/login/`. */
export const tokenSchema = z.object({ token: z.string().min(1) })

/** Antwort ohne Inhalt (204). */
export const leerSchema = z.undefined()

/** Thema in der Übersicht. */
export const themaSchema = z.object({
  id: z.number(),
  titel: z.string(),
  slug: z.string(),
  beschreibung: z.string(),
  reihenfolge: z.number(),
})
export type Thema = z.infer<typeof themaSchema>
export const themenSchema = z.array(themaSchema)

/** Lektion in der Gliederung einer Phase. */
export const lektionKurzSchema = z.object({
  id: z.number(),
  titel: z.string(),
  slug: z.string(),
  zusammenfassung: z.string(),
  reihenfolge: z.number(),
  kapitel_gesamt: z.number(),
  kapitel_erledigt: z.number(),
})

/** Phase mit Lektionen und Projektaufgaben. */
export const phaseSchema = z.object({
  id: z.number(),
  titel: z.string(),
  slug: z.string(),
  beschreibung: z.string(),
  reihenfolge: z.number(),
  lektionen: z.array(lektionKurzSchema),
  projektaufgaben: z.array(
    z.object({ id: z.number(), titel: z.string(), reihenfolge: z.number() }),
  ),
})

/** Thema mit vollständiger Gliederung. */
export const themaDetailSchema = themaSchema.extend({ phasen: z.array(phaseSchema) })
export type ThemaDetail = z.infer<typeof themaDetailSchema>

/** Abschnitt einer Lektion mit Lerntext (Markdown). */
export const abschnittSchema = z.object({
  id: z.number(),
  titel: z.string(),
  inhalt: z.string(),
  reihenfolge: z.number(),
  quiz_id: z.number().nullable(),
})
export type Abschnitt = z.infer<typeof abschnittSchema>

/** Lektion mit Abschnitten und Quellen. */
export const lektionSchema = z.object({
  id: z.number(),
  phase: z.number(),
  titel: z.string(),
  slug: z.string(),
  zusammenfassung: z.string(),
  reihenfolge: z.number(),
  abschnitte: z.array(abschnittSchema),
  quellen: z.array(z.object({ titel: z.string(), url: z.string() })),
  test_id: z.number().nullable(),
})
export type Lektion = z.infer<typeof lektionSchema>

/** Quiz zum Beantworten (ohne Lösung). */
export const quizSchema = z.object({
  id: z.number(),
  abschnitt: z.number(),
  fragen: z.array(
    z.object({
      id: z.number(),
      text: z.string(),
      reihenfolge: z.number(),
      antworten: z.array(z.object({ id: z.number(), text: z.string(), reihenfolge: z.number() })),
    }),
  ),
})
export type Quiz = z.infer<typeof quizSchema>

/** Auswertung einer Quiz-Abgabe. */
export const quizErgebnisSchema = z.object({
  punkte: z.number(),
  max_punkte: z.number(),
  bestwert: z.number(),
  fragen: z.array(
    z.object({
      frage_id: z.number(),
      gewaehlte_antwort_id: z.number().nullable(),
      richtige_antwort_id: z.number().nullable(),
      ist_richtig: z.boolean(),
      erklaerung: z.string(),
    }),
  ),
})
export type QuizErgebnis = z.infer<typeof quizErgebnisSchema>

/** Ein Fortschritts-Eintrag des angemeldeten Nutzers. */
export const fortschrittSchema = z.object({
  id: z.number(),
  abschnitt: z.number().nullable(),
  quiz: z.number().nullable(),
  test: z.number().nullable(),
  projektaufgabe: z.number().nullable(),
  punkte: z.number().nullable(),
  max_punkte: z.number().nullable(),
  erledigt_am: z.string(),
})
export type Fortschritt = z.infer<typeof fortschrittSchema>
export const fortschrittListeSchema = z.array(fortschrittSchema)

/** Test zum Beantworten (ohne Lösung) mit Zeitlimit. */
export const testSchema = z.object({
  id: z.number(),
  lektion: z.number(),
  zeitlimit_minuten: z.number(),
  fragen: quizSchema.shape.fragen,
})
export type TestAufgabe = z.infer<typeof testSchema>

/** Antwort auf `POST /api/tests/<id>/start/`: Restzeit laut Server. */
export const testStartSchema = z.object({
  versuch_id: z.number(),
  gestartet_am: z.string(),
  endet_am: z.string(),
  sekunden_rest: z.number(),
})
export type TestStart = z.infer<typeof testStartSchema>

/** Projektaufgabe mit Checkliste und Stand des Nutzers. */
export const projektSchema = z.object({
  id: z.number(),
  phase: z.number(),
  titel: z.string(),
  beschreibung: z.string(),
  punkte: z.array(
    z.object({ id: z.number(), text: z.string(), reihenfolge: z.number(), erledigt: z.boolean() }),
  ),
  erledigt: z.number(),
  gesamt: z.number(),
  abgeschlossen: z.boolean(),
})
export type Projekt = z.infer<typeof projektSchema>

/** Dashboard: Statistiken, Abzeichen und Meilensteine (Berechnung im Backend). */
export const dashboardSchema = z.object({
  statistik: z.object({
    abschnitte_gelesen: z.number(),
    abschnitte_gesamt: z.number(),
    quizze_bearbeitet: z.number(),
    quizze_gesamt: z.number(),
    tests_bearbeitet: z.number(),
    tests_gesamt: z.number(),
    projekte_erledigt: z.number(),
    projekte_gesamt: z.number(),
    trefferquote_prozent: z.number().nullable(),
  }),
  themen: z.array(
    z.object({ slug: z.string(), titel: z.string(), erledigt: z.number(), gesamt: z.number() }),
  ),
  abzeichen: z.array(
    z.object({
      schluessel: z.string(),
      titel: z.string(),
      beschreibung: z.string(),
      erreicht: z.boolean(),
    }),
  ),
  meilensteine: z.array(
    z.object({
      schluessel: z.string(),
      titel: z.string(),
      aktuell: z.number(),
      ziel: z.number(),
      erreicht: z.boolean(),
    }),
  ),
})
export type Dashboard = z.infer<typeof dashboardSchema>

/** Ein liegengebliebenes Kapitel (`GET /api/nachholen/`). */
export const nachholenSchema = z.object({
  anzahl: z.number(),
  eintraege: z.array(
    z.object({
      abschnitt_id: z.number(),
      lektion_id: z.number(),
      nummer: z.number(),
      titel: z.string(),
      woche_titel: z.string(),
      thema_titel: z.string(),
      faellig_am: z.string(),
    }),
  ),
})
export type Nachholen = z.infer<typeof nachholenSchema>

/** Ein Bauteil des Jahresprojekts mit Steckbrief und Stand (`GET /api/jahresprojekt/`). */
export const bauteilSchema = z.object({
  id: z.number(),
  nummer: z.number(),
  slug: z.string(),
  titel: z.string(),
  ziel: z.string(),
  sinn: z.string(),
  abdeckung: z.string(),
  zeit: z.string(),
  stufe: z.number(),
  status: z.enum(['abgeschlossen', 'offen', 'gesperrt']),
  bearbeitbar: z.boolean(),
  abgeschlossen_am: z.string().nullable(),
  projekttage_erledigt: z.number(),
  projekttage_gesamt: z.number(),
})
export type Bauteil = z.infer<typeof bauteilSchema>

/** Gesamtsteckbrief des Jahresprojekts mit allen Bauteilen. */
export const jahresprojektSchema = z.object({
  titel: z.string(),
  ziel: z.string(),
  sinn: z.string(),
  umfang: z.string(),
  abgeschlossen: z.number(),
  gesamt: z.number(),
  bauteile: z.array(bauteilSchema),
})
export type Jahresprojekt = z.infer<typeof jahresprojektSchema>

/** Übungsaufgabe ohne Lösung (`GET /api/abschnitte/<id>/aufgaben/`). */
export const aufgabeSchema = z.object({
  id: z.number(),
  typ: z.string(),
  anweisung: z.string(),
  daten: z.record(z.string(), z.unknown()),
  reihenfolge: z.number(),
})
export type Aufgabe = z.infer<typeof aufgabeSchema>
export const aufgabenSchema = z.array(aufgabeSchema)

/** Auswertung einer Aufgabe (`POST /api/aufgaben/<id>/pruefen/`). */
export const aufgabenErgebnisSchema = z.object({
  ist_richtig: z.boolean(),
  loesung: z.unknown(),
  erklaerung: z.string(),
})
export type AufgabenErgebnis = z.infer<typeof aufgabenErgebnisSchema>

/** Rückblick-Fragen zum vorigen Kapitel (nichts wird gespeichert). */
export const rueckblickSchema = z.object({
  vorheriges_kapitel: z.object({ id: z.number(), titel: z.string() }).nullable(),
  fragen: quizSchema.shape.fragen,
})
export type Rueckblick = z.infer<typeof rueckblickSchema>

/** Auswertung des Rückblicks. */
export const rueckblickErgebnisSchema = z.object({
  punkte: z.number(),
  max_punkte: z.number(),
  fragen: quizErgebnisSchema.shape.fragen,
})

/** Runde des Heimweg-Quiz mit Fragen ohne Lösung. */
export const heimwegRundeSchema = z.object({
  id: z.number(),
  gestartet_am: z.string(),
  beendet_am: z.string().nullable(),
  serie: z.number(),
  beste_serie: z.number(),
  beantwortet: z.number(),
  fragen: z.array(
    z.object({
      id: z.number(),
      text: z.string(),
      antworten: z.array(z.object({ id: z.number(), text: z.string(), reihenfolge: z.number() })),
      beantwortet: z.boolean(),
    }),
  ),
})
export type HeimwegRunde = z.infer<typeof heimwegRundeSchema>

/** Ergebnis einer beantworteten Heimweg-Frage. */
export const heimwegAntwortSchema = z.object({
  ist_richtig: z.boolean(),
  richtige_antwort_id: z.number().nullable(),
  erklaerung: z.string(),
  fach: z.number(),
  faellig_am: z.string(),
  serie: z.number(),
  beste_serie: z.number(),
  beantwortet: z.number(),
  gesamt: z.number(),
  beendet: z.boolean(),
  richtige: z.number(),
})
export type HeimwegAntwort = z.infer<typeof heimwegAntwortSchema>

/** Statistik des Heimweg-Quiz. */
export const heimwegStatistikSchema = z.object({
  faellig: z.number(),
  runden_beendet: z.number(),
  beste_serie: z.number(),
  themen: z.array(
    z.object({
      slug: z.string(),
      titel: z.string(),
      richtig: z.number(),
      falsch: z.number(),
      trefferquote_prozent: z.number().nullable(),
      karten_je_fach: z.array(z.number()),
      faellig: z.number(),
    }),
  ),
})
export type HeimwegStatistik = z.infer<typeof heimwegStatistikSchema>

/** Wochenzusammenfassung: Zahlen vom Backend und eigene Texte. */
export const wochenzusammenfassungSchema = z.object({
  woche_start: z.string(),
  woche_ende: z.string(),
  abschnitte_gelesen: z.number(),
  quizze_bearbeitet: z.number(),
  tests_bearbeitet: z.number(),
  projekttage_erledigt: z.number(),
  trefferquote_prozent: z.number().nullable(),
  liegen_geblieben: z.number().nullable(),
  lief_gut: z.string(),
  lief_schlecht: z.string(),
  eigener_satz: z.string(),
})
export type Wochenzusammenfassung = z.infer<typeof wochenzusammenfassungSchema>

/** Datenbasis des Monats-Lernprotokolls. */
export const lernprotokollSchema = z.object({
  jahr: z.number(),
  monat: z.number(),
  bearbeitet: z.array(
    z.object({ thema: z.string(), woche: z.string(), kapitel: z.string(), am: z.string() }),
  ),
  erreicht: z.array(z.object({ titel: z.string(), beleg: z.string(), am: z.string() })),
  verbesserung: z.array(z.object({ titel: z.string(), beleg: z.string(), am: z.string() })),
  liegen_geblieben: z.number().nullable(),
})
export type Lernprotokoll = z.infer<typeof lernprotokollSchema>

/** Kapitel-Hinweis für die Startseite. */
export const kapitelHinweisSchema = z.object({
  abschnitt_id: z.number(),
  lektion_id: z.number(),
  nummer: z.number(),
  titel: z.string(),
})

/** Stand der Startseite (`GET /api/start/`). */
export const startSchema = z.object({
  woche: z
    .object({
      lektion_id: z.number(),
      titel: z.string(),
      woche: z.number().nullable(),
      kapitel_erledigt: z.number(),
      kapitel_gesamt: z.number(),
      projekttag: z.string().nullable(),
    })
    .nullable(),
  woche_gesamt: z.number(),
  naechstes: kapitelHinweisSchema.nullable(),
  zuletzt: kapitelHinweisSchema.nullable(),
  liegen_geblieben: z.number(),
})
export type Startstand = z.infer<typeof startSchema>
