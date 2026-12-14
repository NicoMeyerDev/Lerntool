"""Heimweg-Quiz mit Leitner-Karteikasten (Backlog G6).

Regeln (docs/ENTSCHEIDUNGEN.md, G6):

* Eine Runde hat 15 bis 20 Multiple-Choice-Fragen (Standard 15).
* Fünf Fächer mit den Abständen 1, 3, 7, 14 und 30 Tagen. Richtig: ein Fach höher (Fach 5 bleibt).
  Falsch: zurück in Fach 1. Die Karte ist nach dem Abstand ihres **neuen** Fachs wieder fällig.
* Eine Runde nimmt zuerst fällige Karten (niedrige Fächer, älteste zuerst), dann neue Fragen.
  Neue Fragen kommen nur aus Kapiteln, die der Lernende gelesen hat, und aus Tests, die er
  abgegeben hat (Voraussetzungsregel: nur, was vorher gelernt wurde).
* Die Trefferserie zählt nur innerhalb einer Runde.
* Die Statistik fasst die Treffer je Thema zusammen.
"""

import logging
import random
from dataclasses import dataclass
from datetime import date, timedelta

from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Count, Max, Q
from django.utils import timezone

from lernen.models import (
    LEITNER_FAECHER,
    Antwort,
    Fortschritt,
    Frage,
    HeimwegFrage,
    HeimwegRunde,
    Karteikarte,
    Thema,
)
from lernen.services import UngueltigeAbgabe, richtige_antwort_id

logger = logging.getLogger(__name__)

#: Abstand in Tagen je Fach (Index 0 = Fach 1).
INTERVALLE_TAGE = (1, 3, 7, 14, 30)
#: Fragen je Runde: Standard sowie erlaubte Grenzen.
RUNDE_STANDARD = 15
RUNDE_MIN = 15
RUNDE_MAX = 20


class KeineFragen(Exception):
    """Es gibt gerade keine Frage, die in eine Runde passt (nichts fällig, nichts Neues)."""


def naechstes_fach(fach: int, richtig: bool) -> int:
    """Bestimmt das Fach nach einer Antwort.

    Args:
        fach: Das bisherige Fach (1 bis 5).
        richtig: Ob die Antwort richtig war.

    Returns:
        Bei richtig das nächsthöhere Fach (höchstens 5), bei falsch Fach 1.
    """
    return min(fach + 1, LEITNER_FAECHER) if richtig else 1


def faellig_am(fach: int, heute: date) -> date:
    """Berechnet, wann eine Karte im Fach wieder dran ist.

    Args:
        fach: Das Fach (1 bis 5).
        heute: Der Tag der Antwort.

    Returns:
        Heute plus den Abstand des Fachs.
    """
    return heute + timedelta(days=INTERVALLE_TAGE[fach - 1])


def _gueltige_fragen() -> Q:
    """Bedingung für Fragen, die im Heimweg-Quiz erlaubt sind.

    Returns:
        Die Frage gehört zu einem Quiz oder Test eines aktiven Themas.
    """
    return Q(
        Q(quiz__abschnitt__lektion__phase__thema__aktiv=True)
        | Q(test__lektion__phase__thema__aktiv=True)
    )


def _freigeschaltete_neue_fragen(nutzer: User, ausgeschlossen: set[int]) -> list[int]:
    """Sucht Fragen, die noch nie beantwortet wurden und zum Gelernten gehören.

    Args:
        nutzer: Der Nutzer.
        ausgeschlossen: Fragen, die nicht infrage kommen (bereits mit Karte oder gewählt).

    Returns:
        Die Frage-IDs in Lernreihenfolge.
    """
    gelesen = Fortschritt.objects.filter(nutzer=nutzer, abschnitt__isnull=False).values("abschnitt")
    getestet = Fortschritt.objects.filter(nutzer=nutzer, test__isnull=False).values("test")
    fragen = (
        Frage.objects.filter(_gueltige_fragen())
        .filter(Q(quiz__abschnitt__in=gelesen) | Q(test__in=getestet))
        .annotate(
            richtige=Count("antworten", filter=Q(antworten__ist_richtig=True)),
            alle=Count("antworten"),
        )
        .filter(richtige=1, alle__gte=2)
        .exclude(pk__in=ausgeschlossen)
        .order_by(
            "quiz__abschnitt__lektion__phase__thema__reihenfolge",
            "quiz__abschnitt__lektion__phase__reihenfolge",
            "quiz__abschnitt__lektion__reihenfolge",
            "quiz__abschnitt__reihenfolge",
            "reihenfolge",
            "pk",
        )
    )
    return list(fragen.values_list("pk", flat=True))


def starte_runde(nutzer: User, heute: date, anzahl: int = RUNDE_STANDARD) -> HeimwegRunde:
    """Startet eine Runde mit fälligen und neuen Fragen.

    Args:
        nutzer: Der Nutzer.
        heute: Das heutige Datum (bestimmt, was fällig ist).
        anzahl: Gewünschte Zahl der Fragen (15 bis 20). Gibt es weniger passende, wird die
            Runde kürzer.

    Returns:
        Die neue Runde mit ihren Fragen in zufälliger Reihenfolge.

    Raises:
        ValueError: Wenn `anzahl` außerhalb von 15 bis 20 liegt.
        KeineFragen: Wenn weder etwas fällig noch etwas Neues freigeschaltet ist.
    """
    if not RUNDE_MIN <= anzahl <= RUNDE_MAX:
        raise ValueError(f"Eine Runde hat {RUNDE_MIN} bis {RUNDE_MAX} Fragen.")
    faellig = list(
        Karteikarte.objects.filter(nutzer=nutzer, faellig_am__lte=heute)
        .filter(_gueltige_fragen_fuer_karten())
        .order_by("fach", "faellig_am", "pk")
        .values_list("frage_id", flat=True)[:anzahl]
    )
    gewaehlt = list(faellig)
    if len(gewaehlt) < anzahl:
        bekannt = set(Karteikarte.objects.filter(nutzer=nutzer).values_list("frage_id", flat=True))
        neu = _freigeschaltete_neue_fragen(nutzer, bekannt | set(gewaehlt))
        gewaehlt += neu[: anzahl - len(gewaehlt)]
    if not gewaehlt:
        raise KeineFragen("Gerade ist nichts fällig und nichts Neues freigeschaltet.")
    random.shuffle(gewaehlt)  # noqa: S311 (kein Sicherheitszweck)
    with transaction.atomic():
        runde = HeimwegRunde.objects.create(nutzer=nutzer)
        HeimwegFrage.objects.bulk_create(
            HeimwegFrage(runde=runde, frage_id=frage_id, reihenfolge=nr)
            for nr, frage_id in enumerate(gewaehlt, start=1)
        )
    return runde


def _gueltige_fragen_fuer_karten() -> Q:
    """Wie `_gueltige_fragen`, aber über das Feld `frage` der Karteikarte.

    Returns:
        Bedingung auf aktive Themen.
    """
    return Q(frage__quiz__abschnitt__lektion__phase__thema__aktiv=True) | Q(
        frage__test__lektion__phase__thema__aktiv=True
    )


@dataclass(frozen=True)
class AntwortErgebnis:
    """Ergebnis einer beantworteten Frage der Runde.

    Attributes:
        ist_richtig: Ob die Antwort richtig war.
        richtige_antwort_id: ID der richtigen Antwort.
        erklaerung: Begründung der Lösung.
        fach: Das Fach der Karte nach dieser Antwort.
        faellig_am: Wann die Karte wieder dran ist.
        serie: Aktuelle Trefferserie der Runde.
        beste_serie: Längste Serie der Runde.
        beantwortet: Wie viele Fragen der Runde beantwortet sind.
        gesamt: Wie viele Fragen die Runde hat.
        beendet: Ob die Runde damit abgeschlossen ist.
        richtige: Richtige Antworten der Runde bisher.
    """

    ist_richtig: bool
    richtige_antwort_id: int | None
    erklaerung: str
    fach: int
    faellig_am: date
    serie: int
    beste_serie: int
    beantwortet: int
    gesamt: int
    beendet: bool
    richtige: int


def beantworte(runde: HeimwegRunde, frage_id: int, antwort_id: int, heute: date) -> AntwortErgebnis:
    """Wertet eine Antwort aus und verschiebt die Karte im Karteikasten.

    Args:
        runde: Die laufende Runde.
        frage_id: ID der beantworteten Frage.
        antwort_id: ID der gewählten Antwort.
        heute: Das heutige Datum.

    Returns:
        Ergebnis mit Lösung, neuem Fach, Serie und Stand der Runde.

    Raises:
        UngueltigeAbgabe: Wenn die Frage nicht zur Runde gehört, schon beantwortet ist, die
            Runde beendet ist oder die Antwort nicht zur Frage gehört.
    """
    with transaction.atomic():
        sperre = HeimwegRunde.objects.select_for_update().get(pk=runde.pk)
        if sperre.beendet_am is not None:
            raise UngueltigeAbgabe("Die Runde ist schon beendet.")
        eintrag = (
            HeimwegFrage.objects.select_related("frage")
            .filter(runde=sperre, frage_id=frage_id)
            .first()
        )
        if eintrag is None:
            raise UngueltigeAbgabe("Diese Frage gehört nicht zur Runde.")
        if eintrag.ist_richtig is not None:
            raise UngueltigeAbgabe("Diese Frage ist in der Runde schon beantwortet.")
        antwort = Antwort.objects.filter(pk=antwort_id, frage_id=frage_id).first()
        if antwort is None:
            raise UngueltigeAbgabe("Die Antwort gehört nicht zu dieser Frage.")
        frage = Frage.objects.prefetch_related("antworten").get(pk=frage_id)
        richtig_id = richtige_antwort_id(frage)
        richtig = antwort.pk == richtig_id

        eintrag.gewaehlte_antwort = antwort
        eintrag.ist_richtig = richtig
        eintrag.save(update_fields=["gewaehlte_antwort", "ist_richtig"])

        karte, neu = Karteikarte.objects.select_for_update().get_or_create(
            nutzer=sperre.nutzer, frage=frage, defaults={"fach": 1, "faellig_am": heute}
        )
        karte.fach = naechstes_fach(karte.fach, richtig)
        karte.faellig_am = faellig_am(karte.fach, heute)
        if richtig:
            karte.richtig += 1
        else:
            karte.falsch += 1
        karte.save()

        sperre.serie = sperre.serie + 1 if richtig else 0
        sperre.beste_serie = max(sperre.beste_serie, sperre.serie)
        stand = sperre.eintraege.aggregate(
            gesamt=Count("pk"),
            beantwortet=Count("pk", filter=Q(ist_richtig__isnull=False)),
            richtige=Count("pk", filter=Q(ist_richtig=True)),
        )
        beendet = stand["beantwortet"] == stand["gesamt"]
        if beendet:
            sperre.beendet_am = timezone.now()
        sperre.save()
    return AntwortErgebnis(
        ist_richtig=richtig,
        richtige_antwort_id=richtig_id,
        erklaerung=frage.erklaerung,
        fach=karte.fach,
        faellig_am=karte.faellig_am,
        serie=sperre.serie,
        beste_serie=sperre.beste_serie,
        beantwortet=stand["beantwortet"],
        gesamt=stand["gesamt"],
        beendet=beendet,
        richtige=stand["richtige"],
    )


@dataclass(frozen=True)
class ThemaStatistik:
    """Trefferquote und Kartenstand eines Themas.

    Attributes:
        slug: Kennung des Themas.
        titel: Titel des Themas.
        richtig: Richtige Antworten insgesamt.
        falsch: Falsche Antworten insgesamt.
        trefferquote_prozent: Anteil richtiger Antworten in Prozent (None ohne Antworten).
        karten_je_fach: Anzahl der Karten in Fach 1 bis 5.
        faellig: Karten, die heute oder früher fällig sind.
    """

    slug: str
    titel: str
    richtig: int
    falsch: int
    trefferquote_prozent: int | None
    karten_je_fach: list[int]
    faellig: int


@dataclass(frozen=True)
class HeimwegStatistik:
    """Statistik des Heimweg-Quiz.

    Attributes:
        faellig: Alle heute oder früher fälligen Karten.
        runden_beendet: Anzahl beendeter Runden.
        beste_serie: Längste Trefferserie einer Runde.
        themen: Statistik je aktivem Thema.
    """

    faellig: int
    runden_beendet: int
    beste_serie: int
    themen: list[ThemaStatistik]


def erstelle_statistik(nutzer: User, heute: date) -> HeimwegStatistik:
    """Fasst Treffer, Fächer und Fälliges je Thema zusammen.

    Args:
        nutzer: Der Nutzer.
        heute: Das heutige Datum (bestimmt, was fällig ist).

    Returns:
        Die Statistik. Pausierte Themen fehlen.
    """
    je_thema: dict[int, list[tuple[int, date, int, int]]] = {}
    for fach, faellig, richtig, falsch, quiz_thema, test_thema in Karteikarte.objects.filter(
        nutzer=nutzer
    ).values_list(
        "fach",
        "faellig_am",
        "richtig",
        "falsch",
        "frage__quiz__abschnitt__lektion__phase__thema_id",
        "frage__test__lektion__phase__thema_id",
    ):
        thema_id = quiz_thema if quiz_thema is not None else test_thema
        je_thema.setdefault(thema_id, []).append((fach, faellig, richtig, falsch))
    themen: list[ThemaStatistik] = []
    for thema in Thema.objects.filter(aktiv=True):
        eigene = je_thema.get(thema.pk, [])
        richtig_summe = sum(k[2] for k in eigene)
        falsch_summe = sum(k[3] for k in eigene)
        antworten = richtig_summe + falsch_summe
        themen.append(
            ThemaStatistik(
                slug=thema.slug,
                titel=thema.titel,
                richtig=richtig_summe,
                falsch=falsch_summe,
                trefferquote_prozent=(
                    round(richtig_summe / antworten * 100) if antworten else None
                ),
                karten_je_fach=[
                    sum(1 for k in eigene if k[0] == fach) for fach in range(1, LEITNER_FAECHER + 1)
                ],
                faellig=sum(1 for k in eigene if k[1] <= heute),
            )
        )
    eigene_runden = HeimwegRunde.objects.filter(nutzer=nutzer)
    beste = eigene_runden.aggregate(beste=Max("beste_serie"))["beste"] or 0
    return HeimwegStatistik(
        faellig=sum(t.faellig for t in themen),
        runden_beendet=eigene_runden.filter(beendet_am__isnull=False).count(),
        beste_serie=beste,
        themen=themen,
    )
