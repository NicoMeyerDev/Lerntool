"""Dashboard: Statistiken, Abzeichen und Meilensteine eines Nutzers.

Alles wird aus dem vorhandenen Fortschritt berechnet (keine eigene Tabelle). So
bleibt es konsistent, wenn sich Inhalte oder Regeln ändern. Die Regeln stehen
als Konstanten oben. Seit der Neuplanung 2027 gibt es keine XP, Level oder Serien, nur
echten Fortschritt (docs/ENTSCHEIDUNGEN.md, 12.12.2026). Pausierte Themen zählen nicht.
"""

from dataclasses import dataclass

from django.contrib.auth.models import User

from lernen.models import Abschnitt, Fortschritt, Projektaufgabe, Quiz, Test, Thema

#: Stufen der Meilensteine (aufsteigend): gelesene Abschnitte, bearbeitete Quizze.
_STUFEN_ABSCHNITTE = (10, 25, 50)
_STUFEN_QUIZZE = (5, 15, 30)


@dataclass(frozen=True)
class Statistik:
    """Zählwerte über den Lernstand.

    Attributes:
        abschnitte_gelesen: Gelesene Abschnitte.
        abschnitte_gesamt: Alle Abschnitte.
        quizze_bearbeitet: Quizze mit gespeichertem Ergebnis.
        quizze_gesamt: Alle Quizze.
        tests_bearbeitet: Tests mit gespeichertem Ergebnis.
        tests_gesamt: Alle Tests.
        projekte_erledigt: Abgeschlossene Projektaufgaben.
        projekte_gesamt: Alle Projektaufgaben.
        trefferquote_prozent: Anteil richtiger Antworten in Quizzen und Tests (Bestwerte)
            in Prozent, None solange es noch kein Ergebnis gibt.
    """

    abschnitte_gelesen: int
    abschnitte_gesamt: int
    quizze_bearbeitet: int
    quizze_gesamt: int
    tests_bearbeitet: int
    tests_gesamt: int
    projekte_erledigt: int
    projekte_gesamt: int
    trefferquote_prozent: int | None


@dataclass(frozen=True)
class ThemaStand:
    """Fortschritt in einem Thema.

    Attributes:
        slug: Kurzname des Themas.
        titel: Titel des Themas.
        erledigt: Erledigte Lernschritte (Abschnitte, Quizze, Tests, Projekte).
        gesamt: Alle Lernschritte des Themas.
    """

    slug: str
    titel: str
    erledigt: int
    gesamt: int


@dataclass(frozen=True)
class Abzeichen:
    """Ein Abzeichen, das man einmal verdient.

    Attributes:
        schluessel: Stabiler Name des Abzeichens.
        titel: Anzeigename.
        beschreibung: Wofür es vergeben wird.
        erreicht: Ob der Nutzer es schon hat.
    """

    schluessel: str
    titel: str
    beschreibung: str
    erreicht: bool


@dataclass(frozen=True)
class Meilenstein:
    """Eine Zählmarke auf dem Weg zur nächsten Stufe.

    Attributes:
        schluessel: Stabiler Name des Meilensteins.
        titel: Anzeigename.
        aktuell: Aktueller Wert.
        ziel: Nächste noch nicht erreichte Stufe (bei erreichter letzter Stufe diese).
        erreicht: Ob die letzte Stufe erreicht ist.
    """

    schluessel: str
    titel: str
    aktuell: int
    ziel: int
    erreicht: bool


@dataclass(frozen=True)
class Dashboard:
    """Alles, was die Startseite an Motivation anzeigt.

    Attributes:
        statistik: Zählwerte.
        themen: Fortschritt je Thema.
        abzeichen: Alle Abzeichen mit Status.
        meilensteine: Alle Meilensteine mit Stand.
    """

    statistik: Statistik
    themen: list[ThemaStand]
    abzeichen: list[Abzeichen]
    meilensteine: list[Meilenstein]


def _meilenstein(schluessel: str, titel: str, aktuell: int, stufen: tuple[int, ...]) -> Meilenstein:
    """Baut einen Meilenstein mit der nächsten offenen Stufe als Ziel.

    Args:
        schluessel: Stabiler Name.
        titel: Anzeigename.
        aktuell: Aktueller Wert.
        stufen: Aufsteigende Stufen.

    Returns:
        Den Meilenstein.
    """
    ziel = next((stufe for stufe in stufen if stufe > aktuell), stufen[-1])
    return Meilenstein(schluessel, titel, aktuell, ziel, aktuell >= stufen[-1])


def _themen_stand(
    erledigt: dict[str, set[int]],
) -> list[ThemaStand]:
    """Zählt je Thema erledigte und alle Lernschritte.

    Args:
        erledigt: IDs erledigter Ziele je Art (`abschnitt`, `quiz`, `test`, `projekt`).

    Returns:
        Eine Zeile je Thema in fester Reihenfolge.
    """
    gesamt: dict[int, int] = {}
    fertig: dict[int, int] = {}
    quellen = {
        "abschnitt": Abschnitt.objects.filter(lektion__phase__thema__aktiv=True).values_list(
            "id", "lektion__phase__thema_id"
        ),
        "quiz": Quiz.objects.filter(abschnitt__lektion__phase__thema__aktiv=True).values_list(
            "id", "abschnitt__lektion__phase__thema_id"
        ),
        "test": Test.objects.filter(lektion__phase__thema__aktiv=True).values_list(
            "id", "lektion__phase__thema_id"
        ),
        "projekt": Projektaufgabe.objects.filter(phase__thema__aktiv=True).values_list(
            "id", "phase__thema_id"
        ),
    }
    for art, zeilen in quellen.items():
        for ziel_id, thema_id in zeilen:
            gesamt[thema_id] = gesamt.get(thema_id, 0) + 1
            if ziel_id in erledigt[art]:
                fertig[thema_id] = fertig.get(thema_id, 0) + 1
    return [
        ThemaStand(thema.slug, thema.titel, fertig.get(thema.id, 0), gesamt.get(thema.id, 0))
        for thema in Thema.objects.filter(aktiv=True)
    ]


def erstelle_dashboard(nutzer: User) -> Dashboard:
    """Berechnet das Dashboard eines Nutzers aus seinem Fortschritt.

    Args:
        nutzer: Der angemeldete Nutzer.

    Returns:
        Statistiken, Themenfortschritt, Abzeichen und Meilensteine.
    """
    eintraege = list(
        Fortschritt.objects.filter(nutzer=nutzer).values(
            "abschnitt_id", "quiz_id", "test_id", "projektaufgabe_id", "punkte", "max_punkte"
        )
    )
    erledigt: dict[str, set[int]] = {
        "abschnitt": {e["abschnitt_id"] for e in eintraege if e["abschnitt_id"] is not None},
        "quiz": {e["quiz_id"] for e in eintraege if e["quiz_id"] is not None},
        "test": {e["test_id"] for e in eintraege if e["test_id"] is not None},
        "projekt": {
            e["projektaufgabe_id"] for e in eintraege if e["projektaufgabe_id"] is not None
        },
    }
    ergebnisse = [
        e
        for e in eintraege
        if e["max_punkte"] and (e["quiz_id"] is not None or e["test_id"] is not None)
    ]
    richtig = sum(e["punkte"] or 0 for e in ergebnisse)
    moeglich = sum(e["max_punkte"] or 0 for e in ergebnisse)

    statistik = Statistik(
        abschnitte_gelesen=len(erledigt["abschnitt"]),
        abschnitte_gesamt=Abschnitt.objects.filter(lektion__phase__thema__aktiv=True).count(),
        quizze_bearbeitet=len(erledigt["quiz"]),
        quizze_gesamt=Quiz.objects.filter(abschnitt__lektion__phase__thema__aktiv=True).count(),
        tests_bearbeitet=len(erledigt["test"]),
        tests_gesamt=Test.objects.filter(lektion__phase__thema__aktiv=True).count(),
        projekte_erledigt=len(erledigt["projekt"]),
        projekte_gesamt=Projektaufgabe.objects.filter(phase__thema__aktiv=True).count(),
        trefferquote_prozent=round(richtig / moeglich * 100) if moeglich else None,
    )
    volle_punktzahl = any(
        e["max_punkte"] and e["punkte"] == e["max_punkte"]
        for e in eintraege
        if e["quiz_id"] is not None or e["test_id"] is not None
    )
    abzeichen = [
        Abzeichen(
            "erster-schritt",
            "Erster Schritt",
            "Einen Abschnitt gelesen",
            bool(erledigt["abschnitt"]),
        ),
        Abzeichen(
            "volle-punktzahl",
            "Volltreffer",
            "Ein Quiz oder einen Test ohne Fehler",
            volle_punktzahl,
        ),
        Abzeichen("testlauf", "Testlauf", "Den ersten Test abgegeben", bool(erledigt["test"])),
        Abzeichen(
            "projekt-geschafft",
            "Projekt geschafft",
            "Ein Projekt abgeschlossen",
            bool(erledigt["projekt"]),
        ),
    ]
    meilensteine = [
        _meilenstein(
            "abschnitte", "Abschnitte gelesen", len(erledigt["abschnitt"]), _STUFEN_ABSCHNITTE
        ),
        _meilenstein("quizze", "Quizze bearbeitet", len(erledigt["quiz"]), _STUFEN_QUIZZE),
    ]
    return Dashboard(
        statistik=statistik,
        themen=_themen_stand(erledigt),
        abzeichen=abzeichen,
        meilensteine=meilensteine,
    )
