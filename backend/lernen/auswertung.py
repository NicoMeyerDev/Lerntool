"""Auswertung (Backlog G9): Wochenzusammenfassung und Datenbasis des Monats-Lernprotokolls.

Alle Zahlen kommen aus dem gespeicherten Fortschritt. Texte („lief gut“, „lief schlecht“,
eigener Satz) schreibt der Lernende selbst. Das Lernprotokoll ist ein **Entwurf**: Der
Lernende prüft und ergänzt ihn vor der Abgabe (im Browser, Ausdruck als PDF).

Regeln (docs/ENTSCHEIDUNGEN.md, G9):

* „Erreichtes Ziel“ ist ein Quiz oder Test mit mindestens `ZIEL_PROZENT` Prozent der Punkte.
  Darunter steht es unter „Verbesserungsbedarf“. Der Beleg ist immer das gespeicherte Ergebnis.
* „Liegen geblieben“ wird nur für die laufende Woche und den laufenden Monat genannt, weil
  der Stand der Vergangenheit nicht rückwirkend berechenbar ist.
"""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from django.contrib.auth.models import User
from django.utils import timezone

from lernen.models import (
    BauteilAbschluss,
    Fortschritt,
    ProjekttagErledigt,
    Wochenrueckblick,
)
from lernen.nachholen import erstelle_nachholen
from lernen.wochenplan import montag_der_woche

#: Ab diesem Anteil richtiger Punkte gilt ein Quiz oder Test als erreichtes Ziel.
ZIEL_PROZENT = 70
#: Höchstlänge der Freitexte.
MAX_TEXT = 2000


@dataclass(frozen=True)
class Wochenzusammenfassung:
    """Zahlen und Texte einer Woche.

    Attributes:
        woche_start: Montag.
        woche_ende: Sonntag.
        abschnitte_gelesen: In der Woche gelesene Kapitel.
        quizze_bearbeitet: In der Woche abgegebene Quizze.
        tests_bearbeitet: In der Woche abgegebene Tests.
        projekttage_erledigt: In der Woche erledigte Projekttage.
        trefferquote_prozent: Anteil richtiger Punkte aus Quiz und Test der Woche oder None.
        liegen_geblieben: Anzahl liegengebliebener Kapitel (nur für die laufende Woche, sonst None).
        lief_gut: Eigener Text.
        lief_schlecht: Eigener Text.
        eigener_satz: Eigener Text.
    """

    woche_start: date
    woche_ende: date
    abschnitte_gelesen: int
    quizze_bearbeitet: int
    tests_bearbeitet: int
    projekttage_erledigt: int
    trefferquote_prozent: int | None
    liegen_geblieben: int | None
    lief_gut: str
    lief_schlecht: str
    eigener_satz: str


@dataclass(frozen=True)
class ProtokollKapitel:
    """Ein im Monat bearbeitetes Kapitel.

    Attributes:
        thema: Titel des Themas.
        woche: Titel der Woche.
        kapitel: Titel des Kapitels.
        am: Datum der letzten Bearbeitung.
    """

    thema: str
    woche: str
    kapitel: str
    am: date


@dataclass(frozen=True)
class ProtokollEintrag:
    """Ein Ziel oder Verbesserungspunkt mit Beleg.

    Attributes:
        titel: Was erreicht wurde oder wo es hakt.
        beleg: Der Nachweis, z. B. „4 von 5 Punkten“.
        am: Datum.
    """

    titel: str
    beleg: str
    am: date


@dataclass(frozen=True)
class Lernprotokoll:
    """Datenbasis des Monats-Lernprotokolls.

    Attributes:
        jahr: Jahr.
        monat: Monat (1 bis 12).
        bearbeitet: Bearbeitete Kapitel.
        erreicht: Erreichte Ziele mit Beleg.
        verbesserung: Verbesserungsbedarf mit Beleg.
        liegen_geblieben: Liegengebliebene Kapitel (nur im laufenden Monat, sonst None).
    """

    jahr: int
    monat: int
    bearbeitet: list[ProtokollKapitel]
    erreicht: list[ProtokollEintrag]
    verbesserung: list[ProtokollEintrag]
    liegen_geblieben: int | None


def _grenzen(start: date, ende_exklusiv: date) -> tuple[datetime, datetime]:
    """Wandelt einen Datumsbereich in zeitzonenbewusste Zeitpunkte um.

    Args:
        start: Erster Tag.
        ende_exklusiv: Erster Tag nach dem Bereich.

    Returns:
        Anfang und Ende als Zeitpunkte.
    """
    zone = timezone.get_current_timezone()
    return (
        timezone.make_aware(datetime.combine(start, time.min), zone),
        timezone.make_aware(datetime.combine(ende_exklusiv, time.min), zone),
    )


def _prozent(punkte: int, maximal: int) -> int | None:
    """Rechnet einen Anteil in ganze Prozent um.

    Args:
        punkte: Erreichte Punkte.
        maximal: Mögliche Punkte.

    Returns:
        Gerundete Prozent oder None, wenn nichts möglich war.
    """
    return None if maximal == 0 else round(punkte * 100 / maximal)


def erstelle_wochenzusammenfassung(
    nutzer: User, tag: date, heute: date, lernstart: date
) -> Wochenzusammenfassung:
    """Berechnet die Zusammenfassung der Woche, in der `tag` liegt.

    Args:
        nutzer: Der Nutzer.
        tag: Ein Datum in der gewünschten Woche.
        heute: Das heutige Datum.
        lernstart: Erster Tag des Plans (für „liegen geblieben“).

    Returns:
        Zahlen der Woche und die gespeicherten Texte.
    """
    start = montag_der_woche(tag)
    anfang, ende = _grenzen(start, start + timedelta(days=7))
    eintraege = Fortschritt.objects.filter(
        nutzer=nutzer, erledigt_am__gte=anfang, erledigt_am__lt=ende
    )
    ergebnisse = eintraege.filter(punkte__isnull=False)
    punkte = sum(e.punkte or 0 for e in ergebnisse)
    maximal = sum(e.max_punkte or 0 for e in ergebnisse)
    texte = Wochenrueckblick.objects.filter(nutzer=nutzer, woche_start=start).first()
    aktuell = start == montag_der_woche(heute)
    return Wochenzusammenfassung(
        woche_start=start,
        woche_ende=start + timedelta(days=6),
        abschnitte_gelesen=eintraege.filter(abschnitt__isnull=False).count(),
        quizze_bearbeitet=eintraege.filter(quiz__isnull=False).count(),
        tests_bearbeitet=eintraege.filter(test__isnull=False).count(),
        projekttage_erledigt=ProjekttagErledigt.objects.filter(
            nutzer=nutzer, erledigt_am__gte=anfang, erledigt_am__lt=ende
        ).count(),
        trefferquote_prozent=_prozent(punkte, maximal),
        liegen_geblieben=erstelle_nachholen(nutzer, heute, lernstart).anzahl if aktuell else None,
        lief_gut=texte.lief_gut if texte else "",
        lief_schlecht=texte.lief_schlecht if texte else "",
        eigener_satz=texte.eigener_satz if texte else "",
    )


def speichere_wochentexte(
    nutzer: User, tag: date, lief_gut: str, lief_schlecht: str, eigener_satz: str
) -> None:
    """Speichert die Texte der Woche, in der `tag` liegt (überschreibt frühere Texte).

    Args:
        nutzer: Der Nutzer.
        tag: Ein Datum in der Woche.
        lief_gut: Was gut lief.
        lief_schlecht: Was schlecht lief.
        eigener_satz: Ein eigener Satz zur Woche.
    """
    Wochenrueckblick.objects.update_or_create(
        nutzer=nutzer,
        woche_start=montag_der_woche(tag),
        defaults={
            "lief_gut": lief_gut.strip(),
            "lief_schlecht": lief_schlecht.strip(),
            "eigener_satz": eigener_satz.strip(),
        },
    )


def erstelle_lernprotokoll(
    nutzer: User, jahr: int, monat: int, heute: date, lernstart: date
) -> Lernprotokoll:
    """Stellt die Datenbasis des Lernprotokolls für einen Monat zusammen.

    Args:
        nutzer: Der Nutzer.
        jahr: Jahr.
        monat: Monat (1 bis 12).
        heute: Das heutige Datum.
        lernstart: Erster Tag des Plans.

    Returns:
        Bearbeitete Kapitel, erreichte Ziele und Verbesserungsbedarf, jeweils mit Beleg.
    """
    erster = date(jahr, monat, 1)
    naechster = date(jahr + (monat == 12), monat % 12 + 1, 1)
    anfang, ende = _grenzen(erster, naechster)
    eintraege = Fortschritt.objects.filter(
        nutzer=nutzer, erledigt_am__gte=anfang, erledigt_am__lt=ende
    ).order_by("erledigt_am")

    bearbeitet = [
        ProtokollKapitel(
            thema=abschnitt.lektion.phase.thema.titel,
            woche=abschnitt.lektion.titel,
            kapitel=abschnitt.titel,
            am=timezone.localtime(e.erledigt_am).date(),
        )
        for e in eintraege.filter(abschnitt__isnull=False).select_related(
            "abschnitt__lektion__phase__thema"
        )
        if (abschnitt := e.abschnitt) is not None
    ]
    erreicht: list[ProtokollEintrag] = []
    verbesserung: list[ProtokollEintrag] = []
    for e in eintraege.filter(punkte__isnull=False).select_related(
        "quiz__abschnitt", "test__lektion"
    ):
        art, name = (
            ("Quiz", e.quiz.abschnitt.titel)
            if e.quiz is not None and e.quiz.abschnitt
            else ("", "")
        )
        if e.test is not None:
            art, name = "Test", e.test.lektion.titel
        punkte, maximal = e.punkte or 0, e.max_punkte or 0
        prozent = _prozent(punkte, maximal)
        eintrag = ProtokollEintrag(
            titel=f"{art}: {name}",
            beleg=f"{punkte} von {maximal} Punkten",
            am=timezone.localtime(e.erledigt_am).date(),
        )
        if prozent is not None and prozent >= ZIEL_PROZENT:
            erreicht.append(eintrag)
        else:
            verbesserung.append(eintrag)
    for tag in ProjekttagErledigt.objects.filter(
        nutzer=nutzer, erledigt_am__gte=anfang, erledigt_am__lt=ende
    ).select_related("projekttag"):
        erreicht.append(
            ProtokollEintrag(
                titel=f"Projekttag: {tag.projekttag.titel}",
                beleg="als erledigt markiert",
                am=timezone.localtime(tag.erledigt_am).date(),
            )
        )
    for abschluss in BauteilAbschluss.objects.filter(
        nutzer=nutzer, abgeschlossen_am__gte=anfang, abgeschlossen_am__lt=ende
    ).select_related("bauteil"):
        erreicht.append(
            ProtokollEintrag(
                titel=f"Bauteil abgeschlossen: {abschluss.bauteil.titel}",
                beleg="selbst abgeschlossen",
                am=timezone.localtime(abschluss.abgeschlossen_am).date(),
            )
        )
    aktuell = (heute.year, heute.month) == (jahr, monat)
    return Lernprotokoll(
        jahr=jahr,
        monat=monat,
        bearbeitet=bearbeitet,
        erreicht=sorted(erreicht, key=lambda x: x.am),
        verbesserung=verbesserung,
        liegen_geblieben=erstelle_nachholen(nutzer, heute, lernstart).anzahl if aktuell else None,
    )
