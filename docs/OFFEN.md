# Offene Punkte

Punkte, die eine Entscheidung oder Aktion des Nutzers brauchen.

## 2026-12-16 – Stand und Liste zum späteren Abarbeiten

Der Nutzer will zuerst das Tool fertigstellen und Frontend-Feinschliff, danach weitere Inhaltswochen. Rückfragen sammle ich hier.

- **Stand der App (geprüft 2026-12-16, nach Merge von #87 und #88):** Frontend: Lint, Typprüfung, Build und 133 Tests grün. Backend: 578 Tests, `ruff` und `mypy` grün. Playwright-Durchläufe in der CI grün. Woche 17 bis 22 sind gebaut und gemergt (Woche 22 als PR #76).
- **Woche 22 (Scheduler) ist erledigt** (PR #76, gemergt). Wochen 23 und 24 folgen laut Backlog G14.
- **Unklar: „das Tool bauen“.** Ich habe das als „Tool zuerst, Inhalte danach“ gelesen. Welche Funktionen oder Seiten fehlen konkret? Der Backlog enthält dazu nichts außer G12 (Hosting, wartet auf deine Entscheidung) und den Punkten unter „Später“.
- **Als Tool-Arbeit umgesetzt (Entscheidung des Assistenten, bitte bestätigen oder korrigieren):** Fehler aus dem manuellen Test (#77 bis #79, PR #87), Lernen-Seite mit „Weiter“-Karte (PR #88), Projekt-Übersicht mit Fortschrittsring (PR #89). Noch offen aus dem Backlog: H3c Lernpfad mit Status je Woche (braucht Kapitelzahlen im Backend), Abzeichen („Erfolge“, braucht Meilenstein-Daten im Backend), Issues #80 bis #82, #85, #86.
- **Frontend-Feinschliff:** Bitte Liste der Stellen liefern (Seite, was stört). Bis dahin baue ich nichts ungefragt (CLAUDE.md, Abschnitt 3: nur, was im Backlog steht).
- **Vorschläge, noch nicht gebaut:**
  - Der Build meldet ein Bündel über 500 kB (563 kB, gzip 168 kB). Aufteilen mit dynamischen Imports pro Reiter (Code-Splitting) würde die Ladezeit am Handy verbessern.
  - Antworten im Frontend mischen (steht unter „Später“, löst auch das Problem der erratbaren Positionen).
- **Quelle prüfen (Woche 21):** Der OWASP-Link `https://owasp.org/Top10/A01_2021-Broken_Access_Control/` leitet auf `top10.owasp.org` weiter. Bei Gelegenheit auf die Zieladresse umstellen und `QUELLEN_PRAEFIXE` in den Wochentests ergänzen.
- **Entscheidung nötig (Nutzer): „Serie“ im Heimweg-Quiz.** Die Seite `HeimwegSeite.tsx` zeigt eine Serie (richtige Antworten in Folge innerhalb einer Runde). CLAUDE.md Abschnitt 4 und die Neuplanung 2027 sehen keine Serien vor. Soll die Anzeige bleiben oder entfallen? Das gilt auch für Issue #85 (Streak).
- **Entscheidung nötig (Nutzer): Issue #80** (falsche Übungsantworten aus dem manuellen Test zurücksetzen) betrifft Daten des Nutzers und wird nur nach ausdrücklicher Freigabe angefasst.

## 2026-12-12 – Neuplanung 2027: offene Entscheidungen des Lernenden

- **Hosting:** Render ist zu teuer. Der Lernende sucht eine Alternative (Serverstandort EU). Bis dahin nicht deployen (G12).
- **Stimme für die Security-Videos:** Werkzeug und Kosten offen. Kostet es Geld, vorher Freigabe einholen. Bis dahin Untertitel statt Audio.
- **Betreuergespräch im Januar:** Firmenlaptop und ob die App dort laufen darf, Laravel-Version, Testwerkzeug, Linter, lokale Umgebung. Außerdem die Reihenfolge der Firmenvideos gegen den Plan abgleichen.
- **Jahresprojekt-Details:** Datenquelle, Datenschutz für Gesundheitsdaten, Gesundheitsinhalte nach dem Gespräch mit einem Physiotherapeuten. Teamdaten vorerst ausgeschlossen.
- **Alter Render-Stand:** Die Punkte zu Render, Login-Bremse und Token-Speicherort weiter unten bleiben gültig, sobald ein Hosting gewählt ist.

## 2026-11-05 – Quizqualität: Überarbeitung Backend, PHP/Laravel, AI Engineering, Englisch

- **Stand:** Alle Themen sind überarbeitet bis auf die Quizzes der D3-CI-Lektion (nach Merge von PR #27).
- **Positionsrotation:** Die Rotation ist zyklisch und damit vorhersagbar. Mischen im Frontend wäre besser.
- **Vom `quellenpruefer` bestätigen lassen** (der `reviewer` konnte sie ohne Websuche nicht prüfen): Laravel 13.x mit PHP 8.3 als Mindestversion, Attribut `#[Fillable]`, Ausgabenlimit-Verhalten der Claude-API.

## 2026-11-09 – Einheitenlänge: Notizen zur Musterlektion

- **Ältere schwache Falschantworten** in `backend/inhalte/php-laravel/01-php-basics/02-operatoren-und-kontrollstrukturen.yaml` (nicht Teil der Erweiterung, bei der Überarbeitung der Lektion mitnehmen): Im Quiz zu `foreach` ist „um eine Datei nach Ablauf einer Frist zu löschen“ zu offensichtlich falsch. Im Test ist bei der Frage nach der Schleife für feste Durchläufe „continue“ und „match“ keine Schleife; besser `while` und `foreach`, dann muss die Frage eindeutig bleiben (z. B. Zusatz „mit Zähler und fester Anzahl“).
- **Dauer prüfen:** Der `reviewer` schätzt die Abschnitte der Musterlektion auf etwa 19 bis 28 Minuten (Abschnitte 3 und 4 an der unteren Grenze, ein schneller Lernender kommt dort auf ca. 18 bis 19). Der Lernende verlangt mindestens 20 Minuten. Nach dem Ausprobieren in der App entscheiden, ob Abschnitt 3 und 4 noch eine Aufgabe oder Erklärung bekommen, bevor die übrigen Lektionen umgebaut werden (Backlog F1).
- **Lokale PHP-Installation:** Die Aufgaben setzen voraus, dass `php` im Terminal läuft. Ob und wie das beim Lernenden eingerichtet ist, steht nirgends. Klären, bevor weitere Lektionen mit Aufgaben folgen.

## 2026-11-05 – Render-Deployment: Entscheidungen für dich

- **Kostenlose Datenbank läuft nach 30 Tagen ab** (Render-Doku). Danach 14 Tage Gnadenfrist, dann werden Daten gelöscht. Für dauerhaften Fortschritt ist ein bezahlter Datenbank-Tarif nötig (Kosten, Entscheidung beim Nutzer).
- **Nicht getestet:** `render.yaml` wurde nicht auf Render ausprobiert, nur lokal Build, Tests und `check --deploy`. Das genaue Verhalten (z. B. `staticPublishPath` relativ zu `rootDir`, Rewrite-Syntax) bitte beim ersten Apply prüfen.
- **Login-Bremse hinter dem Render-Proxy:** Ohne `NUM_PROXIES` kann ein Angreifer den Header `X-Forwarded-For` selbst setzen und die Bremse (10 Versuche pro Minute) umgehen. Die Render-Doku nennt die Zahl der vorgeschalteten Proxys nicht, deshalb ist der Wert nicht gesetzt. Nach dem Deployment prüfen (Header der Anfrage ansehen) und `NUM_PROXIES` setzen. Zusätzlich zählt der Standard-Cache pro Prozess. Bis dahin schützt das lange Passwort.
- **Passwort ändern im Betrieb** geht ohne Shell nicht über `LERNTOOL_PASSWORT` (siehe `docs/DEPLOYMENT.md`).

## 2026-11-05 – D3 Konzept-Vergleiche: Notizen

- **PHP-CI-Schritte (erledigt 2026-11-05):** Die CI-Lektion belegt die PHP-Schritte jetzt mit der `setup-php`-README, der Composer-Doku und der Laravel-Testing-Doku. `setup-php` ist eine Drittanbieter-Action, das steht in der Lektion.
- **Laravel-Test-Datenbank:** Details zur Test-Datenbank in der Laravel-Doku nachschlagen und in der Testlektion prüfen.
- **Quizqualität:** Wie in Teil 3 ist die richtige Antwort oft die längste Option, Falschantworten sind teils schwach. Später gleich lang und plausibel formulieren.

## 2026-11-05 – D2 DevSecOps: Notizen zu Quellen und Quizqualität

Reine Notizen, keine Entscheidung des Lernenden nötig.

- **DSGVO-Quelle:** Die Quelle bei eur-lex.europa.eu konnte nicht abgerufen werden. Bitte im Browser prüfen, ob der Link stimmt und der Inhalt zur Lektion passt.
- **Quizqualität:** Wie in D1 Teil 3 ist die richtige Antwort oft die längste Option, die Falschantworten sind teils schwach. Später gleich lang und plausibel formulieren.
- **Review:** Runde 2 des `reviewer` war nur eine Nachprüfung der Änderungen.
- **NIST 64 Zeichen:** Die Obergrenze von 64 Zeichen bei Passwörtern ist laut NIST ein SHOULD, keine Pflicht.

## 2026-11-05 – D1 Teil 3: Notizen zu Quizqualität, Review und Datenbankverbindung

Reine Notizen, keine Entscheidung des Lernenden nötig.

- **Quizqualität:** In D1 Teil 3 ist die richtige Antwort oft die längste Option und häufig an Position 2 (ca. 30, 48 und 21 Prozent auf Position 1, 2 und 3). Das Frontend mischt noch nicht (Backlog). Später die Falschantworten plausibel und gleich lang formulieren.
- **Review-Umfang:** Der `reviewer` hat in Runde 2 nur 7 von 18 Dateien erneut gelesen; Runde 1 hat alle gelesen.
- **Datenbankverbindung:** Das Projekt nutzt `DATABASE_URL` mit `conn_max_age=600`; die Django-Doku rät für ASGI bzw. die Entwicklung zu anderen Einstellungen. Beim Deployment prüfen.

## 2026-11-04 – D1 Teil 2: Kleine Lücken in DevOps und Monitoring

Reine Notiz, keine Entscheidung des Lernenden nötig.

- **Prometheus-Metriktypen:** Stehen nicht auf der Overview-Seite und sind deshalb nicht in der Lektion. Später mit eigener Quelle ergänzen.
- **GitHub Actions, Secrets:** Optional die ergänzende Quelle „Using secrets in GitHub Actions“ (GitHub Docs) aufnehmen.

## 2026-11-04 – Englisch (C5): Lücken in Phase 1

Reine Notiz für die spätere Ausarbeitung (Backlog C6), keine Entscheidung des Lernenden nötig. Jeweils: Quelle suchen.

- **Hören (1.3.5 und Hörteil im Projekt Reiseplan):** Quelle suchen; setzt die Audio-Umsetzung voraus.
- **Reisen (1.4.1):** Bahn, Bus, Flug, Durchsagen. Belegte Erwachsenenquelle suchen.
- **Restaurant und Arzt (1.4.4):** Belegte Quelle suchen.
- **Texte überfliegen (1.5.5):** Belegte Quelle suchen.
- **„Would you mind“ (1.5.3):** Quelle suchen, die es für A2 zeigt (die Seite „Requests, offers and invitations“ nennt es nicht).
- **Wegbeschreibung (1.4.2):** Bisher nur ein LearnEnglish-Kids-PDF (Kinderniveau). Erwachsenenquelle suchen.
- **Rechtschreibung der -ing-Form:** Zweite unabhängige Quelle suchen; bisher als eigene Erklärung gekennzeichnet.

## 2026-11-03 – Git-Schutz-Hook blockiert zu viel („main“ irgendwo im Befehl)

- **Problem:** `.claude/hooks/git_schutz.py` blockiert jeden Bash-Befehl, der `git push` enthält und irgendwo das Wort `main` – auch wenn gar nicht auf `main` gepusht wird. Beispiel: `git push -u origin feature/x && gh pr create --base main` wird komplett abgelehnt. Ursache: Die Prüfung `\b(main|master)\b` läuft über den ganzen Befehl statt nur über den Push-Teil.
- **Folge:** Kein Sicherheitsrisiko (es wird eher zu viel blockiert), aber Agenten müssen Befehle aufteilen oder `--base main` weglassen.
- **Warum nicht selbst behoben:** Betrifft eine Sicherheitseinstellung (CLAUDE.md Abschnitt 7).
- **Vorschlag:** Den Befehl an `&&`, `||`, `;` und `|` in Teilbefehle zerlegen und `main`/`master` nur im Teilbefehl mit `git push` prüfen. Dazu Tests für den Hook ergänzen (z. B. „Push auf Feature-Branch + `--base main`“ erlaubt, `git push origin main` und `git push origin HEAD:main` blockiert).

## 2026-11-03 – Hooks und Windows-Anleitung auf Windows ungeprüft

- **Stand:** Laut [Python-Doku](https://docs.python.org/3/using/windows.html) bringt der Python install manager einen `python3`-Befehl mit, die Hooks sollten also auch unter Windows starten. Ausprobiert ist das nicht, ebenso wenig die übrigen Windows-Schritte im README (kein Windows-Rechner verfügbar).
- **Bitte beim ersten Einrichten unter Windows:** `python3 --version` prüfen und melden, wo die Anleitung hakt. Fehlt `python3`, muss für die Hooks eine plattformübergreifende Lösung her (Sicherheitseinstellung, daher nicht ohne Rücksprache).

## 2026-11-03 – Vor dem Deployment: Speicherort des Login-Tokens bestätigen

- **Stand:** Die API nutzt DRF-Token (siehe ENTSCHEIDUNGEN, B2). Das Frontend (B3) muss das Token speichern. Üblich und einfach ist `localStorage`; das Token wäre dann bei einer XSS-Lücke im Frontend auslesbar. React schützt standardmäßig vor XSS, und die App rendert keine fremden Inhalte – das Risiko ist für eine Ein-Personen-App klein, aber nicht null.
- **Warum nicht allein entschieden:** Betrifft Sicherheit (CLAUDE.md §7). Lokal ist es unkritisch; die Frage wird wichtig, sobald die App im Internet läuft.
- **Ebenfalls vor dem Deployment bestätigen:**
  - DRF-Tokens laufen nie ab; es gibt eines pro Nutzer, ungültig erst durch Logout. Für einen Nutzer vertretbar, im Internet eher eine Laufzeit (z. B. Neu-Login nach einigen Tagen) einbauen.
  - Die Login-Bremse zählt pro IP-Adresse. Hinter dem Proxy von Render sähe sie nur die Proxy-IP; dann `NUM_PROXIES` in den DRF-Einstellungen setzen und einen gemeinsamen Cache verwenden.
- **Vorschlag:** Für die Entwicklung `localStorage` verwenden. Vor dem Deployment entscheiden, ob das so bleibt oder auf Session-Cookies (HttpOnly, CSRF) umgestellt wird – das ist einfacher, wenn Frontend und Backend unter derselben Domain laufen.

## Erledigt

### 2026-11-04 – Englisch (C4): Was bedeutet „Einstieg ab SAP 2122“?

- **Problem:** Der Backlog nannte „Einstieg ab SAP 2122“, im Projekt stand nirgends, was das ist.
- **Lösung (Antwort des Lernenden):** Gemeint ist das heutige Englisch des Lernenden, eingeordnet als A2. Die Gliederung beginnt bei 1.3; 1.1 und 1.2 sind optionale Wiederholung (siehe `docs/CURRICULUM_ENGLISCH.md` und `docs/ENTSCHEIDUNGEN.md`).

### 2026-11-03 – Dateinamen wichen von der CLAUDE.md ab

- **Problem:** Die Steuerdatei hieß `Claude.md` statt `CLAUDE.md` (Claude Code lädt unter Linux nur `CLAUDE.md` automatisch), der Lernplan `docs/LERPLAN.md` statt `docs/LERNPLAN.md`.
- **Lösung (auf Wunsch des Nutzers):** Beide Dateien mit `git mv` umbenannt, Inhalt unverändert.

### 2026-11-03 – Git-Schutz-Hook lief auf diesem Rechner nicht

- **Problem:** `.claude/settings.json` startete die Hooks mit `python ...`. Auf dem Linux-Rechner gibt es nur `python3`. Der Hook-Aufruf schlug fehl und blockierte nichts.
- **Lösung (auf Wunsch des Nutzers):** Die Hooks rufen jetzt `python3` auf. Getestet: Ein Befehl mit Push auf `main` wird blockiert.
- **Hinweis für Windows:** Dort gibt es `python3` oft nicht (oder nur den Microsoft-Store-Platzhalter). Dann laufen die Hooks unter Windows nicht. Bei A3 geprüft: siehe offener Punkt „Hooks und Windows-Anleitung auf Windows ungeprüft“.

### 2026-11-04 – Englisch (C4): Audio für Hörübungen

- **Problem:** Die App soll Hören üben (ohne Mikrofon). Eigene Aufnahmen gibt es nicht, fremde Audios dürfen nicht kopiert werden.
- **Lösung (Antwort des Lernenden):** Eigene Aufnahmen sind erlaubt, wenn sie gut verständlich sind. Wie sie erzeugt werden (echte Aufnahme oder Sprachausgabe), bleibt offen und wird erst bei der Ausarbeitung der Hörlektionen entschieden, ohne Kosten und mit sauberer Lizenz.

### 2026-11-04 – AI Engineering (E1): Echte API-Aufrufe und Kosten

- **Problem:** Offen war, ob ein API-Schlüssel angelegt und echte Aufrufe gemacht werden (Kosten, Sicherheit).
- **Lösung (Antwort des Lernenden):** Der Lernende möchte vorerst keinen API-Schlüssel anlegen. Phase 1 geht ohne Aufruf; Phasen mit echten Aufrufen bleiben bis zu einer neuen Entscheidung zurückgestellt.

### 2026-11-04 – Antwortreihenfolge in älteren Inhalten

- **Problem:** In den Inhalten `php-laravel` (rund 78 Prozent), `ai-engineering` und `englisch` (je 100 Prozent) steht die richtige Antwort überwiegend an erster Stelle. Die App mischt die Antworten nicht, die Lösung ist so erratbar.
- **Lösung:** Die Reihenfolge der Antworten ist in `php-laravel`, `ai-engineering` und `englisch` verteilt (PR dieser Aufgabe, reine Umsortierung). Offen bleibt nur die Idee, im Frontend zu mischen; sie steht unter „Später“ im Backlog.

### 2026-11-04 – DRF 3.18 und Django 5.2

- **Problem:** Die Release-Notes von DRF 3.18.0 bestätigen Django 5.2 nicht ausdrücklich (sie nennen 6.1 und den Wegfall von 4.2, 5.0 und 5.1).
- **Plan:** Vor einem Versions-Update prüfen.

### 2026-11-05 – Quizqualität (richtige Antwort erratbar)

- **Problem:** Falsche Antworten waren oft kürzer oder offensichtlich falsch, die richtige Antwort war häufig die längste.
- **Stand:** Erledigt für D2 (`devsecops-wiederholung`) und D3 (`django-laravel-vergleich`); die D3-CI-Lektion folgt nach dem Merge von PR #27.
- **Offen:** `backend-wiederholung` (310 Fragen), `php-laravel` (233), `ai-engineering` (45), `englisch` (47).
- **Hinweis:** Die Positionsrotation ist zyklisch und daher vorhersagbar. Besser wäre Mischen im Frontend (siehe Backlog, Später).

- **Vergleich vor Phase 3 bis 7 (2026-11-09):** Der Django-Laravel-Vergleich steht an Position 3, setzt aber Inhalte aus Phase 3 (API, Anmeldung) und Phase 5 (Docker) voraus, die noch nicht ausgearbeitet sind. Bis dahin besser überspringen oder zurückstellen.

## Schriften einbinden (G8)

**Erledigt (2026-12-14):** Die Schriften werden über die npm-Pakete `@fontsource/*` (offene Lizenz) mit der App ausgeliefert, ohne Aufruf bei Google. Abschnitt 10 der Neuplanung nennt die Schriften ausdrücklich.

## Wochen 2 bis 8 der Stufe 1 (G10)

Der Wochenplan liegt als `docs/WOCHENPLAN_2027.md` vor (Stand 2026-12-14). Woche 1 bis 8 sind gebaut (Stufe 1 fertig). Laut Plan gleicht der Nutzer die Themen im Januar mit der Videoliste der Firma ab. Die alten Lektionen sind entfernt (siehe ENTSCHEIDUNGEN).

## Woche 4: schwächste Themen zur Wiederholung (G10)

Der Wochenplan nennt bei Woche 4 „Die App zeigt die schwächsten Themen zur Wiederholung“ (Lernstandsbewertung der Firma). Dafür wurde keine neue Funktion gebaut (Neuplanung, Abschnitt 15). Der Projekttag verweist auf die vorhandene Auswertung „Trefferquote pro Thema“. Bitte entscheiden, ob eine eigene Anzeige „Schwächste Themen“ nötig ist.

## Woche 7: `?tage=` mit Standardwert (G10)

Was `$request->query('tage', '7')` bei `?tage=` liefert (Standardwert oder `null`), konnte der `quellenpruefer` nicht eindeutig belegen: Die Laravel-Doku sagt nur, dass `ConvertEmptyStringsToNull` leere Werte zu `null` macht, und die beiden Prüfungen kamen zu gegensätzlichen Ergebnissen. Die Lektion behauptet deshalb nichts dazu. Der Lernende beobachtet es am Projekttag selbst. Bitte einmal in einem echten Laravel-Projekt prüfen und die Lektion danach genauer formulieren.

## Woche 9: Quellen und Phasenangabe (G13)

- **EUR-Lex-Link:** `https://eur-lex.europa.eu/eli/reg/2016/679/oj/deu` ließ sich vom `quellenpruefer` nicht abrufen (Seitentechnik). Der Wortlaut von Art. 5 und Art. 9 DSGVO wurde über eine Textwiedergabe bestätigt. Bitte den Link einmal im Browser öffnen.
- **Phase 01:** `inhalte/php-laravel/01-php-basics/phase.yaml` hat kein `monate` (Stufe 2 hat `"3–4"`). Bei Gelegenheit `"1–2"` nachtragen.

## curl unter Windows PowerShell

In Windows PowerShell 5.1 ist `curl` ein Alias für `Invoke-WebRequest`, `-X` schlägt dort fehl. Woche 12 nutzt `curl.exe`. Frühere Wochen (z. B. 10 und 11) bei Gelegenheit ebenfalls auf `curl.exe` umstellen oder einen Hinweis ergänzen.
