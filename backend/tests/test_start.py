"""Tests für den Startstand (`GET /api/start/`).

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

import pytest
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient

from lernen import models as m
from tests.fabrik import Inhalte

pytestmark = pytest.mark.django_db


def start(client: APIClient) -> dict[str, object]:
    """Ruft den Startstand ab.

    Args:
        client: Angemeldeter Client.

    Returns:
        Den JSON-Inhalt.
    """
    antwort = client.get(reverse("start"))
    assert antwort.status_code == 200
    return dict(antwort.json())


def zweites_kapitel(inhalte: Inhalte) -> m.Abschnitt:
    """Legt ein zweites Kapitel in der Woche an.

    Args:
        inhalte: Die Test-Inhalte.

    Returns:
        Das neue Kapitel.
    """
    return m.Abschnitt.objects.create(
        lektion=inhalte.lektion, titel="Zweites", inhalt="T", reihenfolge=2
    )


def test_ohne_inhalte_ist_alles_leer(client_angemeldet: APIClient) -> None:
    """Ohne Inhalte gibt es keine Woche und keine Kapitel."""
    daten = start(client_angemeldet)

    assert (daten["woche"], daten["naechstes"], daten["zuletzt"]) == (None, None, None)
    assert daten["woche_gesamt"] == 48


def test_neuer_lernender_steht_am_ersten_kapitel(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Ohne Fortschritt ist das erste Kapitel der ersten Woche dran, nichts ist zuletzt erledigt."""
    zweites_kapitel(inhalte)
    m.Lektion.objects.filter(pk=inhalte.lektion.pk).update(woche=1)

    daten = start(client_angemeldet)

    assert daten["woche"] == {
        "lektion_id": inhalte.lektion.pk,
        "titel": "Arrays",
        "woche": 1,
        "kapitel_erledigt": 0,
        "kapitel_gesamt": 2,
        "projekttag": None,
    }
    assert daten["naechstes"] == {
        "abschnitt_id": inhalte.abschnitt.pk,
        "lektion_id": inhalte.lektion.pk,
        "nummer": 1,
        "titel": "Was ist ein Array?",
    }
    assert daten["zuletzt"] is None


def test_nach_dem_ersten_kapitel_ruecken_naechstes_und_zuletzt_vor(
    client_angemeldet: APIClient, nutzer: User, inhalte: Inhalte
) -> None:
    """Erledigt ist, was gelesen und im Quiz abgegeben ist; das zweite Kapitel ist dann dran."""
    zweites = zweites_kapitel(inhalte)
    m.Fortschritt.objects.create(nutzer=nutzer, abschnitt=inhalte.abschnitt)
    m.Fortschritt.objects.create(nutzer=nutzer, quiz=inhalte.quiz, punkte=1, max_punkte=1)

    daten = start(client_angemeldet)

    assert daten["woche"]["kapitel_erledigt"] == 1  # type: ignore[index]
    assert daten["naechstes"]["abschnitt_id"] == zweites.pk  # type: ignore[index]
    assert daten["naechstes"]["nummer"] == 2  # type: ignore[index]
    assert (daten["zuletzt"]["nummer"], daten["zuletzt"]["titel"]) == (  # type: ignore[index]
        1,
        "Was ist ein Array?",
    )


def test_gelesen_ohne_quiz_zaehlt_noch_nicht(
    client_angemeldet: APIClient, nutzer: User, inhalte: Inhalte
) -> None:
    """Ein gelesenes Kapitel mit offenem Quiz ist noch nicht erledigt."""
    m.Fortschritt.objects.create(nutzer=nutzer, abschnitt=inhalte.abschnitt)

    daten = start(client_angemeldet)

    assert daten["naechstes"]["abschnitt_id"] == inhalte.abschnitt.pk  # type: ignore[index]
    assert daten["zuletzt"] is None


def test_alles_erledigt_ergibt_keine_woche(
    client_angemeldet: APIClient, nutzer: User, inhalte: Inhalte
) -> None:
    """Sind alle Kapitel erledigt, gibt es keine aktuelle Woche; zuletzt bleibt gesetzt."""
    m.Fortschritt.objects.create(nutzer=nutzer, abschnitt=inhalte.abschnitt)
    m.Fortschritt.objects.create(nutzer=nutzer, quiz=inhalte.quiz, punkte=1, max_punkte=1)

    daten = start(client_angemeldet)

    assert (daten["woche"], daten["naechstes"]) == (None, None)
    assert daten["zuletzt"] is not None


def test_pausierte_themen_werden_uebersprungen(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Inhalte eines pausierten Themas zählen nicht."""
    m.Thema.objects.filter(pk=inhalte.thema.pk).update(aktiv=False)

    assert start(client_angemeldet)["woche"] is None


def test_projekttag_wird_genannt(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Der Titel des Projekttags der Woche erscheint."""
    m.Projekttag.objects.create(lektion=inhalte.lektion, titel="Freitag", beschreibung="B")

    assert start(client_angemeldet)["woche"]["projekttag"] == "Freitag"  # type: ignore[index]


def test_fortschritt_anderer_nutzer_zaehlt_nicht(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Der Stand gehört dem angemeldeten Nutzer."""
    fremder = User.objects.create_user(username="fremd", password="geheim-123")
    m.Fortschritt.objects.create(nutzer=fremder, abschnitt=inhalte.abschnitt)

    assert start(client_angemeldet)["zuletzt"] is None


def test_anmeldung_noetig() -> None:
    """Ohne Anmeldung gibt es 401."""
    assert APIClient().get(reverse("start")).status_code == 401
