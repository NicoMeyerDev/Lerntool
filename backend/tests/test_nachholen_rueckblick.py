"""Tests für „Nachholen“ und den Rückblick (Backlog G5).

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

from datetime import date
from typing import Any

import pytest
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from lernen import models as m
from lernen.nachholen import MAX_NACHHOLEN, faelligkeit

pytestmark = pytest.mark.django_db

#: Lernstart der Tests: ein Montag.
START = date(2027, 4, 5)


@pytest.fixture(autouse=True)
def lernstart(settings: Any) -> None:
    """Setzt den Lernstart der Tests auf einen Montag."""
    settings.LERNSTART = START


def setze_heute(monkeypatch: pytest.MonkeyPatch, tag: date) -> None:
    """Legt fest, welcher Tag „heute“ ist (die View ruft `timezone.localdate()` auf).

    Args:
        monkeypatch: Der pytest-Monkeypatch.
        tag: Das heutige Datum im Test.
    """
    monkeypatch.setattr(timezone, "localdate", lambda: tag)


def baue_wochen(
    kapitel_je_woche: list[int], slug: str = "php", reihenfolge: int = 1, aktiv: bool = True
) -> list[list[m.Abschnitt]]:
    """Legt ein Thema mit einer Phase und mehreren Wochen an, jedes Kapitel mit Quiz und Frage.

    Args:
        kapitel_je_woche: Anzahl der Kapitel je Woche.
        slug: Kennung des Themas.
        reihenfolge: Position des Themas.
        aktiv: Ob das Thema aktiv ist.

    Returns:
        Die Kapitel je Woche in Reihenfolge.
    """
    thema = m.Thema.objects.create(
        titel=slug.title(), slug=slug, reihenfolge=reihenfolge, aktiv=aktiv
    )
    phase = m.Phase.objects.create(thema=thema, titel="Stufe", slug="stufe", reihenfolge=1)
    wochen: list[list[m.Abschnitt]] = []
    for w, anzahl in enumerate(kapitel_je_woche, start=1):
        woche = m.Lektion.objects.create(
            phase=phase, titel=f"Woche {w}", slug=f"w{w}", reihenfolge=w
        )
        kapitel = []
        for k in range(1, anzahl + 1):
            abschnitt = m.Abschnitt.objects.create(
                lektion=woche, titel=f"W{w}K{k}", inhalt="Text", reihenfolge=k
            )
            quiz = m.Quiz.objects.create(abschnitt=abschnitt)
            frage = m.Frage.objects.create(quiz=quiz, text=f"Frage W{w}K{k}", reihenfolge=1)
            m.Antwort.objects.create(frage=frage, text="richtig", ist_richtig=True, reihenfolge=1)
            m.Antwort.objects.create(frage=frage, text="falsch", ist_richtig=False, reihenfolge=2)
            kapitel.append(abschnitt)
        wochen.append(kapitel)
    return wochen


def erledige(nutzer: User, abschnitt: m.Abschnitt) -> None:
    """Markiert ein Kapitel als erledigt (gelesen und Quiz abgegeben).

    Args:
        nutzer: Der Nutzer.
        abschnitt: Das Kapitel.
    """
    m.Fortschritt.objects.create(nutzer=nutzer, abschnitt=abschnitt)
    m.Fortschritt.objects.create(nutzer=nutzer, quiz=abschnitt.quiz, punkte=1, max_punkte=1)


def lade_nachholen(client: APIClient) -> Any:
    """Ruft `/api/nachholen/` ab.

    Args:
        client: Angemeldeter API-Client.

    Returns:
        Den JSON-Inhalt der Antwort.
    """
    antwort = client.get(reverse("nachholen"))
    assert antwort.status_code == 200
    return antwort.json()


# --- Fälligkeit -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("woche", "nummer", "erwartet"),
    [
        (0, 1, date(2027, 4, 5)),
        (0, 4, date(2027, 4, 8)),
        (0, 5, date(2027, 4, 9)),
        (0, 7, date(2027, 4, 9)),
        (1, 1, date(2027, 4, 12)),
        (2, 5, date(2027, 4, 23)),
    ],
)
def test_faelligkeit(woche: int, nummer: int, erwartet: date) -> None:
    """Kapitel n ist am n-ten Wochentag dran, ab Kapitel 5 am Freitag."""
    assert faelligkeit(woche, nummer, START) == erwartet


def test_faelligkeit_bei_start_mitten_in_der_woche() -> None:
    """Beginnt der Lernstart am Donnerstag, sind frühere Kapitel erst am Lernstart dran."""
    donnerstag = date(2027, 4, 1)

    assert faelligkeit(0, 1, donnerstag) == donnerstag
    assert faelligkeit(0, 3, donnerstag) == donnerstag
    assert faelligkeit(0, 5, donnerstag) == date(2027, 4, 2)
    assert faelligkeit(1, 1, donnerstag) == date(2027, 4, 5)


def test_faelligkeit_start_am_wochenende() -> None:
    """Ein Lernstart am Samstag rückt auf den Montag vor."""
    assert faelligkeit(0, 1, date(2027, 4, 3)) == date(2027, 4, 5)


# --- Nachholen ------------------------------------------------------------------


def test_vor_und_am_lernstart_nichts_zu_holen(
    client_angemeldet: APIClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bis einschließlich zum ersten Lerntag ist nichts liegengeblieben."""
    baue_wochen([4])

    for tag in (date(2027, 3, 1), START):
        setze_heute(monkeypatch, tag)
        assert lade_nachholen(client_angemeldet) == {"anzahl": 0, "eintraege": []}


def test_heutiges_kapitel_zaehlt_nicht(
    client_angemeldet: APIClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Dienstag früh: nur das Montags-Kapitel ist liegengeblieben, nicht das von heute."""
    baue_wochen([4])
    setze_heute(monkeypatch, date(2027, 4, 6))

    daten = lade_nachholen(client_angemeldet)

    assert daten["anzahl"] == 1
    assert [e["titel"] for e in daten["eintraege"]] == ["W1K1"]
    assert daten["eintraege"][0]["faellig_am"] == "2027-04-05"
    assert daten["eintraege"][0]["woche_titel"] == "Woche 1"


def test_erledigtes_zaehlt_nicht_und_der_plan_rutscht_nicht(
    client_angemeldet: APIClient, nutzer: User, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nur Erledigtes verschwindet. Verpasstes bleibt, die nächste Woche startet pünktlich."""
    wochen = baue_wochen([4, 4])
    erledige(nutzer, wochen[0][0])
    erledige(nutzer, wochen[0][2])
    setze_heute(monkeypatch, date(2027, 4, 12))

    daten = lade_nachholen(client_angemeldet)

    assert [e["titel"] for e in daten["eintraege"]] == ["W1K2", "W1K4"]
    assert daten["anzahl"] == 2


def test_gelesen_ohne_quiz_ist_nicht_erledigt(
    client_angemeldet: APIClient, nutzer: User, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ein Kapitel mit Quiz gilt erst nach dem Quiz als erledigt."""
    wochen = baue_wochen([4])
    m.Fortschritt.objects.create(nutzer=nutzer, abschnitt=wochen[0][0])
    setze_heute(monkeypatch, date(2027, 4, 6))

    assert lade_nachholen(client_angemeldet)["anzahl"] == 1


def test_fortschritt_anderer_nutzer_zaehlt_nicht(
    client_angemeldet: APIClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Erledigtes eines anderen Nutzers ändert nichts."""
    wochen = baue_wochen([4])
    fremder = User.objects.create_user(username="fremd", password="geheim-123")
    erledige(fremder, wochen[0][0])
    setze_heute(monkeypatch, date(2027, 4, 6))

    assert lade_nachholen(client_angemeldet)["anzahl"] == 1


def test_pausierte_themen_zaehlen_nicht(
    client_angemeldet: APIClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Pausierte Themen und ihre Wochen verschieben den Plan nicht."""
    baue_wochen([4], slug="englisch", reihenfolge=1, aktiv=False)
    baue_wochen([4], slug="php", reihenfolge=2)
    setze_heute(monkeypatch, date(2027, 4, 6))

    daten = lade_nachholen(client_angemeldet)

    assert [e["thema_titel"] for e in daten["eintraege"]] == ["Php"]
    assert daten["eintraege"][0]["faellig_am"] == "2027-04-05"


def test_liste_ist_begrenzt_die_anzahl_nicht(
    client_angemeldet: APIClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nach langer Pause zeigt die Liste die ältesten Einträge, die Anzahl bleibt vollständig."""
    baue_wochen([5] * 8)
    setze_heute(monkeypatch, date(2027, 7, 1))

    daten = lade_nachholen(client_angemeldet)

    assert daten["anzahl"] == 40
    assert len(daten["eintraege"]) == MAX_NACHHOLEN
    assert daten["eintraege"][0]["titel"] == "W1K1"


def test_nachholen_verlangt_anmeldung(db: None) -> None:
    """Ohne Anmeldung gibt es 401."""
    assert APIClient().get(reverse("nachholen")).status_code == 401


# --- Rückblick ------------------------------------------------------------------


def lade_rueckblick(client: APIClient, abschnitt: m.Abschnitt) -> Any:
    """Ruft den Rückblick zu einem Kapitel ab.

    Args:
        client: Angemeldeter API-Client.
        abschnitt: Das Kapitel, das beginnt.

    Returns:
        Den JSON-Inhalt der Antwort.
    """
    antwort = client.get(reverse("abschnitt-rueckblick", kwargs={"pk": abschnitt.pk}))
    assert antwort.status_code == 200
    return antwort.json()


def test_erstes_kapitel_hat_keinen_rueckblick(client_angemeldet: APIClient) -> None:
    """Vor dem ersten Kapitel gibt es nichts zu wiederholen."""
    wochen = baue_wochen([4])

    assert lade_rueckblick(client_angemeldet, wochen[0][0]) == {
        "vorheriges_kapitel": None,
        "fragen": [],
    }


def test_rueckblick_fragt_das_vorige_kapitel_ohne_loesung(client_angemeldet: APIClient) -> None:
    """Die Fragen kommen aus dem Quiz des vorigen Kapitels und verraten keine Lösung."""
    wochen = baue_wochen([4])

    erstes = wochen[0][0]
    daten = lade_rueckblick(client_angemeldet, wochen[0][1])

    assert daten["vorheriges_kapitel"] == {"id": erstes.pk, "titel": "W1K1"}
    assert [f["text"] for f in daten["fragen"]] == ["Frage W1K1"]
    assert "ist_richtig" not in str(daten)


def test_rueckblick_ueber_wochengrenze(client_angemeldet: APIClient) -> None:
    """Das erste Kapitel einer Woche wiederholt das letzte der Woche davor."""
    wochen = baue_wochen([2, 2])

    daten = lade_rueckblick(client_angemeldet, wochen[1][0])

    assert daten["vorheriges_kapitel"]["titel"] == "W1K2"


def test_rueckblick_ueberspringt_pausierte_themen(client_angemeldet: APIClient) -> None:
    """Das vorige Kapitel ist das vorige im aktiven Plan, nicht im pausierten Thema."""
    baue_wochen([2], slug="englisch", reihenfolge=1, aktiv=False)
    wochen = baue_wochen([2], slug="php", reihenfolge=2)

    assert lade_rueckblick(client_angemeldet, wochen[0][0])["vorheriges_kapitel"] is None


def test_rueckblick_handvoll_fragen(client_angemeldet: APIClient) -> None:
    """Bei mehr als fünf Fragen werden fünf verschiedene gezogen."""
    wochen = baue_wochen([2])
    quiz = wochen[0][0].quiz
    for nr in range(2, 9):
        m.Frage.objects.create(quiz=quiz, text=f"Extra {nr}", reihenfolge=nr)

    fragen = lade_rueckblick(client_angemeldet, wochen[0][1])["fragen"]

    assert len(fragen) == 5
    assert len({f["id"] for f in fragen}) == 5


def test_rueckblick_ohne_quiz_liefert_keine_fragen(client_angemeldet: APIClient) -> None:
    """Hat das vorige Kapitel kein Quiz, bleibt die Fragenliste leer."""
    wochen = baue_wochen([2])
    wochen[0][0].quiz.delete()

    daten = lade_rueckblick(client_angemeldet, wochen[0][1])

    assert daten["fragen"] == []
    assert daten["vorheriges_kapitel"]["titel"] == "W1K1"


def sende_antworten(client: APIClient, abschnitt: m.Abschnitt, antworten: Any) -> Any:
    """Sendet eine Rückblick-Abgabe.

    Args:
        client: Angemeldeter API-Client.
        abschnitt: Das Kapitel, das beginnt.
        antworten: Eingabeliste (`frage`, `antwort`).

    Returns:
        Die Antwort des Servers.
    """
    return client.post(
        reverse("abschnitt-rueckblick", kwargs={"pk": abschnitt.pk}),
        {"antworten": antworten},
        format="json",
    )


def test_rueckblick_auswerten_ohne_zu_speichern(client_angemeldet: APIClient, nutzer: User) -> None:
    """Richtig und falsch werden gezählt; es entsteht kein Fortschritt."""
    wochen = baue_wochen([2])
    frage = wochen[0][0].quiz.fragen.get()
    richtig = frage.antworten.get(ist_richtig=True)
    falsch = frage.antworten.get(ist_richtig=False)

    gut = sende_antworten(
        client_angemeldet, wochen[0][1], [{"frage": frage.pk, "antwort": richtig.pk}]
    )
    schlecht = sende_antworten(
        client_angemeldet, wochen[0][1], [{"frage": frage.pk, "antwort": falsch.pk}]
    )

    assert (gut.json()["punkte"], gut.json()["max_punkte"]) == (1, 1)
    assert schlecht.json()["punkte"] == 0
    assert schlecht.json()["fragen"][0]["richtige_antwort_id"] == richtig.pk
    assert not m.Fortschritt.objects.filter(nutzer=nutzer).exists()


def test_rueckblick_ungueltige_abgaben(client_angemeldet: APIClient) -> None:
    """Leere Abgabe, fremde Frage und fremde Antwort ergeben 400."""
    wochen = baue_wochen([3])
    eigene = wochen[0][0].quiz.fragen.get()
    fremde = wochen[0][1].quiz.fragen.get()
    antwort = eigene.antworten.first()
    assert antwort is not None

    assert sende_antworten(client_angemeldet, wochen[0][1], []).status_code == 400
    assert (
        sende_antworten(
            client_angemeldet, wochen[0][1], [{"frage": fremde.pk, "antwort": antwort.pk}]
        ).status_code
        == 400
    )
    fremde_antwort = fremde.antworten.first()
    assert fremde_antwort is not None
    assert (
        sende_antworten(
            client_angemeldet, wochen[0][1], [{"frage": eigene.pk, "antwort": fremde_antwort.pk}]
        ).status_code
        == 400
    )
    assert (
        sende_antworten(
            client_angemeldet, wochen[0][0], [{"frage": eigene.pk, "antwort": antwort.pk}]
        ).status_code
        == 400
    )


def test_rueckblick_unbekannt_pausiert_und_ohne_anmeldung(
    client_angemeldet: APIClient,
) -> None:
    """404 für unbekannte oder pausierte Kapitel, 401 ohne Anmeldung."""
    wochen = baue_wochen([2], aktiv=False)

    unbekannt = client_angemeldet.get(reverse("abschnitt-rueckblick", kwargs={"pk": 99999}))
    pausiert = client_angemeldet.get(
        reverse("abschnitt-rueckblick", kwargs={"pk": wochen[0][1].pk})
    )
    ohne = APIClient().get(reverse("abschnitt-rueckblick", kwargs={"pk": wochen[0][1].pk}))

    assert (unbekannt.status_code, pausiert.status_code, ohne.status_code) == (404, 404, 401)
