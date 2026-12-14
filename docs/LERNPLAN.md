# Lernplan (Grundlage für alle Lerninhalte)

> Stand: Neuplanung 2027 (12.12.2026). Details und Begründungen: `docs/NEUPLANUNG_2027.md`. Frühere Fassung: siehe Git-Verlauf.

## Ziel
Die App ist der **Übungsplatz zum 12-monatigen Qualifizierungsplan** (Backend-Entwicklung mit PHP und Laravel, Start 01.04.2027). Die Firmenvideos liefern die Theorie, die App lässt üben, wiederholen und am eigenen Jahresprojekt anwenden. Der Lernende ist die einzige Zielperson.

**Leitlinie:** Verstehen vor Tempo. PHP wird über die Unterschiede zu Python gelehrt.

## Ausgangsstand
- Python, Django und DRF: gut. DevSecOps-Weiterbildung (5 Monate): abgeschlossen.
- PHP und Laravel: neu. Von Grund auf lehren, Python-Vergleich als Brücke („In Python ist …, in PHP …“).

## Nutzung
1 bis 2 Stunden pro Tag in der Arbeitszeit nach den Videos, abends optional.

## Aufbau
- **Woche = Modul** mit Startmaske (Thema, Ziel, Sinn und Zweck, Zeit, Quellen).
- Darin **4 bis 5 Kapitel** à 20 bis 30 Minuten mit steigender Schwierigkeit.
- **Freitag = Projekttag** und Wochenauswertung. Am Phasenende: Abschlusswoche mit Review und großem Projekttag.
- Tests (max. 30 Minuten) nach jedem Themenfeld bleiben.
- **Voraussetzungsregel:** Jeder Projektschritt und jeder Meilenstein nutzt nur, was vorher gelernt wurde.

## Ablauf eines Kapitels
1. Rückblick (kurze Fragen zum vorigen Kapitel)
2. Lernkarten (eine Karte pro Bildschirm, Python-Brücke)
3. Anwenden (Ausgabe vorhersagen, Code-Puzzle, Fehler finden, Begriff finden)
4. Beweisen (kurzes Quiz)

Dazu das **Heimweg-Quiz** (Leitner-Karteikasten, 5 Fächer: 1, 3, 7, 14, 30 Tage).

## Die sechs Stufen (= Phasen des Qualifizierungsplans)

| Stufe | Monate | Thema | Bauteil im Jahresprojekt |
|---|---|---|---|
| 1 | 1–2 | PHP 8, Typisierung, OOP, Composer, Laravel-Struktur, Routing, Controller, Middleware, DI, Konfiguration | Skript bewertet Trainingswerte, Datei einlesen und Kennzahlen, erste Laravel-Endpunkte als JSON |
| 2 | 3–4 | Eloquent, Query Builder, Migrationen, Beziehungen, Transaktionen, Validierung, API Resources, Fehlerbehandlung, OpenAPI | Datenbank, TCX-Import, OpenAPI, erste Tests |
| 3 | 5–6 | Auth, Policies und Gates, Events, Queues, Cache, Scheduler, Tests | Login, Rollen, Queue, Wochenbericht per Scheduler |
| 4 | 7–8 | Teststrategie, Debugging, Profiling, Query-Optimierung, Logging, Monitoring, CI/CD, Deployment | Testsuite, Performance, CI, Deployment |
| 5 | 9–10 | Bestehende Funktionen analysieren und umbauen (Yii2 zu Laravel) | Funktion umbauen, ohne die API zu brechen |
| 6 | 11–12 | Abschlussprojekt mit Präsentation | Zusatz-Feature, Datenschutz-Check |

Vor dem Bau einer Stufe wird ihr Wochenplan als `docs/WOCHENPLAN_STUFE_<n>.md` übernommen und mit dem Lernenden abgestimmt. Die Videos folgen der Reihenfolge des Plans (Annahme, im Januar beim Betreuergespräch abgleichen).

## Jahresprojekt
Team-Belastungsanalyse (Laravel-API) im eigenen Repo. Backend baut der Lernende selbst, Frontend die KI. Die App beschreibt das Projekt nur (Steckbriefe, Bauteile, Fortschritt) und enthält keinen Laravel-Code des Projekts. Bauteile sind lesbar, aber erst nach Erfüllung der Voraussetzung bearbeitbar.

## Security-Faden
Vertiefen statt wiederholen, kein Hacken lernen. Pro Einheit: Einführungsvideo (3 bis 5 Minuten, ein Thema), Erkennen üben, Fehlersuche, Abwehren im eigenen Projekt. Quellen: OWASP Top 10:2025, OWASP Top 10 für LLM-Anwendungen 2025, BSI, PHP- und Laravel-Doku. Echte Fälle nur mit Beleg.

## DevSecOps sowie Planung und Organisation
Eher theoretisch, mit vielen Grafiken. Praktisch nur, wo das Jahresprojekt es braucht (CI und Deployment in Stufe 4). Organisation je Stufe: Git-Workflow und Kanban, User Stories, Sprints, Releases, Code-Reviews, Projektplanung.

## Zusatzkurs Agentic Development (Januar bis März 2027)
KI steuern: Kontext und Regeln, Aufgaben zerlegen, Feedback-Schleife mit Linter und Tests, Sicherheit und Grenzen.

## Pausiert
Englisch, AI Engineering, Django- und Backend-Wiederholung, Django-Laravel-Vergleich. Die Inhalte bleiben im Repo, werden aber nicht angezeigt oder weitergebaut. Die bisherigen Phasen 3 bis 7 des Laravel-Curriculums (`docs/CURRICULUM_LARAVEL.md`) bleiben als Material, bis sie in die Stufen eingearbeitet sind.

## Zeitplan
- Mitte Februar 2027: Stufe 1 komplett durchspielbar.
- März 2027: Puffer für Korrekturen.
- 01.04.2027: Lernstart.
- Danach jede Stufe mindestens einen Monat im Voraus fertig.

## Regeln für Inhalte
Siehe CLAUDE.md, Abschnitt 5 (Quellen, Stil). Bei Widerspruch gilt `docs/NEUPLANUNG_2027.md`: keine XP, Level oder Serien, kein Offline-Modus, kein automatisches Kürzen.
