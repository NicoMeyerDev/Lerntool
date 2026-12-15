"""Tests für die mitgelieferten Inhalte von Woche 17 (Backlog G14).

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

from pathlib import Path

import pytest
from django.conf import settings

from lernen import models as m
from lernen.inhalte_import import importiere_inhalte

pytestmark = pytest.mark.django_db

QUELLEN_PRAEFIXE = (
    "https://laravel.com/docs/",
    "https://api.laravel.com/docs/",
    "https://www.php.net/manual/",
    "https://developer.mozilla.org/",
    "https://getcomposer.org/doc/",
    "https://eur-lex.europa.eu/",
    "https://owasp.org/",
    "https://cheatsheetseries.owasp.org/",
    "https://docs.djangoproject.com/",
    "https://docs.python.org/",
    "https://www8.garmin.com/xmlschemas/",
    "https://www.w3.org/TR/",
    "https://react.dev/",
    "https://spec.openapis.org/",
    "https://learn.openapis.org/",
    "https://api-security.owasp.org/",
    "https://yaml.org/",
    "https://community.owasp.org/",
    "https://www.django-rest-framework.org/",
)


@pytest.fixture
def woche_17() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 17 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-17-authentifizierung-tokens")


def test_woche_17_startmaske_und_kapitel(woche_17: m.Lektion) -> None:
    """Woche 17 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_17.abschnitte.all())

    assert woche_17.woche == 17
    assert all([woche_17.ziel, woche_17.sinn, woche_17.zeit])
    assert [k.titel for k in kapitel] == [
        "Was ein Token ist",
        "Passwörter speichern und prüfen",
        "Login-Route und Token ausstellen",
        "Tokens eingrenzen, widerrufen und ablaufen lassen",
        "Brute Force und Rate Limiting",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_17.quellen.count() >= 5
    assert all(q.url.startswith(QUELLEN_PRAEFIXE) for q in woche_17.quellen.all())


def test_woche_17_steht_in_der_richtigen_reihenfolge(woche_17: m.Lektion) -> None:
    """Die Wochen der Phase sind aufsteigend sortiert, Woche 17 eröffnet die Phase."""
    reihenfolge = [
        woche for woche in woche_17.phase.lektionen.values_list("woche", flat=True) if woche
    ]

    assert reihenfolge == sorted(reihenfolge)
    assert reihenfolge[0] == 17
    assert woche_17.phase.slug == "login-rechte-jobs"


def test_woche_17_hat_quiz_aufgaben_und_fragenpool(woche_17: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und drei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_17.abschnitte.all():
        assert kapitel.quiz.fragen.count() == 3
        assert kapitel.aufgaben.count() == 3
    assert woche_17.test.fragen.count() == 15


def test_woche_17_projekttag_gehoert_zum_bauteil_login(woche_17: m.Lektion) -> None:
    """Der Projekttag gehört zum Bauteil „Datenbank, TCX-Import, OpenAPI und erste Tests“."""
    assert woche_17.projekttag.bauteil is not None
    assert woche_17.projekttag.bauteil.slug == "login-rollen-queue-wochenbericht"


def test_woche_17_richtige_antwort_ist_nicht_immer_vorn(woche_17: m.Lektion) -> None:
    """Die richtige Antwort steht in Quiz und Test nicht immer an derselben Stelle.

    Das Backend mischt diese Antworten nicht. Stünde die richtige immer vorn, wäre sie erratbar.
    """
    fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=woche_17)) + list(
        woche_17.test.fragen.all()
    )
    stellen = [next(i for i, a in enumerate(f.antworten.all()) if a.ist_richtig) for f in fragen]

    assert len(stellen) == 30
    assert set(stellen) == {0, 1, 2}
    assert stellen.count(0) <= 12
