"""Jahresprojekt-Ansicht (Backlog G7): Gesamtsteckbrief, Bauteile, Freischaltung, Fortschritt.

Regeln (docs/ENTSCHEIDUNGEN.md, G7):

* Alle Bauteile sind **lesbar**. **Bearbeitbar** ist ein Bauteil erst, wenn das vorherige
  abgeschlossen ist (das erste immer). Abgeschlossene bleiben offen.
* Ein Bauteil schließt der Lernende selbst ab. Es gibt keine automatische oder KI-Bewertung.
* Projekttage lassen sich nur erledigen, wenn ihr Bauteil bearbeitbar ist.
* Der Fortschritt eines Bauteils zeigt, wie viele seiner Projekttage erledigt sind.
"""

from dataclasses import dataclass
from datetime import datetime

from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Count, Q

from lernen.models import (
    BauteilAbschluss,
    Jahresprojekt,
    Projektbauteil,
    Projekttag,
    ProjekttagErledigt,
)

STATUS_ABGESCHLOSSEN = "abgeschlossen"
STATUS_OFFEN = "offen"
STATUS_GESPERRT = "gesperrt"


class BauteilGesperrt(Exception):
    """Das Bauteil ist noch nicht bearbeitbar oder die Änderung würde die Reihenfolge brechen."""


@dataclass(frozen=True)
class BauteilStand:
    """Ein Bauteil mit Steckbrief und Stand des Nutzers.

    Attributes:
        id: ID des Bauteils.
        nummer: Position (ab 1).
        slug: Kennung.
        titel: Titel.
        ziel: Steckbrief: Ziel.
        sinn: Steckbrief: Sinn und Zweck.
        abdeckung: Welchen Teil des Gesamtprojekts das Bauteil abdeckt.
        zeit: Zeitschätzung.
        stufe: Stufe, in der es gebaut wird.
        status: `abgeschlossen`, `offen` (bearbeitbar) oder `gesperrt` (nur lesbar).
        bearbeitbar: Ob es bearbeitet werden darf.
        abgeschlossen_am: Zeitpunkt des Abschlusses oder None.
        projekttage_erledigt: Erledigte Projekttage des Bauteils.
        projekttage_gesamt: Alle Projekttage des Bauteils.
    """

    id: int
    nummer: int
    slug: str
    titel: str
    ziel: str
    sinn: str
    abdeckung: str
    zeit: str
    stufe: int
    status: str
    bearbeitbar: bool
    abgeschlossen_am: datetime | None
    projekttage_erledigt: int
    projekttage_gesamt: int


@dataclass(frozen=True)
class JahresprojektStand:
    """Gesamtsteckbrief mit allen Bauteilen.

    Attributes:
        titel: Titel des Projekts.
        ziel: Was am Ende entsteht.
        sinn: Sinn und Zweck.
        umfang: Was dazugehört und was nicht.
        abgeschlossen: Anzahl abgeschlossener Bauteile.
        gesamt: Anzahl aller Bauteile.
        bauteile: Alle Bauteile in Reihenfolge.
    """

    titel: str
    ziel: str
    sinn: str
    umfang: str
    abgeschlossen: int
    gesamt: int
    bauteile: list[BauteilStand]


def erstelle_stand(nutzer: User) -> JahresprojektStand | None:
    """Baut die Jahresprojekt-Ansicht für einen Nutzer.

    Args:
        nutzer: Der Nutzer.

    Returns:
        Den Stand oder None, wenn noch kein Jahresprojekt importiert ist.
    """
    projekt = Jahresprojekt.objects.first()
    if projekt is None:
        return None
    bauteile = list(
        Projektbauteil.objects.annotate(
            gesamt=Count("projekttage", distinct=True),
            erledigt=Count(
                "projekttage",
                filter=Q(projekttage__erledigt__nutzer=nutzer),
                distinct=True,
            ),
        )
    )
    abschluesse = dict(
        BauteilAbschluss.objects.filter(nutzer=nutzer).values_list("bauteil_id", "abgeschlossen_am")
    )
    liste: list[BauteilStand] = []
    vorheriges_fertig = True
    for nummer, bauteil in enumerate(bauteile, start=1):
        am = abschluesse.get(bauteil.pk)
        bearbeitbar = am is not None or vorheriges_fertig
        status = (
            STATUS_ABGESCHLOSSEN
            if am is not None
            else STATUS_OFFEN
            if bearbeitbar
            else STATUS_GESPERRT
        )
        liste.append(
            BauteilStand(
                id=bauteil.pk,
                nummer=nummer,
                slug=bauteil.slug,
                titel=bauteil.titel,
                ziel=bauteil.ziel,
                sinn=bauteil.sinn,
                abdeckung=bauteil.abdeckung,
                zeit=bauteil.zeit,
                stufe=bauteil.stufe,
                status=status,
                bearbeitbar=bearbeitbar,
                abgeschlossen_am=am,
                projekttage_erledigt=bauteil.erledigt,
                projekttage_gesamt=bauteil.gesamt,
            )
        )
        vorheriges_fertig = am is not None
    return JahresprojektStand(
        titel=projekt.titel,
        ziel=projekt.ziel,
        sinn=projekt.sinn,
        umfang=projekt.umfang,
        abgeschlossen=sum(1 for b in liste if b.status == STATUS_ABGESCHLOSSEN),
        gesamt=len(liste),
        bauteile=liste,
    )


def ist_bearbeitbar(nutzer: User, bauteil: Projektbauteil) -> bool:
    """Prüft, ob ein Bauteil bearbeitet werden darf.

    Args:
        nutzer: Der Nutzer.
        bauteil: Das Bauteil.

    Returns:
        True, wenn es das erste ist, bereits abgeschlossen ist oder das vorherige abgeschlossen ist.
    """
    if BauteilAbschluss.objects.filter(nutzer=nutzer, bauteil=bauteil).exists():
        return True
    vorheriges = Projektbauteil.objects.filter(reihenfolge__lt=bauteil.reihenfolge).last()
    if vorheriges is None:
        return True
    return BauteilAbschluss.objects.filter(nutzer=nutzer, bauteil=vorheriges).exists()


def setze_abschluss(nutzer: User, bauteil: Projektbauteil, abgeschlossen: bool) -> None:
    """Schließt ein Bauteil ab oder öffnet es wieder.

    Args:
        nutzer: Der Nutzer.
        bauteil: Das Bauteil.
        abgeschlossen: True zum Abschließen, False zum Wiederöffnen.

    Raises:
        BauteilGesperrt: Wenn das Bauteil noch nicht bearbeitbar ist oder beim Wiederöffnen ein
            späteres Bauteil schon abgeschlossen ist.
    """
    with transaction.atomic():
        if abgeschlossen:
            if not ist_bearbeitbar(nutzer, bauteil):
                raise BauteilGesperrt("Das vorherige Bauteil ist noch nicht abgeschlossen.")
            BauteilAbschluss.objects.get_or_create(nutzer=nutzer, bauteil=bauteil)
            return
        spaeter = BauteilAbschluss.objects.filter(
            nutzer=nutzer, bauteil__reihenfolge__gt=bauteil.reihenfolge
        ).exists()
        if spaeter:
            raise BauteilGesperrt("Ein späteres Bauteil ist schon abgeschlossen.")
        BauteilAbschluss.objects.filter(nutzer=nutzer, bauteil=bauteil).delete()


def setze_projekttag_erledigt(nutzer: User, projekttag: Projekttag, erledigt: bool) -> None:
    """Markiert einen Projekttag als erledigt oder nicht erledigt.

    Args:
        nutzer: Der Nutzer.
        projekttag: Der Projekttag.
        erledigt: Der gewünschte Zustand.

    Raises:
        BauteilGesperrt: Wenn sein Bauteil noch nicht bearbeitbar ist.
    """
    if projekttag.bauteil is not None and not ist_bearbeitbar(nutzer, projekttag.bauteil):
        raise BauteilGesperrt("Das Bauteil dieses Projekttags ist noch nicht freigeschaltet.")
    if erledigt:
        ProjekttagErledigt.objects.get_or_create(nutzer=nutzer, projekttag=projekttag)
    else:
        ProjekttagErledigt.objects.filter(nutzer=nutzer, projekttag=projekttag).delete()
