"""Tests für die mitgelieferten Inhalte von Woche 21 (Backlog G14).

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
def woche_21() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 21 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-21-caching")


def test_woche_21_startmaske_und_kapitel(woche_21: m.Lektion) -> None:
    """Woche 21 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_21.abschnitte.all())

    assert woche_21.woche == 21
    assert all([woche_21.ziel, woche_21.sinn, woche_21.zeit])
    assert [k.titel for k in kapitel] == [
        "Warum zwischenspeichern?",
        "Werte schreiben und lesen",
        "Wochenwerte mit remember zwischenspeichern",
        "Einträge aktuell halten",
        "Cache, der fremde Daten zeigt",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == [1, 1, 2, 2, 3]
    assert woche_21.quellen.count() >= 5
    assert all(q.url.startswith(QUELLEN_PRAEFIXE) for q in woche_21.quellen.all())


def test_woche_21_steht_in_der_richtigen_reihenfolge(woche_21: m.Lektion) -> None:
    """Die Wochen der Phase sind aufsteigend sortiert, Woche 21 kommt nach Woche 20."""
    reihenfolge = [
        woche for woche in woche_21.phase.lektionen.values_list("woche", flat=True) if woche
    ]

    assert reihenfolge == sorted(reihenfolge)
    assert reihenfolge.index(21) > reihenfolge.index(20)


def test_woche_21_hat_quiz_aufgaben_und_fragenpool(woche_21: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und drei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_21.abschnitte.all():
        assert kapitel.quiz.fragen.count() == 3
        assert kapitel.aufgaben.count() == 3
    assert woche_21.test.fragen.count() == 15


def test_woche_21_projekttag_gehoert_zum_bauteil_login(woche_21: m.Lektion) -> None:
    """Der Projekttag gehört zum Bauteil „Login, Rollen, Queue und Wochenbericht“."""
    assert woche_21.projekttag.bauteil is not None
    assert woche_21.projekttag.bauteil.slug == "login-rollen-queue-wochenbericht"


def test_woche_21_richtige_antwort_ist_nicht_immer_vorn(woche_21: m.Lektion) -> None:
    """Die richtige Antwort steht in Quiz und Test nicht immer an derselben Stelle.

    Das Backend mischt diese Antworten nicht. Stünde die richtige immer vorn, wäre sie erratbar.
    """
    fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=woche_21)) + list(
        woche_21.test.fragen.all()
    )
    stellen = [next(i for i, a in enumerate(f.antworten.all()) if a.ist_richtig) for f in fragen]

    assert len(stellen) == 30
    assert set(stellen) == {0, 1, 2}
    assert stellen.count(0) <= 12
