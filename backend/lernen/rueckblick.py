"""Rückblick am Kapitelstart (Backlog G5): kurze Fragen zum vorigen Kapitel.

Die Fragen stammen aus dem Quiz des vorigen Kapitels (in der Lernreihenfolge aktiver Themen).
Der Rückblick wird **nicht gespeichert** und ändert keinen Fortschritt; Wiederholung über Zeit
kommt mit dem Heimweg-Quiz (G6).
"""

import logging
import random
from collections.abc import Mapping
from dataclasses import dataclass

from lernen.models import Abschnitt, Frage
from lernen.services import FragenErgebnis, UngueltigeAbgabe, richtige_antwort_id

logger = logging.getLogger(__name__)

#: Anzahl der Fragen im Rückblick („eine Handvoll“).
RUECKBLICK_FRAGEN = 5


@dataclass(frozen=True)
class RueckblickErgebnis:
    """Auswertung eines Rückblicks.

    Attributes:
        punkte: Anzahl richtiger Antworten.
        max_punkte: Anzahl der beantworteten Fragen.
        fragen: Auswertung je Frage.
    """

    punkte: int
    max_punkte: int
    fragen: list[FragenErgebnis]


def vorheriges_kapitel(abschnitt: Abschnitt) -> Abschnitt | None:
    """Sucht das Kapitel vor `abschnitt` in der Lernreihenfolge aktiver Themen.

    Args:
        abschnitt: Das Kapitel, das der Lernende gleich beginnt.

    Returns:
        Das vorige Kapitel oder None beim ersten Kapitel.
    """
    ids = list(
        Abschnitt.objects.filter(lektion__phase__thema__aktiv=True)
        .order_by(
            "lektion__phase__thema__reihenfolge",
            "lektion__phase__reihenfolge",
            "lektion__reihenfolge",
            "reihenfolge",
        )
        .values_list("pk", flat=True)
    )
    if abschnitt.pk not in ids or ids.index(abschnitt.pk) == 0:
        return None
    return Abschnitt.objects.get(pk=ids[ids.index(abschnitt.pk) - 1])


def waehle_fragen(vorheriges: Abschnitt | None, anzahl: int = RUECKBLICK_FRAGEN) -> list[Frage]:
    """Wählt zufällig Fragen aus dem Quiz des vorigen Kapitels.

    Args:
        vorheriges: Das vorige Kapitel oder None.
        anzahl: Höchstzahl der Fragen.

    Returns:
        Bis zu `anzahl` Fragen mit vorgeladenen Antworten (leer ohne Quiz oder Fragen).
    """
    if vorheriges is None:
        return []
    fragen = list(Frage.objects.filter(quiz__abschnitt=vorheriges).prefetch_related("antworten"))
    return random.sample(fragen, min(anzahl, len(fragen)))  # noqa: S311 (kein Sicherheitszweck)


def werte_rueckblick_aus(abschnitt: Abschnitt, auswahl: Mapping[int, int]) -> RueckblickErgebnis:
    """Wertet die Antworten eines Rückblicks aus, ohne etwas zu speichern.

    Args:
        abschnitt: Das Kapitel, das der Lernende beginnt.
        auswahl: Zuordnung Frage-ID → gewählte Antwort-ID.

    Returns:
        Punkte und Auswertung je beantworteter Frage.

    Raises:
        UngueltigeAbgabe: Wenn nichts beantwortet wurde, eine Frage nicht zum vorigen Kapitel
            gehört oder eine Antwort nicht zur Frage passt.
    """
    if not auswahl:
        raise UngueltigeAbgabe("Es wurde keine Frage beantwortet.")
    vorheriges = vorheriges_kapitel(abschnitt)
    fragen = {
        frage.pk: frage
        for frage in Frage.objects.filter(quiz__abschnitt=vorheriges).prefetch_related("antworten")
    }
    fremde = set(auswahl) - set(fragen)
    if vorheriges is None or fremde:
        raise UngueltigeAbgabe(f"Fragen gehören nicht zum Rückblick: {sorted(fremde)}")
    ergebnisse: list[FragenErgebnis] = []
    for frage_id, gewaehlt in auswahl.items():
        frage = fragen[frage_id]
        if gewaehlt not in {a.pk for a in frage.antworten.all()}:
            raise UngueltigeAbgabe(f"Antwort {gewaehlt} gehört nicht zu Frage {frage_id}.")
        richtig = richtige_antwort_id(frage)
        ergebnisse.append(
            FragenErgebnis(
                frage_id=frage_id,
                gewaehlte_antwort_id=gewaehlt,
                richtige_antwort_id=richtig,
                ist_richtig=gewaehlt == richtig,
                erklaerung=frage.erklaerung,
            )
        )
    punkte = sum(1 for e in ergebnisse if e.ist_richtig)
    return RueckblickErgebnis(punkte=punkte, max_punkte=len(ergebnisse), fragen=ergebnisse)
