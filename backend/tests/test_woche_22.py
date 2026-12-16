"""Tests für die mitgelieferten Inhalte von Woche 22 (Backlog G14).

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
def woche_22() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 22 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-22-scheduler")


def test_woche_22_startmaske_und_kapitel(woche_22: m.Lektion) -> None:
    """Woche 22 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_22.abschnitte.all())

    assert woche_22.woche == 22
    assert all([woche_22.ziel, woche_22.sinn, woche_22.zeit])
    assert [k.titel for k in kapitel] == [
        "Warum geplante Aufgaben?",
        "Aufgaben anlegen",
        "Wann läuft die Aufgabe?",
        "Überschneidungen, mehrere Server und Hooks",
        "Gestohlene Tokens und sichere geplante Aufgaben",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == [1, 1, 2, 2, 3]
    assert woche_22.quellen.count() >= 5
    assert all(q.url.startswith(QUELLEN_PRAEFIXE) for q in woche_22.quellen.all())


def test_woche_22_steht_in_der_richtigen_reihenfolge(woche_22: m.Lektion) -> None:
    """Die Wochen der Phase sind aufsteigend sortiert, Woche 22 kommt nach Woche 21."""
    reihenfolge = [
        woche for woche in woche_22.phase.lektionen.values_list("woche", flat=True) if woche
    ]

    assert reihenfolge == sorted(reihenfolge)
    assert reihenfolge.index(22) > reihenfolge.index(21)


def test_woche_22_hat_quiz_aufgaben_und_fragenpool(woche_22: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und drei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_22.abschnitte.all():
        assert kapitel.quiz.fragen.count() == 3
        assert kapitel.aufgaben.count() == 3
    assert woche_22.test.fragen.count() == 15


def test_woche_22_projekttag_gehoert_zum_bauteil_login(woche_22: m.Lektion) -> None:
    """Der Projekttag gehört zum Bauteil „Login, Rollen, Queue und Wochenbericht“."""
    assert woche_22.projekttag.bauteil is not None
    assert woche_22.projekttag.bauteil.slug == "login-rollen-queue-wochenbericht"


def test_woche_22_richtige_antwort_ist_nicht_immer_vorn(woche_22: m.Lektion) -> None:
    """Die richtige Antwort steht in Quiz und Test nicht immer an derselben Stelle.

    Das Backend mischt diese Antworten nicht. Stünde die richtige immer vorn, wäre sie erratbar.
    """
    fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=woche_22)) + list(
        woche_22.test.fragen.all()
    )
    stellen = [next(i for i, a in enumerate(f.antworten.all()) if a.ist_richtig) for f in fragen]

    assert len(stellen) == 30
    assert set(stellen) == {0, 1, 2}
    assert stellen.count(0) <= 12
