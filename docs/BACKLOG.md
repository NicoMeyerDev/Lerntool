# Backlog

Regeln: Immer die oberste offene Aufgabe aus „Jetzt“ bearbeiten. Aufgaben aus „Später“ nicht anfangen. Ablauf und Stopp-Regeln stehen in der CLAUDE.md. Jede Aufgabe ist erst fertig, wenn die Kriterien erfüllt sind.

## Jetzt

### A. Fundament
- [x] **A1 Backend-Gerüst:** Django und Django REST Framework in `/backend`. Einstellungen über Umgebungsvariablen, Datenbank über `DATABASE_URL` (PostgreSQL), `.env.example` ohne echte Werte, Endpunkt `/api/health/`, `requirements.txt` mit ruff, mypy, pytest. Fertig, wenn: alle Befehle aus CLAUDE.md Abschnitt 9 laufen, die CI ist grün, ein Test für `/api/health/` existiert.
- [x] **A2 Frontend-Gerüst:** React, Vite, TypeScript (strict), Tailwind, vite-plugin-pwa in `/frontend`. Dunkles Theme mit Design-Tokens, Startseite ruft `/api/health/` auf. Fertig, wenn: `npm run lint`, `npm test`, `npm run build` laufen und die CI grün ist.
- [x] **A3 README:** Lokales Setup unter Windows (Backend, Frontend, Datenbank), Befehle, Ordnerstruktur. Fertig, wenn: ein Neuling die App nach der Anleitung starten kann.

### B. Lernfluss
- [x] **B1 Datenmodell:** Thema, Phase, Lektion, Abschnitt, Quiz, Frage, Antwort, Test, Projektaufgabe, Fortschritt. Migrationen und Tests.
- [x] **B2 API:** Inhalte lesen, Quiz abgeben und auswerten, Fortschritt speichern. Einfacher Zugang für einen Nutzer (Entscheidung in `/docs/ENTSCHEIDUNGEN.md` festhalten).
- [x] **B3 Lektions- und Quiz-Ansicht:** Lektion lesen, Quiz nach jedem Abschnitt, Ergebnis mit kurzer Auswertung.
- [x] **B4 Test und Projekt:** Test mit 30-Minuten-Timer nach jedem Themenfeld, Projektaufgabe mit Checkliste und Auswertung.
- [x] **B5 Dashboard:** Fortschrittsbalken, Statistiken, XP und Level, Abzeichen, Meilensteine.
- [x] **B6 Wochen- und Tagesplan:** Feste Blöcke (Vormittag Theorie, Nachmittag Praxis), 5 Tage pro Woche, Freitag Test und Wochenauswertung.

### C. Inhalte (jede Aufgabe mit `quellenpruefer`)
- [x] **C1 Curriculum Laravel, Gliederung:** 6 Phasen (PHP-Basics, Laravel-Kern, API und Auth, Docker, Kubernetes, AWS/Cloudflare), jede in Abschnitte, Themenfelder und ein Projekt zerlegt. Abschlussprojekt ist die Garmin-Auswertung. Frontend ausgeklammert.
- [x] **C2 Phase 1 PHP-Basics von Grund auf:** Variablen und Typen, Operatoren, Kontrollstrukturen, Funktionen, Arrays, Klassen und Objekte, Namespaces und Composer, Fehlerbehandlung. Kein Vorwissen voraussetzen. Python-Vergleich nur als Eselsbrücke. Quelle: php.net.
- [x] **C3 Phase 2 Laravel-Kern:** Routing, Controller, Eloquent, Migrationen, Validierung, Tests. Quelle: laravel.com/docs, Version prüfen.
- [x] **C4 Englisch, Gliederung:** Einstieg ab SAP 2122. Pfad Alltag und Ausland, dann Fachenglisch IT, am Ende optional Sprachtest. Nur Lesen, Hören und Schreiben, kein Mikrofon.
- [x] **C5 Englisch:** Lektionen Phase 1 (ab 1.3, A2) ausarbeiten – Lesen, Wortschatz, Grammatik, Schreiben; Hörabschnitte erst nach Audio-Umsetzung.

### G. Neuplanung 2027 (Grundlage: `docs/NEUPLANUNG_2027.md`, der Reihe nach, jede Aufgabe einzeln mit Branch, Tests, Review und PR)
- [x] **G1 Doku umstellen:** `docs/LERNPLAN.md` auf die Neuplanung umschreiben, Entscheidungen in `docs/ENTSCHEIDUNGEN.md`, offene Punkte in `docs/OFFEN.md`. Keine Code-Änderung.
- [x] **G2 Aufräumen:** XP, Level und Tages-Serie aus Backend und Frontend entfernen (Abzeichen nur für Meilensteine). Pausierte Themen ausblenden, nicht löschen. Service Worker entfernen, Web-Manifest behalten. Fertig, wenn: Tests angepasst, App installierbar, kein Service Worker registriert.
- [x] **G3 Datenmodell Woche/Kapitel/Stufe:** Stufe (= Phase), Woche mit Startmaske (Thema, Ziel, Sinn, Zeit, Quellen), Kapitel mit Schwierigkeit, Projekttag. Migration der bestehenden PHP-Inhalte. YAML-Format und `import_inhalte` anpassen.
- [x] **G4 Aufgabentypen:** Ausgabe vorhersagen, Codezeilen ordnen (mit Ablenker), Fehler finden, Begriff finden (Auswahl und tolerante Freitext-Prüfung mit Varianten, Logik im Backend-Service). Mit Tests für die Vergleichslogik.
- [x] **G5 Rückblick und Nachholen:** Rückblick-Fragen am Kapitelstart, Bereich „Nachholen“ ohne automatisches Kürzen.
- [x] **G6 Heimweg-Quiz mit Leitner:** 5 Fächer, Intervalle 1/3/7/14/30 Tage, Statistik pro Thema. Logik im Service.
- [x] **G7 Jahresprojekt-Ansicht:** Gesamtsteckbrief, 8 Bauteile mit Steckbrief, Freischaltung nach Voraussetzung, Fortschritt pro Bauteil.
- [x] **G8 Neue Oberfläche:** fünf Reiter (Start, Lernen, Lernpfad, Projekt, Auswertung) nach Abschnitt 10 der Neuplanung. Design-Tokens zentral.
- [x] **G9 Auswertung:** Wochenzusammenfassung, Trefferquote, Lernprotokoll-PDF pro Monat.
- [x] **G10 Inhalte Stufe 1, Wochen 1 bis 8** (Woche 1 bis 8 gebaut nach `docs/WOCHENPLAN_2027.md`, Stufe 1 fertig) mit Fragenpool, Security-Einheiten der Stufe 1 (zunächst mit Untertiteln), Projekttagen. Jede Woche einzeln mit `quellenpruefer`.
- [x] **G13 Inhalte Stufe 2, Wochen 9 bis 16** (Woche 9 bis 16 gebaut, Stufe 2 fertig, Stufe 3 folgt) nach `docs/WOCHENPLAN_2027.md`, Phase `02-daten-und-api`. Jede Woche einzeln mit `quellenpruefer` und `reviewer`.
- [~] **G14 Inhalte Stufe 3, Wochen 17 bis 24** (Woche 17 bis 22 gebaut, Woche 23 folgt) nach `docs/WOCHENPLAN_2027.md`, Phase `03-login-rechte-jobs`. Jede Woche einzeln mit `quellenpruefer` und `reviewer`.
- [x] **G11 Rollen-Durchläufe:** automatisierte Durchläufe (neuer Lernender, Lernender mit Rückstand, Handy und PC), z. B. mit Playwright.
- [ ] **G12 Hosting:** erst nach Entscheidung des Lernenden (siehe `docs/OFFEN.md`).

Danach: Stufe 2 bis 6 jeweils als eigene Aufgaben, immer einen Monat im Voraus.

### H. Fehler aus dem manuellen Test (Issues auf GitHub, vom Nutzer gemeldet)
- [x] **H1 Anzeige in Übungen und Quiz** (Issues #77, #78, #79): Übung zeigt im Feedback den Antworttext statt des Index, Inline-Code in Backticks wird in Fragen, Antworten und Erklärungen dargestellt, Antwortpositionen in Woche 1 bis 3 verteilt und per Test abgesichert. Fertig, wenn: Frontend- und Backend-Tests grün, `reviewer` FREIGABE.
- [ ] **H2 Absichtlich falsche Übungsantworten aus dem Test zurücksetzen** (Issue #80): Prüfen, ob sie in die Auswertung eingeflossen sind. Betrifft Daten des Nutzers, deshalb nur nach seiner Freigabe.

- [x] **H3a Lernen-Seite: „Weiter, wo du aufgehört hast“ und Erklärung zum Heimweg-Quiz** (Issue #84, nach Vorbild zweier Screenshots des Nutzers vom 2026-12-16): große Karte mit dem nächsten Kapitel und dem Stand der Woche, Heimweg-Quiz mit Beschreibung und Zahl der fälligen Karten. Nur Frontend, Daten aus `GET /api/start/` und der Heimweg-Statistik.
- [ ] **H3b Projekt-Übersicht mit Fortschrittsring und Kacheln:** Ring mit Prozent der abgeschlossenen Bauteile, Kachel je Bauteil. Nur Frontend, Daten aus `GET /api/jahresprojekt/`. Eigenes dunkles Design, kein Nachbau der Vorlage.
- [ ] **H3c Lernpfad mit Status je Woche** (Issue #83): Haken, Fortschrittsbalken und „Als Nächstes“ je Woche. Braucht im Backend Kapitelzahlen je Woche (erledigt/gesamt) im Themen-Detail, mit Tests im Service.

Vorschläge aus dem manuellen Test (Issues #81 bis #86, Syntax-Highlighting, Sofort-Feedback, Wochenübersicht, Lernen-Seite, Motivation, Kopier-Button) sind noch nicht im Backlog. Der Nutzer entscheidet über die Aufnahme. Die Streak-Anzeige widerspricht der Neuplanung 2027.

### F. Einheitenlänge
- [x] **F1 (ersetzt durch G, nicht mehr verfolgt) Einheiten auf 20 bis 30 Minuten bringen** (Einheit = ein Abschnitt samt Quiz): Jeder Abschnitt bekommt ausführlichere Erklärung (typische Fehler, Merkhilfe), mindestens eine „Probier es selbst“-Aufgabe mit Kontrolle (erwartete Ausgabe) und weitere Quizfragen. Muster zuerst an einer Lektion (PHP: Operatoren und Kontrollstrukturen), nach Freigabe durch den Nutzer der Reihe nach: PHP/Laravel, Englisch, Django/Laravel-Vergleich, DevSecOps-Wiederholung, AI Engineering, Backend-Wiederholung. Jede Lektion mit `quellenpruefer`. Fertig, wenn: ein Abschnitt mindestens 20 und höchstens rund 30 Minuten dauert (Richtwert: 6 bis 7 Aufgaben, 3 bis 4 Quizfragen, rund 400 bis 600 Wörter Erklärung) (Lesen, Aufgaben, Quiz) und alle Aussagen belegt sind.
- [x] **F2 (ersetzt durch G, nicht mehr verfolgt) Laravel-Curriculum (Gliederung erledigt in `feature/lernreihenfolge`, Phase 3 und 4 als Lektionen noch zu schreiben) um Themen aus dem Qualifizierungsplan des künftigen Arbeitgebers ergänzen:** Fehlt in `docs/CURRICULUM_LARAVEL.md` und in den Lektionen: Events und Listener, Scheduler, OpenAPI-Dokumentation, Logging und Monitoring in Laravel, Dependency Injection und Service-Container als eigene Lektion, Transaktionen, Profiling und Query-Optimierung (N+1, langsame Abfragen), Überblick über Yii2 zum Verständnis bestehender Anwendungen (nur aus der offiziellen Yii2-Doku). Dazu Reihenfolge prüfen: Phase 3 (API, Auth, Autorisierung, Queues) und die Testthemen gehören laut Plan vor Docker, Kubernetes und AWS. Fertig, wenn: Curriculum aktualisiert, Entscheidung zur Reihenfolge in `docs/ENTSCHEIDUNGEN.md`, neue Lektionen mit `quellenpruefer`.
- [x] **F3 Wochenplan zum Abarbeiten:** Im Wochenplan stehen pro Lerntag konkrete Abschnitte (z. B. Montag Abschnitte 1 bis 4, Dienstag 5 bis 8). Jeder Eintrag ist anklickbar und öffnet den Abschnitt. Erledigte Abschnitte (gelesen und Quiz abgegeben) bekommen einen Haken, der Tag zeigt seinen Fortschritt („2 von 4“). Entwurf: Das Backend legt fest, welche Abschnitte an welchem Tag dran sind (fortlaufend durch die Themen in ihrer Reihenfolge, bis zu 4 Abschnitte je Lerntag, Freitag Test und Wiederholung). Nicht erledigte Abschnitte früherer Tage erscheinen als „nachholen“ (vom Nutzer gewünscht, der Plan bleibt fest und rutscht nicht nach). Lernstart: Montag, 16.11.2026 als einstellbarer Wert (der Nutzer nannte den 13.11., das ist ein Freitag; bei Abweichung anpassen). Logik im Service, das Frontend stellt nur dar. Fertig, wenn: Tests für die Verteilung auf Tage, Frontend-Test für Klick und Haken, `reviewer` FREIGABE. Reihenfolge: nach F1, weil die Abschnittslänge bestimmt, wie viele Abschnitte pro Tag passen.

## Später (nicht anfangen)
- [x] **E1 AI Engineering, Gliederung und Phase 1:** Themen 1-3 aus `/docs/LERNPLAN.md`, Block 5, in Abschnitte und Quizze zerlegen. Mit `quellenpruefer`, aktuelle Doku zwingend.
- [ ] **C6 Englisch, Lücken schließen:** Hören (nach Audio-Umsetzung), Reisen, Restaurant/Arzt, Texte überfliegen und Wegbeschreibung aus belegter Erwachsenenquelle nachtragen (siehe OFFEN.md).
- [ ] Audio-Umsetzung für Hörübungen (eigene, gut verständliche Aufnahmen oder Sprachausgabe; Frontend-Player)
- [x] **D1 Wiederholung Backend:** Themen 1-10 der Backend-Roadmap in Abschnitte und Quizze zerlegen. Priorität: Auth, Datenbanken, API, Testing, CI/CD, Monitoring.
  - [x] D1 Teil 1: Django-Grundlagen, Datenbanken, DRF mit Testing, Authentifizierung (Themen 3 bis 6)
  - [x] D1 Teil 2: DevOps/CI/CD (Git, CI/CD, Cloud-Hosting) und Monitoring
  - [x] D1 Teil 3: Internet-Architektur und HTTP, Python-Grundlagen, erweiterte Konzepte (Caching mit Redis, Task-Queues, Postgres, Dateimanagement), SQL und Optimierung
- [x] **D2 Wiederholung DevSecOps:** Themen 1-10 der DevSecOps-Roadmap. Praktische Labs (Kali, Metasploitable, Juice Shop) nur als Theorie und Quiz, Labs nur in der eigenen Umgebung.
- [x] **D3 Konzept-Vergleiche Django und Laravel:** Auth, Datenbanken, API, Testing, Docker, CI/CD als gemeinsame Lektionen mit zwei Umsetzungen.
- [ ] Antworten im Frontend zufällig mischen (Quiz und Test)
- [ ] KI-Analyse der Schwächen und adaptive Aufgaben
- [ ] Offline-Modus
- [ ] Deployment auf Render (braucht Zugangsdaten vom Nutzer)
- [ ] Phasen 3 bis 7 Laravel ausarbeiten
- [ ] Kursinhalte Python, Django, DevSecOps
- [ ] Docker, Automation, AI Engineering, Cyber Security
- [ ] Russisch, mehrere Nutzer
