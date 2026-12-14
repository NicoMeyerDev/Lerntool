"""Tests für das Dashboard (B5, G2): Statistik, Abzeichen und Meilensteine.

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

from typing import Any

import pytest
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient

from lernen import models as m
from tests.fabrik import Inhalte, baue_frage

pytestmark = pytest.mark.django_db


def lade(client: APIClient) -> Any:
    """Ruft das Dashboard ab.

    Args:
        client: Angemeldeter API-Client.

    Returns:
        Den JSON-Inhalt der Antwort.
    """
    antwort = client.get(reverse("dashboard"))
    assert antwort.status_code == 200
    return antwort.json()


def abzeichen(daten: Any, schluessel: str) -> bool:
    """Liest, ob ein Abzeichen erreicht ist.

    Args:
        daten: Antwort des Dashboards.
        schluessel: Schlüssel des Abzeichens.

    Returns:
        Ob das Abzeichen erreicht ist.
    """
    return bool(next(a["erreicht"] for a in daten["abzeichen"] if a["schluessel"] == schluessel))


def test_ohne_anmeldung_401(inhalte: Inhalte) -> None:
    """Das Dashboard verlangt eine Anmeldung."""
    assert APIClient().get(reverse("dashboard")).status_code == 401


def test_leerer_stand(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Ohne Fortschritt: keine Treffer-Quote, keine Abzeichen, keine XP-Felder."""
    daten = lade(client_angemeldet)

    assert not {"xp", "level", "xp_im_level", "xp_pro_level"} & set(daten)
    statistik = daten["statistik"]
    assert statistik["abschnitte_gelesen"] == 0
    assert statistik["abschnitte_gesamt"] == 1
    assert statistik["trefferquote_prozent"] is None
    assert not any(a["erreicht"] for a in daten["abzeichen"])
    assert daten["themen"] == [
        {"slug": "php-laravel", "titel": "PHP/Laravel", "erledigt": 0, "gesamt": 4}
    ]


def test_themenstand_aus_allen_quellen(
    client_angemeldet: APIClient, inhalte: Inhalte, nutzer: User
) -> None:
    """Abschnitt, Quiz, Test und Projekt zählen im Themenstand und in der Trefferquote."""
    m.Fortschritt.objects.create(nutzer=nutzer, abschnitt=inhalte.abschnitt)
    m.Fortschritt.objects.create(nutzer=nutzer, quiz=inhalte.quiz, punkte=2, max_punkte=3)
    m.Fortschritt.objects.create(nutzer=nutzer, test=inhalte.test, punkte=3, max_punkte=4)
    m.Fortschritt.objects.create(
        nutzer=nutzer, projektaufgabe=inhalte.projekt, punkte=2, max_punkte=2
    )

    daten = lade(client_angemeldet)

    assert daten["statistik"]["trefferquote_prozent"] == round(5 / 7 * 100)
    assert daten["themen"][0]["erledigt"] == 4


def test_abzeichen_und_meilensteine(
    client_angemeldet: APIClient, inhalte: Inhalte, nutzer: User
) -> None:
    """Abzeichen werden nach Fortschritt vergeben, Meilensteine zeigen das nächste Ziel."""
    m.Fortschritt.objects.create(nutzer=nutzer, abschnitt=inhalte.abschnitt)
    m.Fortschritt.objects.create(nutzer=nutzer, quiz=inhalte.quiz, punkte=3, max_punkte=3)

    daten = lade(client_angemeldet)

    assert abzeichen(daten, "erster-schritt")
    assert abzeichen(daten, "volle-punktzahl")
    assert not abzeichen(daten, "testlauf")
    assert not abzeichen(daten, "projekt-geschafft")
    abschnitte = next(x for x in daten["meilensteine"] if x["schluessel"] == "abschnitte")
    assert (abschnitte["aktuell"], abschnitte["ziel"], abschnitte["erreicht"]) == (1, 10, False)


def test_nicht_volle_punktzahl_gibt_kein_volltreffer(
    client_angemeldet: APIClient, inhalte: Inhalte, nutzer: User
) -> None:
    """Ein Quiz mit Fehlern vergibt das Volltreffer-Abzeichen nicht."""
    m.Fortschritt.objects.create(nutzer=nutzer, quiz=inhalte.quiz, punkte=2, max_punkte=3)

    assert not abzeichen(lade(client_angemeldet), "volle-punktzahl")


def test_letzte_stufe_eines_meilensteins(
    client_angemeldet: APIClient, inhalte: Inhalte, nutzer: User
) -> None:
    """Ist die höchste Stufe erreicht, bleibt sie das Ziel und gilt als erreicht."""
    for nummer in range(30):
        quiz = m.Quiz.objects.create(
            abschnitt=m.Abschnitt.objects.create(
                lektion=inhalte.lektion, titel=f"A{nummer}", inhalt="x", reihenfolge=100 + nummer
            ),
        )
        m.Fortschritt.objects.create(nutzer=nutzer, quiz=quiz, punkte=1, max_punkte=1)

    quizze = next(x for x in lade(client_angemeldet)["meilensteine"] if x["schluessel"] == "quizze")

    assert (quizze["aktuell"], quizze["ziel"], quizze["erreicht"]) == (30, 30, True)


def test_fortschritt_anderer_nutzer_zaehlt_nicht(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Das Dashboard zeigt nur den eigenen Fortschritt."""
    fremder = User.objects.create_user(username="fremd", password="geheim-123")
    m.Fortschritt.objects.create(nutzer=fremder, abschnitt=inhalte.abschnitt)

    assert lade(client_angemeldet)["statistik"]["abschnitte_gelesen"] == 0


def test_mehrere_themen_getrennt(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Der Fortschritt wird je Thema gezählt; ein leeres Thema hat 0 von 0."""
    m.Thema.objects.create(titel="Englisch", slug="englisch", reihenfolge=2)

    themen = lade(client_angemeldet)["themen"]

    assert [(t["slug"], t["gesamt"]) for t in themen] == [("php-laravel", 4), ("englisch", 0)]


def test_wenige_abfragen(
    client_angemeldet: APIClient, inhalte: Inhalte, django_assert_max_num_queries: Any
) -> None:
    """Die Berechnung braucht eine feste, kleine Zahl Abfragen."""
    baue_frage(inhalte.quiz, 1)
    for nummer in range(2, 5):
        m.Thema.objects.create(titel=f"Thema {nummer}", slug=f"thema-{nummer}", reihenfolge=nummer)

    with django_assert_max_num_queries(15):
        client_angemeldet.get(reverse("dashboard"))


def test_pausiertes_thema_wird_ausgeblendet(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Pausierte Themen erscheinen weder im Themenstand noch in den Gesamtzahlen."""
    thema = m.Thema.objects.create(titel="Englisch", slug="englisch", reihenfolge=2, aktiv=False)
    phase = m.Phase.objects.create(thema=thema, titel="P", slug="p", reihenfolge=1)
    lektion = m.Lektion.objects.create(phase=phase, titel="L", slug="l", reihenfolge=1)
    m.Abschnitt.objects.create(lektion=lektion, titel="A", inhalt="x", reihenfolge=1)

    daten = lade(client_angemeldet)

    assert [x["slug"] for x in daten["themen"]] == ["php-laravel"]
    assert daten["statistik"]["abschnitte_gesamt"] == 1
