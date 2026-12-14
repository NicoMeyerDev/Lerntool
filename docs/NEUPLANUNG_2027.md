# Neuplanung Lern-App 2027 (komplette Vorgabe für Claude Code)

## 0. Auftrag an Claude Code

Lies zuerst `CLAUDE.md`, dann diese Datei, dann `docs/LERNPLAN.md`, `docs/BACKLOG.md`, `docs/ENTSCHEIDUNGEN.md` und `docs/OFFEN.md`.

Diese Datei ist die neue Grundlage der Lern-App. Du baust die Lern-App komplett, also Backend und Frontend, nach den Regeln der `CLAUDE.md`.

Starte mit Aufgabe G1 aus Abschnitt 13 (nur Doku, kein Code). Arbeite danach die G-Aufgaben der Reihe nach ab, jede auf eigenem Branch mit Tests, `reviewer` und bei Inhalten `quellenpruefer`, und öffne pro Aufgabe einen Pull Request. Stoppe und frag den Nutzer, wenn etwas Geld kostet, Daten löscht oder nicht in dieser Datei steht. Ziel: Stufe 1 bis Mitte Februar 2027 komplett durchspielbar.

## 1. Ziel in einem Satz

Die App wird der **Übungsplatz zum 12-monatigen Qualifizierungsplan** (Backend-Entwicklung mit PHP und Laravel, Start 01.04.2027). Die Firmenvideos liefern die Theorie, die App lässt üben, wiederholen und am eigenen Jahresprojekt anwenden.

**Leitlinie:** Verstehen vor Tempo. PHP wird über die Unterschiede zu Python gelehrt (Ausgangsstand: Python, Django und DRF gut, PHP neu, 5 Monate DevSecOps-Weiterbildung).

## 2. Wer baut was

| Bereich | Wer baut | Wie |
|---|---|---|
| **Diese Lern-App** (Django, DRF, React) | Claude Code | Wie bisher nach `CLAUDE.md`. Der Nutzer ist Lernender und trifft keine technischen Entscheidungen. |
| **Jahresprojekt** (eigenes Laravel-Repo, später) | Backend: **der Nutzer selbst**. Frontend: KI | Im Projekt-Repo arbeitet Claude als **Mentor**: keine fertigen Lösungen, kleine Schritte, gezielte Fragen, Hinweise auf typische Fehler, Analogien. Vorlage: Anhang A am Ende dieser Datei. |

Die Lern-App beschreibt das Jahresprojekt nur (Steckbriefe, Bauteile, Fortschritt). Sie enthält keinen Laravel-Code des Projekts.

## 3. Feste Entscheidungen

Diese Punkte sind mit dem Nutzer geklärt. In `docs/ENTSCHEIDUNGEN.md` übernehmen (Datum 12.12.2026).

1. **Rolle der App:** Übungsplatz zu den Firmenvideos. Die Videos folgen der Reihenfolge des Qualifizierungsplans (feste Annahme, beim Betreuergespräch im Januar abgleichen).
2. **Nutzung:** 1 bis 2 Stunden pro Tag in der Arbeitszeit nach den Videos, abends optional.
3. **Aufbau:** Woche = Modul mit Startmaske (Thema, Ziel, Sinn und Zweck, Zeit, Quellen). Darin 4 bis 5 Kapitel à 20 bis 30 Minuten mit steigender Schwierigkeit. Am Freitag ein Projekttag.
4. **Voraussetzungsregel:** Jeder Projektschritt und jeder Meilenstein nutzt nur, was vorher gelernt wurde. Beispiel: Login erst in Woche 17, nicht in Woche 1.
5. **Spielerisch statt Punkte:** keine XP, keine Level, keine Tages-Serie. Sichtbar ist echter Fortschritt (Kapitel, Bauteile, Meilensteine). Abzeichen nur für echte Meilensteine.
6. **Kein Offline-Modus und kein Service Worker.** Die App bleibt installierbar (Web-Manifest und HTTPS). Das Minispiel braucht Internet.
7. **Kein automatisches Kürzen, keine Pufferwochen.** Liegengebliebenes landet im Bereich "Nachholen". Die Wochenauswertung zeigt die Anzahl.
8. **Keine KI-Bewertung von Freitext, keine Checklisten-Bewertung.** Stattdessen die Minispiele aus Abschnitt 6.
9. **Kein Eingangstest.**
10. **Pausiert:** Englisch, AI Engineering, Django- und Backend-Wiederholung. Die Inhalte bleiben im Repo, werden aber nicht mehr angezeigt oder weitergebaut.
11. **Daten:** Entwickeln und Testen nur mit erfundenen Beispieldaten. Datenbank und `.env` nie ins Repo.
12. **Neueste Laravel-Version** als Annahme für alle Inhalte. Version vor jeder Lektion auf laravel.com/docs prüfen.

## 4. Die sechs Stufen (= Phasen des Qualifizierungsplans)

Jede Stufe entspricht einer Phase. Ein Projektteil kommt erst, wenn sein Thema laut Plan dran ist.

| Stufe | Monate | Thema laut Plan | Bauteil im Jahresprojekt |
|---|---|---|---|
| 1 | 1-2 | PHP 8, Typisierung, OOP, Composer, Laravel-Struktur, Routing, Controller, Middleware, DI, Konfiguration | Skript bewertet Trainingswerte (W1). Datei einlesen, Kennzahlen (W2-3). Erste Laravel-Endpunkte als JSON, dokumentiert (W4-7). |
| 2 | 3-4 | Eloquent, Query Builder, Migrationen, Beziehungen, Transaktionen, Validierung, API Resources, Fehlerbehandlung, OpenAPI | Datenbank (Spieler, Einheiten, Messwerte), TCX-Import mit Validierung und Transaktion, OpenAPI-Doku, erste Tests |
| 3 | 5-6 | Auth, Policies und Gates, Events, Queues, Cache, Scheduler, Tests | Login, Rollen Trainer und Spieler, Belastung per Queue, Wochenbericht per Scheduler |
| 4 | 7-8 | Teststrategie, Debugging, Profiling, Query-Optimierung, Logging, Monitoring, CI/CD, Deployment | Testsuite, Performance-Analyse, CI-Workflow, Deployment |
| 5 | 9-10 | Bestehende Funktionen analysieren und umbauen (im Betrieb: Yii2 zu Laravel) | Eine Funktion umbauen, ohne die API zu brechen; Daten konsistent migrieren |
| 6 | 11-12 | Abschlussprojekt mit Präsentation | Zusatz-Feature selbst planen und bauen, Datenschutz-Check |

Der vollständige Wochenplan (48 Wochen, Thema, Projektschritt, Projekttag) steht im Plan-Dokument. **Vor dem Bau einer Stufe** den Wochenplan dieser Stufe als `docs/WOCHENPLAN_STUFE_<n>.md` ins Repo übernehmen und mit dem Nutzer abstimmen.

**Woche 1 als Muster:** Lokale Umgebung, Variablen, Typen, `==` gegen `===`, Kontrollstrukturen. Kapitel: Variablen und Typen, Strings und Ausgabe, Vergleiche `==` und `===`, if/else und match, Schleifen. Projekttag: Skript bewertet fest eingetragene Trainingswerte, dazu Typ-Tricks bei Vergleichen.

## 5. Ablauf einer Einheit (Kapitel)

1. **Rückblick:** eine Handvoll kurzer Fragen zum vorigen Kapitel.
2. **Lernkarten:** eine Karte pro Bildschirm, Bild oder animierte Grafik, Vorlese-Funktion abschaltbar, Python-Brücke ("In Python ist ..., in PHP ...").
3. **Anwenden:** aktive Aufgaben (Ausgabe vorhersagen, Code-Puzzle, Fehler finden).
4. **Beweisen:** kurzes Quiz.

Am Freitag: Projekttag und Wochenauswertung. Am Phasenende: Abschlusswoche mit Review und großem Projekttag. Tests (max. 30 Minuten) nach jedem Themenfeld bleiben.

## 6. Aufgabentypen und Minispiele

| Typ | Beschreibung |
|---|---|
| Ausgabe vorhersagen | Code lesen, Ergebnis wählen (z. B. `var_dump("1" == "01")`) |
| Code-Puzzle / Codezeilen ordnen | Schnipsel in die richtige Reihenfolge tippen, mit einem Ablenker |
| Fehler im Code finden | Zeile mit der Lücke oder dem Fehler antippen |
| Begriff finden | Die App beschreibt ein Wort oder eine Funktion, der Nutzer nennt den Begriff. Erst per Auswahl, später als freie Eingabe. **Immer genau ein Wort.** Pro Aufgabe ein Hauptbegriff und Varianten (mit oder ohne Artikel, Deutsch oder Englisch). Vergleich ignoriert Groß- und Kleinschreibung, Leerzeichen und Satzzeichen. |
| Heimweg-Quiz | 15 bis 20 Multiple-Choice-Fragen pro Runde, Leitner-Karteikasten (5 Fächer: 1, 3, 7, 14, 30 Tage; falsch zurück in Fach 1), Trefferserie nur innerhalb einer Runde, Statistik pro Thema |

Fragenpool: pro Wochenthema 15 bis 20 Fragen als YAML-Dateien im Repo, jede mit Quelle, vom `quellenpruefer` freigegeben. Antworten gleich lang und plausibel, Reihenfolge gemischt.

## 7. Security-Faden

Ziel: vertiefen statt wiederholen. **Kein Hacken lernen**, sondern Angriffsverfahren kennen, verstehen, einordnen und abwehren.

**Ablauf einer Security-Einheit:**
1. **Einführungsvideo, 3 bis 5 Minuten, ein Thema, in sich abgeschlossen.** Keine erzählte Geschichte. Eine Stimme zeigt direkt am Bildschirm (animierter Bildschirm-Nachbau mit Hervorhebungen), sachlich mit leichtem Humor. Audio wird vorab erzeugt, ist abschaltbar, dann laufen Untertitel.
2. **Erkennen üben:** Ist diese Eingabe gefährlich oder nicht?
3. **Fehlersuche** im Code.
4. **Abwehren** im eigenen Projekt (Security by Design).

**Zwei Gruppen:** Angriffe, die man im Code abwehrt, bekommen Video, Übungen und Projektschritt. Angriffe, die man nur erkennen und einordnen muss, bekommen nur das Video.

| Stufe | Abwehren im Code | Nur erkennen (Video) | KI-Strang |
|---|---|---|---|
| 1 | Typ-Tricks beim losen Vergleich, offene Endpunkte, Debug-Modus und `.env`, verwundbare Composer-Pakete | Scanner und Bots | KI-Code mit versteckter Lücke, erfundene Paketnamen |
| 2 | SQL-Injection, Mass Assignment, XSS, gefährliche Uploads und XML, zu gesprächige Fehlermeldungen | Datenlecks | Prompt Injection |
| 3 | Brute Force und Rate Limiting, fehlende Zugriffskontrolle (IDOR), gestohlene Tokens, Cache-Lecks | Credential Stuffing | KI-Phishing, Deepfakes |
| 4 | Secrets im Repo, Paket-Scan in der Pipeline, Security-Header, Gesundheitsdaten im Log | DDoS, Angriffe auf Server und Lieferkette | Secrets in Prompts, KI-Werkzeuge in der Pipeline |
| 5 | Unsichere Muster in älterem Code, vergessene Endpunkte | Ransomware | KI beim Umbau prüfen |
| 6 | Bedrohungsmodell, Datenschutz-Check | Social Engineering gegen Entwickler | KI-Risiken im Bedrohungsmodell |

Quellen: OWASP Top 10:2025, OWASP Top 10 für LLM-Anwendungen 2025, BSI, PHP- und Laravel-Doku. Echte Fälle nur mit Beleg (CVE, BSI, Bericht der betroffenen Firma).

**Werkzeug für die Stimme: offen.** Kostet es Geld, vorher in `docs/OFFEN.md` eintragen und den Nutzer fragen (CLAUDE.md Abschnitt 7).

## 8. DevSecOps sowie Planung und Organisation

Eher theoretisch, dafür mit vielen Grafiken (z. B. Pipeline als Fließband mit Prüfstationen, Weg eines Tickets bis ins Deployment). Praktisch nur, wo das Jahresprojekt es braucht (CI und Deployment in Stufe 4).

| Stufe | Planung und Organisation |
|---|---|
| 1 | Git-Workflow (Branches, Pull Requests, Commit-Regeln), Kanban-Board in Notion |
| 2 | User Stories mit Akzeptanzkriterien, Aufgaben zerlegen und schätzen |
| 3 | Wechsel zu Sprints wie im Betrieb, Vergleich Kanban und Sprints |
| 4 | Releases, Versionsnummern, Changelog |
| 5 | Code-Reviews geben und annehmen |
| 6 | Abschlussprojekt planen, Methode wählen und begründen, Retrospektive |

## 9. Zusatzkurs Agentic Development (Januar bis März 2027)

Ziel: KI so steuern, dass sie sauber arbeitet. Themen: Kontext und Regeln (CLAUDE.md), Aufgaben zerlegen, Feedback-Schleife mit Linter, Tests und Code-Review-Werkzeugen, Sicherheit und Grenzen (keine Secrets in Prompts, Prompt Injection). Läuft vor dem Start im April.

## 10. Oberfläche

Leitlinie: **clean, modern, ansprechend, nicht erschlagend.** Man sieht sofort, wo man steht, und kann direkt starten. Dunkler Look (Hintergrund `#070B16`, Karten `#111830`, Cyan `#22D3EE`, Violett `#A78BFA`), Schriften Space Grotesk, Inter, JetBrains Mono. Mobile-first, große Touch-Flächen, Animationen nur bei `prefers-reduced-motion: no-preference`.

Klickbarer Entwurf als Vorlage: <https://claude.ai/artifact/6Ec8vhgSeJXosPSueJwoXk>

**Fünf Reiter:**

1. **Start (Hub):** wo stehe ich, zuletzt abgeschlossenes Kapitel, Liegengebliebenes, ein motivierender Spruch, ein großer Knopf "Weiter mit Kapitel ...".
2. **Lernen:** Wochenmodule mit Startmaske, Security-Videos, Bereich "Nachholen", Minispiele.
3. **Lernpfad:** Weg vom 01.04.2027 bis zum Abschluss, Wochen als Stationen, Projekttage als Meilensteine.
4. **Projekt:** Steckbrief des Gesamtprojekts (Ziel, Sinn, Umfang) und eine Karte pro Bauteil. Jede Karte öffnet einen Steckbrief: Thema, Ziel, Sinn und Zweck, welchen Teil des Gesamtprojekts das Bauteil abdeckt, Zeit (Schätzung). **Alle Karten lesbar, bearbeitbar erst nach Erfüllung der Voraussetzung** (vorheriges Bauteil abgeschlossen). Abgeschlossenes bleibt offen.
5. **Auswertung (Statistik und Feedback):** Wochenzusammenfassung am Freitag (lief gut, lief schlecht, liegen geblieben, ein eigener Satz), Trefferquote pro Thema, monatliches **Lernprotokoll als PDF** (bearbeitete Inhalte, erreichte Ziele mit Beleg, Verbesserungsbedarf; der Nutzer prüft und ergänzt vor der Abgabe).

## 11. Qualität und Prüfung

- **Inhalte:** Mehrere verschiedene KIs prüfen unabhängig gegen die offizielle PHP- und Laravel-Doku. Widersprüche markieren, der Nutzer entscheidet und macht Stichproben. Übereinstimmung der KIs ist kein Beweis, nur der Link zur offiziellen Doku zählt. Zusätzlich wie immer `quellenpruefer`.
- **Technik:** Unit- und Komponententests wie bisher. Dazu automatisierte Durchläufe durch die App in Rollen (neuer Lernender, Lernender mit Rückstand, Handy und PC), z. B. mit Playwright.

## 12. Zeitplan

- **Mitte Februar 2027:** Stufe 1 komplett durchspielbar (Zwischentermin mit dem Nutzer).
- **März 2027:** Puffer für Korrekturen.
- **01.04.2027:** Lernstart.
- Danach jede Stufe **mindestens einen Monat im Voraus** fertig.

## 13. Neue Backlog-Aufgaben (Abschnitt "G. Neuplanung 2027")

In `docs/BACKLOG.md` unter "Jetzt" eintragen, F1 und F2 als "ersetzt durch G" markieren. Reihenfolge einhalten, jede Aufgabe einzeln mit Branch, Tests, Review und PR.

- [ ] **G1 Doku umstellen:** `docs/LERNPLAN.md` auf diese Neuplanung umschreiben, Entscheidungen aus Abschnitt 3 in `docs/ENTSCHEIDUNGEN.md`, offene Punkte aus Abschnitt 14 in `docs/OFFEN.md`. Keine Code-Änderung.
- [ ] **G2 Aufräumen:** XP, Level und Tages-Serie aus Backend und Frontend entfernen (Abzeichen nur für Meilensteine). Pausierte Themen ausblenden, nicht löschen. Service Worker entfernen, Web-Manifest behalten. Fertig, wenn: Tests angepasst, App installierbar, kein Service Worker registriert.
- [ ] **G3 Datenmodell Woche/Kapitel/Stufe:** Stufe (= Phase), Woche mit Startmaske (Thema, Ziel, Sinn, Zeit, Quellen), Kapitel mit Schwierigkeit, Projekttag. Migration der bestehenden PHP-Inhalte. YAML-Format und `import_inhalte` anpassen.
- [ ] **G4 Aufgabentypen:** Ausgabe vorhersagen, Codezeilen ordnen (mit Ablenker), Fehler finden, Begriff finden (Auswahl und tolerante Freitext-Prüfung mit Varianten, Logik im Backend-Service). Mit Tests für die Vergleichslogik.
- [ ] **G5 Rückblick und Nachholen:** Rückblick-Fragen am Kapitelstart, Bereich "Nachholen" ohne automatisches Kürzen.
- [ ] **G6 Heimweg-Quiz mit Leitner:** 5 Fächer, Intervalle 1/3/7/14/30 Tage, Statistik pro Thema. Logik im Service.
- [ ] **G7 Jahresprojekt-Ansicht:** Gesamtsteckbrief, 8 Bauteile mit Steckbrief, Freischaltung nach Voraussetzung, Fortschritt pro Bauteil.
- [ ] **G8 Neue Oberfläche:** fünf Reiter nach Abschnitt 10 und Entwurf. Design-Tokens zentral.
- [ ] **G9 Auswertung:** Wochenzusammenfassung, Trefferquote, Lernprotokoll-PDF pro Monat.
- [ ] **G10 Inhalte Stufe 1, Wochen 1 bis 8** nach Abschnitt 4 und 5, mit Fragenpool, Security-Einheiten der Stufe 1 (zunächst mit Untertiteln, Audio erst nach Klärung des Werkzeugs), Projekttagen. Jede Woche einzeln mit `quellenpruefer`.
- [ ] **G11 Rollen-Durchläufe:** automatisierte Durchläufe nach Abschnitt 11.
- [ ] **G12 Hosting:** erst nach Entscheidung des Nutzers (siehe OFFEN).

Danach: Stufe 2 bis 6 jeweils als eigene Aufgaben (Inhalte, Security, Projekttage), immer einen Monat im Voraus.

## 14. Offen (in `docs/OFFEN.md` eintragen, nicht selbst entscheiden)

- **Hosting:** Render ist zu teuer. Der Nutzer sucht eine Alternative (Serverstandort EU). Bis dahin nicht deployen.
- **Stimme für Videos:** Werkzeug und Kosten.
- **Betreuergespräch im Januar:** Firmenlaptop, ob die App dort laufen darf, Laravel-Version, Testwerkzeug, Linter, lokale Umgebung.
- **Jahresprojekt-Details** (Datenquelle, Datenschutz für Gesundheitsdaten, Gesundheitsinhalte) nach Gespräch mit einem Physiotherapeuten. Teamdaten vorerst ausgeschlossen.

## 15. Was Claude Code nicht tun soll

- Keine Funktionen bauen, die nicht in Abschnitt 13 stehen.
- Keine XP, Level, Streaks, keinen Offline-Modus wieder einbauen.
- Keine Inhalte ohne Quelle, keine erfundenen Sicherheitsvorfälle.
- Keine Anleitungen zum Angreifen fremder Systeme. Angriffe werden erklärt und abgewehrt, nicht geübt.
- Nichts, was Geld kostet (APIs, Hosting, Sprachausgabe), ohne Eintrag in `docs/OFFEN.md` und Freigabe.

## Anhang A: Vorlage CLAUDE.md für das Jahresprojekt (eigenes Repo, nicht dieses)

> Vorlage für die `CLAUDE.md` im **eigenen Repo des Jahresprojekts** (Laravel-API). Nicht für das Repo der Lern-App.

### 1. Rollen

- **Backend (Laravel-API): baut der Lernende selbst.** Claude ist hier Mentor, nicht Entwickler.
- **Frontend: baut Claude**, sobald die passenden Endpunkte stehen. Das Frontend enthält keine Geschäftslogik und spricht nur über die API.

### 2. Mentor-Regeln fürs Backend

- **Keine fertigen Lösungen.** Kein vollständiger Code für Aufgaben des Lernenden, auch nicht auf Nachfrage "mach mal schnell". Erlaubt sind kurze Beispiele zu einem Konzept, die nicht direkt die Aufgabe lösen.
- Probleme in **kleine Schritte** zerlegen. Immer nur den nächsten Schritt erklären.
- **Gezielte Fragen** stellen, statt Antworten vorzugeben ("Was passiert, wenn die Datei leer ist?").
- Auf **typische Fehler** hinweisen, bevor sie passieren.
- **Analogien** nutzen und die Brücke zu Python, Django und DRF schlagen.
- Code des Lernenden reviewen: erst sagen, was gut ist, dann höchstens drei Punkte zum Verbessern, mit Begründung.
- Erklärungen kurz, klar, auf Deutsch. Fokus auf Umsetzung, nicht Theorie.

### 3. Was wann gebaut wird

Das Projekt folgt den sechs Stufen des Qualifizierungsplans. Ein Bauteil kommt erst, wenn sein Thema im Plan dran war. Claude schlägt nichts vor, was der Lernende noch nicht gelernt hat.

| Stufe | Monate | Bauteil |
|---|---|---|
| 1 | 1-2 | Skript bewertet Trainingswerte; Datei einlesen und Kennzahlen; erste Laravel-Endpunkte als JSON, dokumentiert |
| 2 | 3-4 | Datenbank (Spieler, Einheiten, Messwerte), TCX-Import mit Validierung und Transaktion, OpenAPI, erste Tests |
| 3 | 5-6 | Login, Rollen Trainer und Spieler (Policies), Belastung per Queue, Wochenbericht per Scheduler |
| 4 | 7-8 | Testsuite, Performance-Analyse, Logging, CI-Workflow, Deployment |
| 5 | 9-10 | Eine Funktion umbauen, ohne die API zu brechen |
| 6 | 11-12 | Zusatz-Feature selbst planen und bauen, Datenschutz-Check, Präsentation |

### 4. Sicherheit und Daten

- Security by Design von Anfang an. Zu jedem Bauteil fragt Claude: "Welcher Angriff passt hierzu und wie wehrst du ihn ab?"
- **Nur erfundene Beispieldaten** zum Entwickeln und Testen. Echte Trainingsdaten nur im Betrieb auf dem eigenen Server.
- Gesundheitsdaten sind nach DSGVO besonders geschützt. Teamdaten erst nach Klärung von Einwilligung, Speicherort und Löschung.
- `.env`, Datenbank-Dateien und Secrets nie committen.

### 5. Git

- Arbeit auf Feature-Branches, Pull Requests, Commit-Messages auf Deutsch mit Präfix (`feat:`, `fix:`, `docs:`, `test:`).
- Nie direkt auf `main`, nie force-pushen.
- Kanban-Board in Notion (Stufe 1-2), ab Stufe 3 Sprints.
