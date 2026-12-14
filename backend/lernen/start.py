"""Startseite („Wo stehe ich?“): aktuelle Woche, nächstes und zuletzt erledigtes Kapitel.

Regeln: Die **aktuelle Woche** ist die erste Woche aktiver Themen in Lernreihenfolge, in der noch
ein Kapitel offen ist. Ein Kapitel ist erledigt, wenn es gelesen und sein Quiz abgegeben ist
(wie beim Nachholen). Alles ist reine Anzeige, es wird nichts gespeichert.
"""

from dataclasses import dataclass
from datetime import date

from django.contrib.auth.models import User

from lernen.models import Abschnitt, Fortschritt, Lektion
from lernen.nachholen import erstelle_nachholen
from lernen.wochenplan import erledigte_abschnitte

#: Anzahl der Wochen des Jahresplans (Nenner in „Woche n von 48“).
WOCHEN_GESAMT = 48


@dataclass(frozen=True)
class KapitelHinweis:
    """Ein Kapitel für die Startseite.

    Attributes:
        abschnitt_id: ID des Kapitels.
        lektion_id: ID der Woche.
        nummer: Nummer innerhalb der Woche (ab 1).
        titel: Titel des Kapitels.
    """

    abschnitt_id: int
    lektion_id: int
    nummer: int
    titel: str


@dataclass(frozen=True)
class AktuelleWoche:
    """Die Woche, in der der Lernende gerade steht.

    Attributes:
        lektion_id: ID der Woche.
        titel: Titel der Woche.
        woche: Nummer im Jahresplan oder None.
        kapitel_erledigt: Erledigte Kapitel.
        kapitel_gesamt: Alle Kapitel.
        projekttag: Titel des Projekttags oder None.
    """

    lektion_id: int
    titel: str
    woche: int | None
    kapitel_erledigt: int
    kapitel_gesamt: int
    projekttag: str | None


@dataclass(frozen=True)
class Startstand:
    """Alles, was die Startseite braucht.

    Attributes:
        woche: Die aktuelle Woche oder None, wenn alles erledigt oder nichts vorhanden ist.
        woche_gesamt: Anzahl der Wochen des Jahresplans.
        naechstes: Das nächste offene Kapitel der aktuellen Woche oder None.
        zuletzt: Das zuletzt erledigte Kapitel oder None.
        liegen_geblieben: Anzahl liegengebliebener Kapitel.
    """

    woche: AktuelleWoche | None
    woche_gesamt: int
    naechstes: KapitelHinweis | None
    zuletzt: KapitelHinweis | None
    liegen_geblieben: int


def _hinweis(abschnitt: Abschnitt, nummer: int) -> KapitelHinweis:
    """Baut den Hinweis auf ein Kapitel.

    Args:
        abschnitt: Das Kapitel.
        nummer: Seine Nummer innerhalb der Woche.

    Returns:
        Den Hinweis.
    """
    return KapitelHinweis(abschnitt.pk, abschnitt.lektion_id, nummer, abschnitt.titel)


def erstelle_startstand(nutzer: User, heute: date, lernstart: date) -> Startstand:
    """Berechnet den Stand für die Startseite.

    Args:
        nutzer: Der Nutzer.
        heute: Das heutige Datum.
        lernstart: Erster Tag des Plans.

    Returns:
        Aktuelle Woche, nächstes und zuletzt erledigtes Kapitel, Zahl liegengebliebener Kapitel.
    """
    erledigt = erledigte_abschnitte(nutzer)
    wochen = (
        Lektion.objects.filter(phase__thema__aktiv=True)
        .select_related("phase__thema", "projekttag")
        .prefetch_related("abschnitte")
        .order_by("phase__thema__reihenfolge", "phase__reihenfolge", "reihenfolge")
    )
    aktuelle: AktuelleWoche | None = None
    naechstes: KapitelHinweis | None = None
    for woche in wochen:
        kapitel = list(woche.abschnitte.all())
        if not kapitel:
            continue
        offen = next(((n, a) for n, a in enumerate(kapitel, start=1) if a.pk not in erledigt), None)
        if offen is None:
            continue
        projekttag = getattr(woche, "projekttag", None)
        aktuelle = AktuelleWoche(
            lektion_id=woche.pk,
            titel=woche.titel,
            woche=woche.woche,
            kapitel_erledigt=sum(1 for a in kapitel if a.pk in erledigt),
            kapitel_gesamt=len(kapitel),
            projekttag=projekttag.titel if projekttag else None,
        )
        naechstes = _hinweis(offen[1], offen[0])
        break

    zuletzt: KapitelHinweis | None = None
    letzter = (
        Fortschritt.objects.filter(nutzer=nutzer, abschnitt_id__in=erledigt)
        .select_related("abschnitt__lektion__phase__thema")
        .order_by("-erledigt_am")
        .first()
    )
    if letzter is not None and letzter.abschnitt is not None:
        position = list(letzter.abschnitt.lektion.abschnitte.values_list("pk", flat=True))
        zuletzt = _hinweis(letzter.abschnitt, position.index(letzter.abschnitt.pk) + 1)
    return Startstand(
        woche=aktuelle,
        woche_gesamt=WOCHEN_GESAMT,
        naechstes=naechstes,
        zuletzt=zuletzt,
        liegen_geblieben=erstelle_nachholen(nutzer, heute, lernstart).anzahl,
    )
