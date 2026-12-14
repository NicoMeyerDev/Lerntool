"""Tests für die Auswertung (Backlog G9): Wochenzusammenfassung und Lernprotokoll.

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

from datetime import date, datetime
from typing import Any

import pytest
from django.contrib.auth.models import User
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from lernen import models as m
from tests.fabrik import Inhalte

pytestmark = pytest.mark.django_db

#: Ein Mittwoch; seine Woche geht vom 06.04. bis 12.04.2027.
MITTWOCH = date(2027, 4, 7)


def zeit(tag: date, stunde: int = 12) -> datetime:
    """Gibt einen zeitzonenbewussten Zeitpunkt an einem Tag zurück.

    Args:
        tag: Das Datum.
        stunde: Die Uhrzeit (volle Stunde).

    Returns:
        Den Zeitpunkt in der aktuellen Zeitzone.
    """
    return timezone.make_aware(datetime(tag.year, tag.month, tag.day, stunde))


def setze_zeit(eintrag: m.Fortschritt, tag: date) -> None:
    """Setzt `erledigt_am` auf einen Tag (das Feld wird sonst automatisch gesetzt).

    Args:
        eintrag: Der Fortschritts-Eintrag.
        tag: Der gewünschte Tag.
    """
    m.Fortschritt.objects.filter(pk=eintrag.pk).update(erledigt_am=zeit(tag))


def lies(nutzer: User, inhalte: Inhalte, tag: date) -> None:
    """Legt einen gelesenen Abschnitt am gegebenen Tag an.

    Args:
        nutzer: Der Nutzer.
        inhalte: Die Test-Inhalte.
        tag: Tag der Bearbeitung.
    """
    eintrag = m.Fortschritt.objects.create(nutzer=nutzer, abschnitt=inhalte.abschnitt)
    setze_zeit(eintrag, tag)


def quiz(nutzer: User, inhalte: Inhalte, tag: date, punkte: int, maximal: int) -> None:
    """Legt ein abgegebenes Quiz mit Ergebnis an.

    Args:
        nutzer: Der Nutzer.
        inhalte: Die Test-Inhalte.
        tag: Tag der Abgabe.
        punkte: Erreichte Punkte.
        maximal: Mögliche Punkte.
    """
    eintrag = m.Fortschritt.objects.create(
        nutzer=nutzer, quiz=inhalte.quiz, punkte=punkte, max_punkte=maximal
    )
    setze_zeit(eintrag, tag)


def woche(client: APIClient, datum: str) -> Any:
    """Ruft die Wochenzusammenfassung ab.

    Args:
        client: Angemeldeter Client.
        datum: Datum als Text.

    Returns:
        Den JSON-Inhalt.
    """
    antwort = client.get(reverse("auswertung-woche"), {"datum": datum})
    assert antwort.status_code == 200
    return antwort.json()


def protokoll(client: APIClient, monat: str) -> Any:
    """Ruft das Lernprotokoll ab.

    Args:
        client: Angemeldeter Client.
        monat: Monat als `JJJJ-MM`.

    Returns:
        Den JSON-Inhalt.
    """
    antwort = client.get(reverse("auswertung-protokoll"), {"monat": monat})
    assert antwort.status_code == 200
    return antwort.json()


# --- Woche ---------------------------------------------------------------------


def test_woche_zaehlt_nur_die_gewaehlte_woche(
    client_angemeldet: APIClient, nutzer: User, inhalte: Inhalte
) -> None:
    """Zahlen stammen aus Montag bis Sonntag; Einträge davor und danach zählen nicht."""
    lies(nutzer, inhalte, date(2027, 4, 6))
    quiz(nutzer, inhalte, date(2027, 4, 12), 3, 4)
    quiz_vorwoche = m.Fortschritt.objects.create(
        nutzer=nutzer, test=inhalte.test, punkte=1, max_punkte=4
    )
    setze_zeit(quiz_vorwoche, date(2027, 4, 5))

    daten = woche(client_angemeldet, "2027-04-07")

    assert (daten["woche_start"], daten["woche_ende"]) == ("2027-04-05", "2027-04-11")
    assert (daten["abschnitte_gelesen"], daten["quizze_bearbeitet"]) == (1, 0)
    assert daten["tests_bearbeitet"] == 1
    assert daten["trefferquote_prozent"] == 25


def test_woche_sonntag_gehoert_zur_woche_davor(
    client_angemeldet: APIClient, nutzer: User, inhalte: Inhalte
) -> None:
    """Ein Eintrag am Sonntag zählt zur Woche, die Montag davor begann."""
    quiz(nutzer, inhalte, date(2027, 4, 11), 2, 2)

    assert woche(client_angemeldet, "2027-04-05")["quizze_bearbeitet"] == 1
    assert woche(client_angemeldet, "2027-04-12")["quizze_bearbeitet"] == 0


def test_woche_ohne_ergebnisse_hat_keine_trefferquote(client_angemeldet: APIClient) -> None:
    """Ohne Quiz und Test gibt es kein Ergebnis statt 0 Prozent."""
    assert woche(client_angemeldet, "2027-04-07")["trefferquote_prozent"] is None


def test_woche_zaehlt_projekttage(
    client_angemeldet: APIClient, nutzer: User, inhalte: Inhalte
) -> None:
    """Erledigte Projekttage der Woche werden gezählt."""
    tag = m.Projekttag.objects.create(lektion=inhalte.lektion, titel="Fr", beschreibung="B")
    erledigt = m.ProjekttagErledigt.objects.create(nutzer=nutzer, projekttag=tag)
    m.ProjekttagErledigt.objects.filter(pk=erledigt.pk).update(erledigt_am=zeit(date(2027, 4, 9)))

    assert woche(client_angemeldet, "2027-04-07")["projekttage_erledigt"] == 1


def test_woche_gilt_je_nutzer(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Einträge anderer Nutzer zählen nicht."""
    fremder = User.objects.create_user(username="fremd", password="geheim-123")
    lies(fremder, inhalte, MITTWOCH)

    assert woche(client_angemeldet, "2027-04-07")["abschnitte_gelesen"] == 0


@override_settings(LERNSTART=date(2027, 4, 1))
def test_liegen_geblieben_nur_in_laufender_woche(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Für vergangene Wochen steht kein Wert, für die laufende die Nachhol-Zahl."""
    heute = timezone.localdate()
    laufend = woche(client_angemeldet, heute.isoformat())
    alt = woche(client_angemeldet, "2027-04-07") if heute > date(2027, 4, 12) else None

    assert isinstance(laufend["liegen_geblieben"], int)
    if alt is not None:
        assert alt["liegen_geblieben"] is None


def test_texte_speichern_und_ueberschreiben(client_angemeldet: APIClient) -> None:
    """Texte werden je Woche gespeichert, bereinigt und beim erneuten Speichern ersetzt."""
    url = reverse("auswertung-woche")
    erste = client_angemeldet.put(
        f"{url}?datum=2027-04-07",
        {"lief_gut": "  Arrays  ", "lief_schlecht": "Zeit", "eigener_satz": "Weiter so"},
        format="json",
    )
    zweite = client_angemeldet.put(
        f"{url}?datum=2027-04-09", {"lief_gut": "Funktionen"}, format="json"
    )

    assert erste.status_code == 200
    assert erste.json()["lief_gut"] == "Arrays"
    assert zweite.json()["lief_gut"] == "Funktionen"
    assert zweite.json()["lief_schlecht"] == ""
    assert m.Wochenrueckblick.objects.count() == 1
    assert woche(client_angemeldet, "2027-04-05")["eigener_satz"] == ""


def test_texte_je_nutzer_getrennt(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Texte eines anderen Nutzers sind nicht sichtbar."""
    fremder = User.objects.create_user(username="fremd", password="geheim-123")
    m.Wochenrueckblick.objects.create(
        nutzer=fremder, woche_start=date(2027, 4, 5), lief_gut="geheim"
    )

    assert woche(client_angemeldet, "2027-04-07")["lief_gut"] == ""


def test_zu_langer_text_ist_400(client_angemeldet: APIClient) -> None:
    """Mehr als 2000 Zeichen werden abgelehnt."""
    antwort = client_angemeldet.put(
        reverse("auswertung-woche"), {"lief_gut": "x" * 2001}, format="json"
    )

    assert antwort.status_code == 400
    assert not m.Wochenrueckblick.objects.exists()


@pytest.mark.parametrize("datum", ["morgen", "2027-13-01", "1999-01-01", "2101-01-01"])
def test_ungueltiges_datum_ist_400(client_angemeldet: APIClient, datum: str) -> None:
    """Ungültige oder unplausible Daten ergeben 400, bei GET und PUT."""
    url = reverse("auswertung-woche")

    assert client_angemeldet.get(url, {"datum": datum}).status_code == 400
    assert client_angemeldet.put(f"{url}?datum={datum}", {}, format="json").status_code == 400


def test_anmeldung_noetig() -> None:
    """Ohne Anmeldung gibt es 401."""
    client = APIClient()

    assert client.get(reverse("auswertung-woche")).status_code == 401
    assert client.get(reverse("auswertung-protokoll")).status_code == 401


# --- Lernprotokoll ----------------------------------------------------------------


def test_protokoll_listet_bearbeitetes_ziele_und_verbesserung(
    client_angemeldet: APIClient, nutzer: User, inhalte: Inhalte
) -> None:
    """Gelesenes, gute und schwache Ergebnisse landen in den richtigen Listen mit Beleg."""
    lies(nutzer, inhalte, date(2027, 4, 7))
    quiz(nutzer, inhalte, date(2027, 4, 8), 4, 5)
    schwach = m.Fortschritt.objects.create(nutzer=nutzer, test=inhalte.test, punkte=1, max_punkte=4)
    setze_zeit(schwach, date(2027, 4, 9))

    daten = protokoll(client_angemeldet, "2027-04")

    assert daten["bearbeitet"] == [
        {
            "thema": "PHP/Laravel",
            "woche": "Arrays",
            "kapitel": "Was ist ein Array?",
            "am": "2027-04-07",
        }
    ]
    assert daten["erreicht"] == [
        {"titel": "Quiz: Was ist ein Array?", "beleg": "4 von 5 Punkten", "am": "2027-04-08"}
    ]
    assert daten["verbesserung"] == [
        {"titel": "Test: Arrays", "beleg": "1 von 4 Punkten", "am": "2027-04-09"}
    ]


def test_protokoll_schwelle_70_prozent(
    client_angemeldet: APIClient, nutzer: User, inhalte: Inhalte
) -> None:
    """Genau 70 Prozent gelten als erreicht, knapp darunter nicht."""
    quiz(nutzer, inhalte, date(2027, 4, 8), 7, 10)
    daten = protokoll(client_angemeldet, "2027-04")
    assert len(daten["erreicht"]) == 1

    m.Fortschritt.objects.all().delete()
    quiz(nutzer, inhalte, date(2027, 4, 8), 69, 100)
    daten = protokoll(client_angemeldet, "2027-04")
    assert (len(daten["erreicht"]), len(daten["verbesserung"])) == (0, 1)


def test_protokoll_monatsgrenzen(
    client_angemeldet: APIClient, nutzer: User, inhalte: Inhalte
) -> None:
    """Einträge am Monatsletzten und -ersten gehören zum jeweiligen Monat."""
    lies(nutzer, inhalte, date(2027, 4, 30))
    zweiter = m.Fortschritt.objects.create(nutzer=nutzer, quiz=inhalte.quiz, punkte=1, max_punkte=1)
    setze_zeit(zweiter, date(2027, 5, 1))

    assert len(protokoll(client_angemeldet, "2027-04")["bearbeitet"]) == 1
    mai = protokoll(client_angemeldet, "2027-05")
    assert (len(mai["bearbeitet"]), len(mai["erreicht"])) == (0, 1)


def test_protokoll_dezember_laeuft_ins_naechste_jahr(
    client_angemeldet: APIClient, nutzer: User, inhalte: Inhalte
) -> None:
    """Dezember endet am 31.12. und nicht am Monatsende des falschen Jahres."""
    lies(nutzer, inhalte, date(2027, 12, 31))

    assert len(protokoll(client_angemeldet, "2027-12")["bearbeitet"]) == 1
    assert len(protokoll(client_angemeldet, "2028-01")["bearbeitet"]) == 0


def test_protokoll_projekttag_und_bauteil_als_ziel(
    client_angemeldet: APIClient, nutzer: User, inhalte: Inhalte
) -> None:
    """Erledigte Projekttage und abgeschlossene Bauteile erscheinen mit Beleg."""
    tag = m.Projekttag.objects.create(lektion=inhalte.lektion, titel="Freitag", beschreibung="B")
    pt = m.ProjekttagErledigt.objects.create(nutzer=nutzer, projekttag=tag)
    m.ProjekttagErledigt.objects.filter(pk=pt.pk).update(erledigt_am=zeit(date(2027, 4, 9)))
    teil = m.Projektbauteil.objects.create(
        slug="t", titel="Teil", ziel="z", sinn="s", abdeckung="a", zeit="w", stufe=1, reihenfolge=1
    )
    bt = m.BauteilAbschluss.objects.create(nutzer=nutzer, bauteil=teil)
    m.BauteilAbschluss.objects.filter(pk=bt.pk).update(abgeschlossen_am=zeit(date(2027, 4, 10)))

    titel = [e["titel"] for e in protokoll(client_angemeldet, "2027-04")["erreicht"]]

    assert titel == ["Projekttag: Freitag", "Bauteil abgeschlossen: Teil"]


def test_protokoll_leerer_monat(client_angemeldet: APIClient) -> None:
    """Ein Monat ohne Eintrag ergibt leere Listen."""
    daten = protokoll(client_angemeldet, "2027-06")

    assert (daten["bearbeitet"], daten["erreicht"], daten["verbesserung"]) == ([], [], [])
    assert (daten["jahr"], daten["monat"]) == (2027, 6)


@override_settings(LERNSTART=date(2027, 4, 1))
def test_protokoll_liegen_geblieben_nur_im_laufenden_monat(client_angemeldet: APIClient) -> None:
    """Der Wert erscheint nur für den heutigen Monat."""
    heute = timezone.localdate()
    laufend = protokoll(client_angemeldet, f"{heute.year:04d}-{heute.month:02d}")
    anderer = date(heute.year - 1, heute.month, 1)
    vergangen = protokoll(client_angemeldet, f"{anderer.year:04d}-{anderer.month:02d}")

    assert isinstance(laufend["liegen_geblieben"], int)
    assert vergangen["liegen_geblieben"] is None


@pytest.mark.parametrize("monat", ["2027", "2027-13", "2027-00", "abc-de", "1999-01", "2027-1-1"])
def test_protokoll_ungueltiger_monat_ist_400(client_angemeldet: APIClient, monat: str) -> None:
    """Ungültige Monatsangaben ergeben 400."""
    antwort = client_angemeldet.get(reverse("auswertung-protokoll"), {"monat": monat})

    assert antwort.status_code == 400


def test_protokoll_ohne_angabe_nutzt_laufenden_monat(client_angemeldet: APIClient) -> None:
    """Ohne Parameter wird der laufende Monat geliefert."""
    heute = timezone.localdate()

    daten = client_angemeldet.get(reverse("auswertung-protokoll")).json()

    assert (daten["jahr"], daten["monat"]) == (heute.year, heute.month)


def test_protokoll_je_nutzer(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Fortschritt anderer Nutzer taucht nicht auf."""
    fremder = User.objects.create_user(username="fremd", password="geheim-123")
    lies(fremder, inhalte, MITTWOCH)

    assert protokoll(client_angemeldet, "2027-04")["bearbeitet"] == []
