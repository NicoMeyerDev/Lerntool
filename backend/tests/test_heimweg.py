"""Tests für das Heimweg-Quiz mit Leitner-Karteikasten (Backlog G6).

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

from datetime import date, timedelta
from typing import Any

import pytest
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from lernen import models as m
from lernen.heimweg import (
    INTERVALLE_TAGE,
    RUNDE_MAX,
    RUNDE_MIN,
    RUNDE_STANDARD,
    KeineFragen,
    faellig_am,
    naechstes_fach,
    starte_runde,
)

pytestmark = pytest.mark.django_db

HEUTE = date(2027, 4, 20)


@pytest.fixture(autouse=True)
def feste_zeit(monkeypatch: pytest.MonkeyPatch) -> None:
    """Legt „heute“ fest (die Views rufen `timezone.localdate()` auf)."""
    monkeypatch.setattr(timezone, "localdate", lambda: HEUTE)


def baue_fragen(
    anzahl: int,
    slug: str = "php",
    reihenfolge: int = 1,
    aktiv: bool = True,
    gelesen: User | None = None,
) -> list[m.Frage]:
    """Legt ein Thema mit einem Kapitel an, dessen Quiz `anzahl` Fragen hat.

    Args:
        anzahl: Anzahl der Quizfragen (je zwei Antworten, die erste richtig).
        slug: Kennung des Themas.
        reihenfolge: Position des Themas.
        aktiv: Ob das Thema aktiv ist.
        gelesen: Nutzer, der das Kapitel gelesen hat (schaltet die Fragen frei), oder None.

    Returns:
        Die Fragen in Reihenfolge.
    """
    thema = m.Thema.objects.create(
        titel=slug.title(), slug=slug, reihenfolge=reihenfolge, aktiv=aktiv
    )
    phase = m.Phase.objects.create(thema=thema, titel="Stufe", slug="stufe", reihenfolge=1)
    woche = m.Lektion.objects.create(phase=phase, titel="Woche", slug="woche", reihenfolge=1)
    kapitel = m.Abschnitt.objects.create(lektion=woche, titel="Kapitel", inhalt="x", reihenfolge=1)
    quiz = m.Quiz.objects.create(abschnitt=kapitel)
    fragen = []
    for nr in range(1, anzahl + 1):
        frage = m.Frage.objects.create(
            quiz=quiz, text=f"{slug} Frage {nr}", erklaerung=f"Weil {nr}", reihenfolge=nr
        )
        m.Antwort.objects.create(frage=frage, text="richtig", ist_richtig=True, reihenfolge=1)
        m.Antwort.objects.create(frage=frage, text="falsch", ist_richtig=False, reihenfolge=2)
        fragen.append(frage)
    if gelesen is not None:
        m.Fortschritt.objects.create(nutzer=gelesen, abschnitt=kapitel)
    return fragen


def antworte(client: APIClient, runde_id: int, frage: m.Frage, richtig: bool) -> Any:
    """Beantwortet eine Frage der Runde.

    Args:
        client: Angemeldeter API-Client.
        runde_id: ID der Runde.
        frage: Die Frage.
        richtig: Ob die richtige oder die falsche Antwort gewählt wird.

    Returns:
        Die Antwort des Servers.
    """
    antwort = frage.antworten.get(ist_richtig=richtig)
    return client.post(
        reverse("heimweg-antwort", kwargs={"pk": runde_id}),
        {"frage": frage.pk, "antwort": antwort.pk},
        format="json",
    )


def starte(client: APIClient, **daten: Any) -> Any:
    """Startet eine Runde über die API.

    Args:
        client: Angemeldeter API-Client.
        **daten: Optionaler Körper der Anfrage.

    Returns:
        Die Antwort des Servers.
    """
    return client.post(reverse("heimweg-start"), daten, format="json")


# --- Leitner-Regeln -------------------------------------------------------------


def test_intervalle_sind_1_3_7_14_30() -> None:
    """Die Abstände der fünf Fächer sind festgelegt."""
    assert INTERVALLE_TAGE == (1, 3, 7, 14, 30)
    assert [faellig_am(f, HEUTE) - HEUTE for f in range(1, 6)] == [
        timedelta(days=d) for d in (1, 3, 7, 14, 30)
    ]


@pytest.mark.parametrize(
    ("fach", "richtig", "erwartet"),
    [
        (1, True, 2),
        (2, True, 3),
        (4, True, 5),
        (5, True, 5),
        (1, False, 1),
        (3, False, 1),
        (5, False, 1),
    ],
)
def test_fachwechsel(fach: int, richtig: bool, erwartet: int) -> None:
    """Richtig: ein Fach höher (Fach 5 bleibt). Falsch: zurück in Fach 1."""
    assert naechstes_fach(fach, richtig) == erwartet


def test_erste_richtige_antwort_kommt_in_fach_2(client_angemeldet: APIClient, nutzer: User) -> None:
    """Neue Frage: Start in Fach 1, richtig = Fach 2, in 3 Tagen wieder dran."""
    fragen = baue_fragen(1, gelesen=nutzer)
    runde = starte(client_angemeldet).json()

    ergebnis = antworte(client_angemeldet, runde["id"], fragen[0], True).json()

    assert (ergebnis["ist_richtig"], ergebnis["fach"]) == (True, 2)
    assert ergebnis["faellig_am"] == (HEUTE + timedelta(days=3)).isoformat()
    karte = m.Karteikarte.objects.get(nutzer=nutzer)
    assert (karte.fach, karte.richtig, karte.falsch) == (2, 1, 0)


def test_falsche_antwort_zurueck_in_fach_1(client_angemeldet: APIClient, nutzer: User) -> None:
    """Eine falsche Antwort schickt die Karte in Fach 1, morgen ist sie wieder dran."""
    fragen = baue_fragen(1, gelesen=nutzer)
    m.Karteikarte.objects.create(nutzer=nutzer, frage=fragen[0], fach=4, faellig_am=HEUTE)
    runde = starte(client_angemeldet).json()

    ergebnis = antworte(client_angemeldet, runde["id"], fragen[0], False).json()

    assert (ergebnis["ist_richtig"], ergebnis["fach"]) == (False, 1)
    assert ergebnis["faellig_am"] == (HEUTE + timedelta(days=1)).isoformat()
    assert m.Karteikarte.objects.get(nutzer=nutzer).falsch == 1


def test_fach_5_bleibt_fach_5(client_angemeldet: APIClient, nutzer: User) -> None:
    """Im obersten Fach bleibt die Karte, nächster Abstand 30 Tage."""
    fragen = baue_fragen(1, gelesen=nutzer)
    m.Karteikarte.objects.create(nutzer=nutzer, frage=fragen[0], fach=5, faellig_am=HEUTE)
    runde = starte(client_angemeldet).json()

    ergebnis = antworte(client_angemeldet, runde["id"], fragen[0], True).json()

    assert ergebnis["fach"] == 5
    assert ergebnis["faellig_am"] == (HEUTE + timedelta(days=30)).isoformat()


# --- Auswahl der Fragen ---------------------------------------------------------


def test_nur_gelesene_kapitel_liefern_neue_fragen(
    client_angemeldet: APIClient, nutzer: User
) -> None:
    """Fragen aus ungelesenen Kapiteln kommen nicht vor (Voraussetzungsregel)."""
    baue_fragen(5, slug="gelesen", reihenfolge=1, gelesen=nutzer)
    baue_fragen(5, slug="neu", reihenfolge=2)

    runde = starte(client_angemeldet).json()

    assert len(runde["fragen"]) == 5
    assert all(f["text"].startswith("gelesen") for f in runde["fragen"])


def test_ohne_gelesenes_und_ohne_faelliges_gibt_409(client_angemeldet: APIClient) -> None:
    """Ohne freigeschaltete Fragen startet keine Runde."""
    baue_fragen(5)

    assert starte(client_angemeldet).status_code == 409


def test_runde_hat_standardmaessig_15_fragen_hoechstens_20(
    client_angemeldet: APIClient, nutzer: User
) -> None:
    """15 Fragen als Standard, 20 auf Wunsch; ohne Wiederholung."""
    baue_fragen(30, gelesen=nutzer)

    standard = starte(client_angemeldet).json()
    gross = starte(client_angemeldet, anzahl=20).json()

    assert len(standard["fragen"]) == RUNDE_STANDARD == 15
    assert len(gross["fragen"]) == RUNDE_MAX == 20
    assert len({f["id"] for f in gross["fragen"]}) == 20


@pytest.mark.parametrize("anzahl", [0, 14, 21, "15", True, None])
def test_ungueltige_anzahl_ist_400(client_angemeldet: APIClient, nutzer: User, anzahl: Any) -> None:
    """Nur ganze Zahlen von 15 bis 20 sind erlaubt."""
    baue_fragen(30, gelesen=nutzer)

    assert starte(client_angemeldet, anzahl=anzahl).status_code == 400
    assert RUNDE_MIN == 15


def test_kuerzere_runde_wenn_wenig_vorhanden(client_angemeldet: APIClient, nutzer: User) -> None:
    """Gibt es weniger passende Fragen als gewünscht, wird die Runde kürzer."""
    baue_fragen(4, gelesen=nutzer)

    assert len(starte(client_angemeldet).json()["fragen"]) == 4


def test_faellige_karten_kommen_vor_neuen(client_angemeldet: APIClient, nutzer: User) -> None:
    """Fällige Karten haben Vorrang, Fach 1 vor höheren Fächern; Nicht-Fälliges fehlt."""
    fragen = baue_fragen(20, gelesen=nutzer)
    m.Karteikarte.objects.create(nutzer=nutzer, frage=fragen[0], fach=3, faellig_am=HEUTE)
    m.Karteikarte.objects.create(nutzer=nutzer, frage=fragen[1], fach=1, faellig_am=HEUTE)
    m.Karteikarte.objects.create(
        nutzer=nutzer, frage=fragen[2], fach=2, faellig_am=HEUTE + timedelta(days=1)
    )
    runde = starte_runde(nutzer, HEUTE)

    gewaehlt = set(runde.eintraege.values_list("frage_id", flat=True))

    assert {fragen[0].pk, fragen[1].pk} <= gewaehlt
    assert fragen[2].pk not in gewaehlt
    assert len(gewaehlt) == 15


def test_mehr_faellige_als_platz_nimmt_niedrige_faecher_zuerst(nutzer: User) -> None:
    """Sind mehr als 15 Karten fällig, kommen zuerst Fach 1, dann Fach 2 usw."""
    fragen = baue_fragen(20, gelesen=nutzer)
    for nr, frage in enumerate(fragen):
        m.Karteikarte.objects.create(
            nutzer=nutzer, frage=frage, fach=1 if nr < 10 else 2, faellig_am=HEUTE
        )

    runde = starte_runde(nutzer, HEUTE)

    faecher = list(
        Karte for Karte in runde.eintraege.values_list("frage__karteikarten__fach", flat=True)
    )
    assert faecher.count(1) == 10
    assert faecher.count(2) == 5


def test_faellige_karte_aus_pausiertem_thema_kommt_nicht(
    client_angemeldet: APIClient, nutzer: User
) -> None:
    """Pausierte Themen liefern weder neue noch fällige Fragen."""
    fragen = baue_fragen(3, slug="englisch", aktiv=False, gelesen=nutzer)
    m.Karteikarte.objects.create(nutzer=nutzer, frage=fragen[0], fach=1, faellig_am=HEUTE)

    assert starte(client_angemeldet).status_code == 409


def test_frage_ohne_richtige_antwort_wird_nicht_gewaehlt(
    client_angemeldet: APIClient, nutzer: User
) -> None:
    """Fehlerhafte Inhalte (keine richtige Antwort) kommen nicht in eine Runde."""
    fragen = baue_fragen(2, gelesen=nutzer)
    fragen[0].antworten.update(ist_richtig=False)

    runde = starte(client_angemeldet).json()

    assert [f["id"] for f in runde["fragen"]] == [fragen[1].pk]


def test_testfragen_nach_abgegebenem_test(client_angemeldet: APIClient, nutzer: User) -> None:
    """Testfragen werden erst nach dem abgegebenen Test freigeschaltet."""
    daten = baue_fragen(1)
    woche = daten[0].quiz.abschnitt.lektion  # type: ignore[union-attr]
    test = m.Test.objects.create(lektion=woche)
    frage = m.Frage.objects.create(test=test, text="Testfrage", reihenfolge=1)
    m.Antwort.objects.create(frage=frage, text="r", ist_richtig=True, reihenfolge=1)
    m.Antwort.objects.create(frage=frage, text="f", ist_richtig=False, reihenfolge=2)
    assert starte(client_angemeldet).status_code == 409

    m.Fortschritt.objects.create(nutzer=nutzer, test=test, punkte=1, max_punkte=1)
    runde = starte(client_angemeldet).json()

    assert [f["text"] for f in runde["fragen"]] == ["Testfrage"]


# --- Runde, Serie, Sicherheit ---------------------------------------------------


def test_runde_verraet_keine_loesung(client_angemeldet: APIClient, nutzer: User) -> None:
    """Weder Start noch Abruf enthalten `ist_richtig` oder die Erklärung."""
    baue_fragen(3, gelesen=nutzer)
    runde = starte(client_angemeldet)
    abruf = client_angemeldet.get(reverse("heimweg-runde", kwargs={"pk": runde.json()["id"]}))

    for antwort in (runde, abruf):
        text = antwort.content.decode()
        assert "ist_richtig" not in text
        assert "Weil" not in text


def test_trefferserie_nur_in_der_runde(client_angemeldet: APIClient, nutzer: User) -> None:
    """Serie wächst bei Treffern, fällt bei Fehlern auf 0; eine neue Runde beginnt bei 0."""
    baue_fragen(15, gelesen=nutzer)
    runde = starte(client_angemeldet).json()
    fragen = [m.Frage.objects.get(pk=f["id"]) for f in runde["fragen"]]

    serien = [
        antworte(client_angemeldet, runde["id"], fragen[0], True).json()["serie"],
        antworte(client_angemeldet, runde["id"], fragen[1], True).json()["serie"],
        antworte(client_angemeldet, runde["id"], fragen[2], False).json()["serie"],
        antworte(client_angemeldet, runde["id"], fragen[3], True).json()["serie"],
    ]

    assert serien == [1, 2, 0, 1]
    stand = client_angemeldet.get(reverse("heimweg-runde", kwargs={"pk": runde["id"]})).json()
    assert (stand["serie"], stand["beste_serie"], stand["beantwortet"]) == (1, 2, 4)
    neue = starte(client_angemeldet).json()
    assert (neue["serie"], neue["beste_serie"]) == (0, 0)


def test_runde_endet_nach_der_letzten_antwort(client_angemeldet: APIClient, nutzer: User) -> None:
    """Nach der letzten Antwort ist die Runde beendet und nimmt nichts mehr an."""
    fragen = baue_fragen(2, gelesen=nutzer)
    runde = starte(client_angemeldet).json()

    erste = antworte(client_angemeldet, runde["id"], fragen[0], True).json()
    letzte = antworte(client_angemeldet, runde["id"], fragen[1], False).json()

    assert (erste["beendet"], letzte["beendet"]) == (False, True)
    assert (letzte["beantwortet"], letzte["gesamt"], letzte["richtige"]) == (2, 2, 1)
    assert m.HeimwegRunde.objects.get(pk=runde["id"]).beendet_am is not None
    nochmal = antworte(client_angemeldet, runde["id"], fragen[0], True)
    assert nochmal.status_code == 400


def test_doppelt_beantworten_ist_400(client_angemeldet: APIClient, nutzer: User) -> None:
    """Dieselbe Frage zählt in einer Runde nur einmal."""
    fragen = baue_fragen(3, gelesen=nutzer)
    runde = starte(client_angemeldet).json()
    frage = m.Frage.objects.get(pk=runde["fragen"][0]["id"])

    antworte(client_angemeldet, runde["id"], frage, True)

    assert antworte(client_angemeldet, runde["id"], frage, True).status_code == 400
    assert m.Karteikarte.objects.get(nutzer=nutzer, frage=frage).richtig == 1
    assert len(fragen) == 3


def test_fremde_frage_und_fremde_antwort_sind_400(
    client_angemeldet: APIClient, nutzer: User
) -> None:
    """Fragen außerhalb der Runde und Antworten anderer Fragen werden abgelehnt."""
    fragen = baue_fragen(16, gelesen=nutzer)
    runde = starte(client_angemeldet, anzahl=15).json()
    gewaehlt = {f["id"] for f in runde["fragen"]}
    ausserhalb = next(f for f in fragen if f.pk not in gewaehlt)
    drin = m.Frage.objects.get(pk=runde["fragen"][0]["id"])
    andere_antwort = next(a for a in m.Antwort.objects.all() if a.frage_id != drin.pk)

    adresse = reverse("heimweg-antwort", kwargs={"pk": runde["id"]})
    a = client_angemeldet.post(
        adresse,
        {"frage": ausserhalb.pk, "antwort": ausserhalb.antworten.first().pk},  # type: ignore[union-attr]
        format="json",
    )
    b = client_angemeldet.post(
        adresse, {"frage": drin.pk, "antwort": andere_antwort.pk}, format="json"
    )

    assert (a.status_code, b.status_code) == (400, 400)
    assert not m.Karteikarte.objects.exists()


def test_fremde_runde_ist_404_und_anmeldung_noetig(
    client_angemeldet: APIClient, nutzer: User
) -> None:
    """Runden anderer Nutzer sind nicht erreichbar, ohne Anmeldung gibt es 401."""
    baue_fragen(3, gelesen=nutzer)
    fremder = User.objects.create_user(username="fremd", password="geheim-123")
    fremde_runde = m.HeimwegRunde.objects.create(nutzer=fremder)

    abruf = client_angemeldet.get(reverse("heimweg-runde", kwargs={"pk": fremde_runde.pk}))
    antwort = client_angemeldet.post(
        reverse("heimweg-antwort", kwargs={"pk": fremde_runde.pk}),
        {"frage": 1, "antwort": 1},
        format="json",
    )

    assert (abruf.status_code, antwort.status_code) == (404, 404)
    assert APIClient().post(reverse("heimweg-start")).status_code == 401
    assert APIClient().get(reverse("heimweg-statistik")).status_code == 401


def test_antwort_braucht_frage_und_antwort(client_angemeldet: APIClient, nutzer: User) -> None:
    """Fehlende Felder ergeben 400."""
    baue_fragen(3, gelesen=nutzer)
    runde = starte(client_angemeldet).json()

    antwort = client_angemeldet.post(
        reverse("heimweg-antwort", kwargs={"pk": runde["id"]}), {"frage": 1}, format="json"
    )

    assert antwort.status_code == 400


def test_starte_runde_service_prueft_anzahl(nutzer: User) -> None:
    """Der Service lehnt Anzahlen außerhalb 15 bis 20 ab, auch ohne API."""
    baue_fragen(3, gelesen=nutzer)

    with pytest.raises(ValueError, match="15 bis 20"):
        starte_runde(nutzer, HEUTE, 10)
    with pytest.raises(KeineFragen):
        starte_runde(User.objects.create_user(username="leer", password="geheim-123"), HEUTE)


# --- Statistik ------------------------------------------------------------------


def test_statistik_leer(client_angemeldet: APIClient) -> None:
    """Ohne Antworten: keine Trefferquote, leere Fächer, nichts fällig."""
    baue_fragen(3)

    daten = client_angemeldet.get(reverse("heimweg-statistik")).json()

    assert (daten["faellig"], daten["runden_beendet"], daten["beste_serie"]) == (0, 0, 0)
    assert daten["themen"] == [
        {
            "slug": "php",
            "titel": "Php",
            "richtig": 0,
            "falsch": 0,
            "trefferquote_prozent": None,
            "karten_je_fach": [0, 0, 0, 0, 0],
            "faellig": 0,
        }
    ]


def test_statistik_je_thema(client_angemeldet: APIClient, nutzer: User) -> None:
    """Treffer, Fächer und Fälliges werden je Thema gezählt; pausierte Themen fehlen."""
    php = baue_fragen(4, slug="php", reihenfolge=1, gelesen=nutzer)
    baue_fragen(2, slug="englisch", reihenfolge=2, aktiv=False)
    m.Karteikarte.objects.create(
        nutzer=nutzer, frage=php[0], fach=3, faellig_am=HEUTE, richtig=3, falsch=1
    )
    m.Karteikarte.objects.create(
        nutzer=nutzer,
        frage=php[1],
        fach=1,
        faellig_am=HEUTE + timedelta(days=1),
        richtig=0,
        falsch=2,
    )
    m.HeimwegRunde.objects.create(nutzer=nutzer, beendet_am=timezone.now(), beste_serie=7)

    daten = client_angemeldet.get(reverse("heimweg-statistik")).json()

    assert [t["slug"] for t in daten["themen"]] == ["php"]
    php_stand = daten["themen"][0]
    assert (php_stand["richtig"], php_stand["falsch"]) == (3, 3)
    assert php_stand["trefferquote_prozent"] == 50
    assert php_stand["karten_je_fach"] == [1, 0, 1, 0, 0]
    assert php_stand["faellig"] == 1
    assert (daten["faellig"], daten["runden_beendet"], daten["beste_serie"]) == (1, 1, 7)


def test_statistik_zaehlt_nur_eigene_karten(client_angemeldet: APIClient, nutzer: User) -> None:
    """Karten anderer Nutzer fließen nicht ein."""
    fragen = baue_fragen(2, gelesen=nutzer)
    fremder = User.objects.create_user(username="fremd", password="geheim-123")
    m.Karteikarte.objects.create(
        nutzer=fremder, frage=fragen[0], fach=2, faellig_am=HEUTE, richtig=5, falsch=0
    )

    daten = client_angemeldet.get(reverse("heimweg-statistik")).json()

    assert daten["themen"][0]["richtig"] == 0
    assert daten["faellig"] == 0
