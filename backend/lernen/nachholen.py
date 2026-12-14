"""Bereich „Nachholen“ (Backlog G5): Was war schon dran und ist noch nicht erledigt?

Es gibt **kein automatisches Kürzen und keine Pufferwochen** (docs/ENTSCHEIDUNGEN.md, 12.12.2026).
Der Plan bleibt fest, Liegengebliebenes wird nur gezählt und aufgelistet.

Regel: Die Wochen (Lektionen aktiver Themen) folgen einander in der Lernreihenfolge, eine pro
Kalenderwoche. Woche 1 ist die Woche des Lernstarts. Kapitel *n* einer Woche ist am *n*-ten
Wochentag dran (ab Kapitel 5 am Freitag, dem Projekttag), frühestens am ersten Lerntag. Beginnt
der Lernstart mitten in der Woche, sind die ersten Kapitel deshalb alle am Lernstart dran. Ein
Kapitel zählt als „nachholen“, wenn sein Tag vorbei und es nicht erledigt ist (gelesen und
Quiz abgegeben).
"""

from dataclasses import dataclass
from datetime import date, timedelta

from django.contrib.auth.models import User

from lernen.models import Abschnitt
from lernen.wochenplan import erledigte_abschnitte, montag_der_woche

#: Lerntage pro Woche (Montag bis Freitag).
LERNTAGE_PRO_WOCHE = 5
#: Höchstzahl der einzeln aufgeführten Einträge (die Gesamtzahl steht immer daneben).
MAX_NACHHOLEN = 20


@dataclass(frozen=True)
class NachholEintrag:
    """Ein Kapitel, das schon dran war und noch nicht erledigt ist.

    Attributes:
        abschnitt_id: ID des Kapitels.
        lektion_id: ID der Woche, zu der das Kapitel gehört.
        nummer: Nummer des Kapitels innerhalb der Woche (ab 1).
        titel: Titel des Kapitels.
        woche_titel: Titel der Woche.
        thema_titel: Titel des Themas.
        faellig_am: Der Lerntag, an dem das Kapitel dran war.
    """

    abschnitt_id: int
    lektion_id: int
    nummer: int
    titel: str
    woche_titel: str
    thema_titel: str
    faellig_am: date


@dataclass(frozen=True)
class NachholListe:
    """Die Nachhol-Liste mit Gesamtzahl.

    Attributes:
        anzahl: Alle liegengebliebenen Kapitel.
        eintraege: Die ältesten davon, höchstens `MAX_NACHHOLEN`.
    """

    anzahl: int
    eintraege: list[NachholEintrag]


def _erster_lerntag(lernstart: date) -> date:
    """Gibt den ersten Lerntag ab dem Lernstart zurück (Wochenende rückt auf Montag vor).

    Args:
        lernstart: Erster Tag des Plans.

    Returns:
        Den Lernstart selbst oder den folgenden Montag, wenn er auf ein Wochenende fällt.
    """
    tag = lernstart
    while tag.weekday() >= LERNTAGE_PRO_WOCHE:
        tag += timedelta(days=1)
    return tag


def faelligkeit(woche: int, nummer: int, lernstart: date) -> date:
    """Berechnet den Tag, an dem ein Kapitel dran ist.

    Args:
        woche: Index der Woche in der Lernreihenfolge (0 = Woche des Lernstarts).
        nummer: Nummer des Kapitels in der Woche (ab 1).
        lernstart: Erster Tag des Plans.

    Returns:
        Den Wochentag `nummer` (höchstens Freitag) der Woche, frühestens der erste Lerntag.
    """
    montag = montag_der_woche(lernstart) + timedelta(weeks=woche)
    tag = montag + timedelta(days=min(nummer, LERNTAGE_PRO_WOCHE) - 1)
    return max(tag, _erster_lerntag(lernstart))


def erstelle_nachholen(nutzer: User, heute: date, lernstart: date) -> NachholListe:
    """Listet die Kapitel, die schon dran waren und noch nicht erledigt sind.

    Args:
        nutzer: Der angemeldete Nutzer.
        heute: Das heutige Datum. Das Kapitel von heute zählt noch nicht als liegengeblieben.
        lernstart: Erster Tag des Plans.

    Returns:
        Gesamtzahl und die ältesten Einträge. Vor dem Lernstart ist die Liste leer.
    """
    if heute <= _erster_lerntag(lernstart):
        return NachholListe(0, [])
    erledigt = erledigte_abschnitte(nutzer)
    abfrage = (
        Abschnitt.objects.filter(lektion__phase__thema__aktiv=True)
        .select_related("lektion__phase__thema")
        .defer("inhalt")
        .order_by(
            "lektion__phase__thema__reihenfolge",
            "lektion__phase__reihenfolge",
            "lektion__reihenfolge",
            "reihenfolge",
        )
    )
    eintraege: list[NachholEintrag] = []
    anzahl = 0
    woche = -1
    aktuelle_lektion: int | None = None
    nummer = 0
    for kapitel in abfrage:
        if kapitel.lektion_id != aktuelle_lektion:
            aktuelle_lektion = kapitel.lektion_id
            woche += 1
            nummer = 0
        nummer += 1
        faellig = faelligkeit(woche, nummer, lernstart)
        if faellig >= heute:
            break
        if kapitel.pk in erledigt:
            continue
        anzahl += 1
        if len(eintraege) < MAX_NACHHOLEN:
            eintraege.append(
                NachholEintrag(
                    abschnitt_id=kapitel.pk,
                    lektion_id=kapitel.lektion_id,
                    nummer=nummer,
                    titel=kapitel.titel,
                    woche_titel=kapitel.lektion.titel,
                    thema_titel=kapitel.lektion.phase.thema.titel,
                    faellig_am=faellig,
                )
            )
    return NachholListe(anzahl, eintraege)
