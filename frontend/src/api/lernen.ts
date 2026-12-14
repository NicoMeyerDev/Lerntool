/**
 * React-Hooks für die Lern-API (TanStack Query). Reine Datenbeschaffung, keine
 * Geschäftslogik: Auswertung und Speichern übernimmt das Backend.
 */
import {
  useMutation,
  useQuery,
  useQueryClient,
  type UseMutationResult,
  type UseQueryResult,
} from '@tanstack/react-query'

import { apiAnfrage } from './client'
import {
  dashboardSchema,
  fortschrittListeSchema,
  aufgabenErgebnisSchema,
  aufgabenSchema,
  fortschrittSchema,
  lernprotokollSchema,
  wochenzusammenfassungSchema,
  heimwegAntwortSchema,
  heimwegRundeSchema,
  heimwegStatistikSchema,
  rueckblickErgebnisSchema,
  rueckblickSchema,
  jahresprojektSchema,
  nachholenSchema,
  startSchema,
  lektionSchema,
  projektSchema,
  quizErgebnisSchema,
  quizSchema,
  testSchema,
  testStartSchema,
  themaDetailSchema,
  themenSchema,
  type Dashboard,
  type Aufgabe,
  type AufgabenErgebnis,
  type Fortschritt,
  type Lernprotokoll,
  type Wochenzusammenfassung,
  type HeimwegAntwort,
  type HeimwegRunde,
  type HeimwegStatistik,
  type Rueckblick,
  type Jahresprojekt,
  type Nachholen,
  type Startstand,
  type Lektion,
  type Projekt,
  type Quiz,
  type QuizErgebnis,
  type TestAufgabe,
  type TestStart,
  type Thema,
  type ThemaDetail,
} from './schemas'

/** Abfrage-Schlüssel für den Fortschritt (wird nach Änderungen neu geladen). */
const FORTSCHRITT_SCHLUESSEL = ['fortschritt'] as const

/**
 * Lädt alle Themen.
 *
 * @returns Abfrage-Zustand mit der Themenliste.
 */
export function useThemen(): UseQueryResult<Thema[]> {
  return useQuery({
    queryKey: ['themen'],
    queryFn: () => apiAnfrage('/api/themen/', themenSchema),
  })
}

/**
 * Lädt ein Thema mit Gliederung.
 *
 * @param slug - Kurzname des Themas aus der URL.
 * @returns Abfrage-Zustand mit dem Thema.
 */
export function useThema(slug: string): UseQueryResult<ThemaDetail> {
  return useQuery({
    queryKey: ['thema', slug],
    queryFn: () => apiAnfrage(`/api/themen/${encodeURIComponent(slug)}/`, themaDetailSchema),
  })
}

/**
 * Lädt eine Lektion mit Abschnitten und Quellen.
 *
 * Bei einer ungültigen ID (keine positive ganze Zahl) wird nichts angefragt.
 *
 * @param id - ID der Lektion.
 * @returns Abfrage-Zustand mit der Lektion.
 */
export function useLektion(id: number): UseQueryResult<Lektion> {
  return useQuery({
    queryKey: ['lektion', id],
    queryFn: () => apiAnfrage(`/api/lektionen/${String(id)}/`, lektionSchema),
    enabled: Number.isInteger(id) && id >= 1,
  })
}

/**
 * Lädt ein Quiz (ohne Lösung).
 *
 * @param id - ID des Quiz.
 * @returns Abfrage-Zustand mit dem Quiz.
 */
export function useQuiz(id: number): UseQueryResult<Quiz> {
  return useQuery({
    queryKey: ['quiz', id],
    queryFn: () => apiAnfrage(`/api/quizze/${String(id)}/`, quizSchema),
  })
}

/**
 * Lädt den Fortschritt des angemeldeten Nutzers.
 *
 * @returns Abfrage-Zustand mit allen Fortschritts-Einträgen.
 */
export function useFortschritt(): UseQueryResult<Fortschritt[]> {
  return useQuery({
    queryKey: FORTSCHRITT_SCHLUESSEL,
    queryFn: () => apiAnfrage('/api/fortschritt/', fortschrittListeSchema),
  })
}

/** Eine gewählte Antwort für die Quiz-Abgabe. */
export interface Auswahl {
  frage: number
  antwort: number
}

/**
 * Gibt ein Quiz ab. Das Backend wertet aus und speichert den Bestwert.
 *
 * @param quizId - ID des Quiz.
 * @returns Mutation, die die Auswertung liefert.
 */
export function useQuizAbgabe(quizId: number): UseMutationResult<QuizErgebnis, Error, Auswahl[]> {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (antworten: Auswahl[]) =>
      apiAnfrage(`/api/quizze/${String(quizId)}/abgabe/`, quizErgebnisSchema, {
        method: 'POST',
        body: { antworten },
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: FORTSCHRITT_SCHLUESSEL }),
  })
}

/**
 * Markiert einen Abschnitt als gelesen.
 *
 * @returns Mutation, die die ID des Abschnitts erwartet.
 */
export function useAbschnittGelesen(): UseMutationResult<Fortschritt, Error, number> {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (abschnittId: number) =>
      apiAnfrage(`/api/abschnitte/${String(abschnittId)}/gelesen/`, fortschrittSchema, {
        method: 'POST',
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: FORTSCHRITT_SCHLUESSEL }),
  })
}

/**
 * Lädt einen Test (ohne Lösung) mit Zeitlimit.
 *
 * @param id - ID des Tests.
 * @returns Abfrage-Zustand mit dem Test.
 */
export function useTest(id: number): UseQueryResult<TestAufgabe> {
  return useQuery({
    queryKey: ['test', id],
    queryFn: () => apiAnfrage(`/api/tests/${String(id)}/`, testSchema),
    enabled: Number.isInteger(id) && id >= 1,
  })
}

/**
 * Startet einen Testversuch. Der Server startet die Uhr und liefert die Restzeit;
 * ein bereits laufender Versuch wird fortgesetzt.
 *
 * @param testId - ID des Tests.
 * @returns Mutation, die Start und Restzeit liefert.
 */
export function useTestStart(testId: number): UseMutationResult<TestStart, Error, void> {
  return useMutation({
    mutationFn: () =>
      apiAnfrage(`/api/tests/${String(testId)}/start/`, testStartSchema, { method: 'POST' }),
  })
}

/**
 * Gibt einen Test ab. Das Backend prüft das Zeitlimit, wertet aus und speichert den Bestwert.
 *
 * @param testId - ID des Tests.
 * @returns Mutation, die die Auswertung liefert.
 */
export function useTestAbgabe(testId: number): UseMutationResult<QuizErgebnis, Error, Auswahl[]> {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (antworten: Auswahl[]) =>
      apiAnfrage(`/api/tests/${String(testId)}/abgabe/`, quizErgebnisSchema, {
        method: 'POST',
        body: { antworten },
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: FORTSCHRITT_SCHLUESSEL }),
  })
}

/**
 * Lädt eine Projektaufgabe mit Checkliste und Stand.
 *
 * @param id - ID der Projektaufgabe.
 * @returns Abfrage-Zustand mit der Projektaufgabe.
 */
export function useProjekt(id: number): UseQueryResult<Projekt> {
  return useQuery({
    queryKey: ['projekt', id],
    queryFn: () => apiAnfrage(`/api/projekte/${String(id)}/`, projektSchema),
    enabled: Number.isInteger(id) && id >= 1,
  })
}

/** Eingabe für {@link useProjektPunkt}: welcher Punkt abgehakt oder zurückgenommen wird. */
export interface PunktAenderung {
  punktId: number
  erledigt: boolean
}

/**
 * Hakt einen Punkt der Projekt-Checkliste ab oder nimmt den Haken zurück.
 *
 * Das Backend liefert den neuen Stand; er ersetzt die geladene Projektaufgabe.
 *
 * @param projektId - ID der Projektaufgabe.
 * @returns Mutation, die den neuen Stand liefert.
 */
export function useProjektPunkt(
  projektId: number,
): UseMutationResult<Projekt, Error, PunktAenderung> {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ punktId, erledigt }: PunktAenderung) =>
      apiAnfrage(`/api/projekte/${String(projektId)}/punkte/${String(punktId)}/`, projektSchema, {
        method: 'PUT',
        body: { erledigt },
      }),
    onSuccess: (projekt) => {
      queryClient.setQueryData(['projekt', projektId], projekt)
      return queryClient.invalidateQueries({ queryKey: FORTSCHRITT_SCHLUESSEL })
    },
  })
}

/**
 * Lädt das Dashboard (Statistik, Abzeichen, Meilensteine).
 *
 * Wird nach jeder Änderung des Fortschritts neu geladen, weil es denselben
 * Abfrage-Schlüssel-Anfang nutzt.
 *
 * @returns Abfrage-Zustand mit dem Dashboard.
 */
export function useDashboard(): UseQueryResult<Dashboard> {
  return useQuery({
    queryKey: [...FORTSCHRITT_SCHLUESSEL, 'dashboard'],
    queryFn: () => apiAnfrage('/api/dashboard/', dashboardSchema),
  })
}

/**
 * Lädt die Liste der liegengebliebenen Kapitel („Nachholen“).
 *
 * @returns Abfrage-Zustand mit Gesamtzahl und den ältesten Einträgen.
 */
export function useNachholen(): UseQueryResult<Nachholen> {
  return useQuery({
    queryKey: [...FORTSCHRITT_SCHLUESSEL, 'nachholen'],
    queryFn: () => apiAnfrage('/api/nachholen/', nachholenSchema),
  })
}

/**
 * Lädt das Jahresprojekt mit allen Bauteilen und dem Stand des Nutzers.
 *
 * @returns Abfrage-Zustand; bei 404 gibt es noch kein Jahresprojekt.
 */
export function useJahresprojekt(): UseQueryResult<Jahresprojekt> {
  return useQuery({
    queryKey: ['jahresprojekt'],
    queryFn: () => apiAnfrage('/api/jahresprojekt/', jahresprojektSchema),
    retry: false,
  })
}

/**
 * Schließt ein Bauteil des Jahresprojekts ab oder öffnet es wieder.
 *
 * @returns Mutation; Eingabe sind Bauteil-ID und gewünschter Zustand.
 */
export function useBauteilAbschluss(): UseMutationResult<
  Jahresprojekt,
  Error,
  { id: number; abgeschlossen: boolean }
> {
  const client = useQueryClient()
  return useMutation({
    mutationFn: ({ id, abgeschlossen }) =>
      apiAnfrage(`/api/jahresprojekt/bauteile/${String(id)}/abschluss/`, jahresprojektSchema, {
        method: 'PUT',
        body: { abgeschlossen },
      }),
    onSuccess: (daten) => {
      client.setQueryData(['jahresprojekt'], daten)
    },
  })
}

/**
 * Lädt die Übungsaufgaben eines Kapitels (ohne Lösung).
 *
 * @param abschnittId - ID des Kapitels.
 * @returns Abfrage-Zustand mit den Aufgaben.
 */
export function useAufgaben(abschnittId: number): UseQueryResult<Aufgabe[]> {
  return useQuery({
    queryKey: ['aufgaben', abschnittId],
    queryFn: () => apiAnfrage(`/api/abschnitte/${String(abschnittId)}/aufgaben/`, aufgabenSchema),
    retry: false,
  })
}

/**
 * Prüft die Antwort auf eine Aufgabe im Backend.
 *
 * @param aufgabeId - ID der Aufgabe.
 * @returns Mutation; Eingabe ist die Antwort (Form hängt vom Aufgabentyp ab).
 */
export function useAufgabePruefen(aufgabeId: number): UseMutationResult<AufgabenErgebnis> {
  return useMutation({
    mutationFn: (antwort: unknown) =>
      apiAnfrage(`/api/aufgaben/${String(aufgabeId)}/pruefen/`, aufgabenErgebnisSchema, {
        method: 'POST',
        body: { antwort },
      }),
  })
}

/**
 * Lädt die Rückblick-Fragen zum vorigen Kapitel.
 *
 * @param abschnittId - ID des Kapitels, das begonnen wird.
 * @returns Abfrage-Zustand mit Kapitel und Fragen.
 */
export function useRueckblick(abschnittId: number): UseQueryResult<Rueckblick> {
  return useQuery({
    queryKey: ['rueckblick', abschnittId],
    queryFn: () =>
      apiAnfrage(`/api/abschnitte/${String(abschnittId)}/rueckblick/`, rueckblickSchema),
    retry: false,
    staleTime: Infinity,
  })
}

/**
 * Gibt die Rückblick-Antworten ab (wird nicht gespeichert).
 *
 * @param abschnittId - ID des Kapitels, das begonnen wird.
 * @returns Mutation mit der Auswertung im Format der Quiz-Auswertung.
 */
export function useRueckblickAbgabe(
  abschnittId: number,
): UseMutationResult<QuizErgebnis, Error, Auswahl[]> {
  return useMutation({
    mutationFn: async (antworten: Auswahl[]) => {
      const ergebnis = await apiAnfrage(
        `/api/abschnitte/${String(abschnittId)}/rueckblick/`,
        rueckblickErgebnisSchema,
        { method: 'POST', body: { antworten } },
      )
      return { ...ergebnis, bestwert: ergebnis.punkte }
    },
  })
}

/**
 * Startet eine neue Runde des Heimweg-Quiz.
 *
 * @returns Mutation; bei 409 gibt es gerade nichts zu üben.
 */
export function useHeimwegStart(): UseMutationResult<HeimwegRunde, Error, void> {
  const client = useQueryClient()
  return useMutation({
    mutationFn: () =>
      apiAnfrage('/api/heimweg/runden/', heimwegRundeSchema, { method: 'POST', body: {} }),
    onSuccess: () => client.invalidateQueries({ queryKey: ['heimweg-statistik'] }),
  })
}

/**
 * Beantwortet eine Frage der Heimweg-Runde.
 *
 * @param rundeId - ID der Runde.
 * @returns Mutation mit Frage und gewählter Antwort.
 */
export function useHeimwegAntwort(
  rundeId: number,
): UseMutationResult<HeimwegAntwort, Error, Auswahl> {
  const client = useQueryClient()
  return useMutation({
    mutationFn: (auswahl: Auswahl) =>
      apiAnfrage(`/api/heimweg/runden/${String(rundeId)}/antwort/`, heimwegAntwortSchema, {
        method: 'POST',
        body: auswahl,
      }),
    onSuccess: () => client.invalidateQueries({ queryKey: ['heimweg-statistik'] }),
  })
}

/**
 * Lädt die Statistik des Heimweg-Quiz.
 *
 * @returns Abfrage-Zustand mit fälligen Karten und Themenstatistik.
 */
export function useHeimwegStatistik(): UseQueryResult<HeimwegStatistik> {
  return useQuery({
    queryKey: ['heimweg-statistik'],
    queryFn: () => apiAnfrage('/api/heimweg/statistik/', heimwegStatistikSchema),
  })
}

/** Eigene Texte einer Woche. */
export interface Wochentexte {
  lief_gut: string
  lief_schlecht: string
  eigener_satz: string
}

/**
 * Lädt die Wochenzusammenfassung.
 *
 * @param datum - Ein Datum (JJJJ-MM-TT) in der Woche; `null` für die aktuelle.
 * @returns Abfrage-Zustand mit Zahlen und Texten.
 */
export function useWochenzusammenfassung(
  datum: string | null,
): UseQueryResult<Wochenzusammenfassung> {
  return useQuery({
    queryKey: ['auswertung', 'woche', datum],
    queryFn: () =>
      apiAnfrage(
        datum === null
          ? '/api/auswertung/woche/'
          : `/api/auswertung/woche/?datum=${encodeURIComponent(datum)}`,
        wochenzusammenfassungSchema,
      ),
  })
}

/**
 * Speichert die eigenen Texte einer Woche.
 *
 * @param datum - Ein Datum in der Woche; `null` für die aktuelle.
 * @returns Mutation mit den Texten.
 */
export function useWochentexteSpeichern(
  datum: string | null,
): UseMutationResult<Wochenzusammenfassung, Error, Wochentexte> {
  const client = useQueryClient()
  return useMutation({
    mutationFn: (texte: Wochentexte) =>
      apiAnfrage(
        datum === null
          ? '/api/auswertung/woche/'
          : `/api/auswertung/woche/?datum=${encodeURIComponent(datum)}`,
        wochenzusammenfassungSchema,
        { method: 'PUT', body: texte },
      ),
    onSuccess: (daten) => {
      client.setQueryData(['auswertung', 'woche', datum], daten)
    },
  })
}

/**
 * Lädt die Datenbasis des Lernprotokolls.
 *
 * @param monat - Monat als `JJJJ-MM`.
 * @returns Abfrage-Zustand mit dem Protokoll.
 */
export function useLernprotokoll(monat: string): UseQueryResult<Lernprotokoll> {
  return useQuery({
    queryKey: ['auswertung', 'protokoll', monat],
    queryFn: () =>
      apiAnfrage(
        `/api/auswertung/protokoll/?monat=${encodeURIComponent(monat)}`,
        lernprotokollSchema,
      ),
  })
}

/**
 * Lädt den Stand für die Startseite.
 *
 * @returns Abfrage-Zustand mit aktueller Woche, nächstem und zuletzt erledigtem Kapitel.
 */
export function useStart(): UseQueryResult<Startstand> {
  return useQuery({
    queryKey: [...FORTSCHRITT_SCHLUESSEL, 'start'],
    queryFn: () => apiAnfrage('/api/start/', startSchema),
  })
}
