"""Tests für die Jahresprojekt-Ansicht (Backlog G7): Steckbrief, Freischaltung, Fortschritt, Import.

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

import copy
from pathlib import Path
from typing import Any

import pytest
import yaml
from django.conf import settings
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient

from lernen import models as m
from lernen.inhalte_import import importiere_inhalte
from tests.fabrik import Inhalte
from tests.test_inhalte_import import fehler_von, lektion_daten, schreibe

pytestmark = pytest.mark.django_db


def baue_projekt(anzahl: int = 3) -> list[m.Projektbauteil]:
    """Legt den Gesamtsteckbrief und mehrere Bauteile an.

    Args:
        anzahl: Anzahl der Bauteile.

    Returns:
        Die Bauteile in Reihenfolge.
    """
    m.Jahresprojekt.objects.create(titel="Projekt", ziel="Ziel", sinn="Sinn", umfang="Umfang")
    return [
        m.Projektbauteil.objects.create(
            slug=f"teil-{nr}",
            titel=f"Teil {nr}",
            ziel="Ziel",
            sinn="Sinn",
            abdeckung="Abdeckung",
            zeit="Woche 1",
            stufe=1,
            reihenfolge=nr,
        )
        for nr in range(1, anzahl + 1)
    ]


def lade(client: APIClient) -> Any:
    """Ruft `/api/jahresprojekt/` ab.

    Args:
        client: Angemeldeter API-Client.

    Returns:
        Den JSON-Inhalt der Antwort.
    """
    antwort = client.get(reverse("jahresprojekt"))
    assert antwort.status_code == 200
    return antwort.json()


def abschluss(client: APIClient, bauteil: m.Projektbauteil, wert: Any) -> Any:
    """Setzt den Abschluss eines Bauteils.

    Args:
        client: Angemeldeter API-Client.
        bauteil: Das Bauteil.
        wert: Wert von `abgeschlossen`.

    Returns:
        Die Antwort des Servers.
    """
    return client.put(
        reverse("bauteil-abschluss", kwargs={"pk": bauteil.pk}),
        {"abgeschlossen": wert},
        format="json",
    )


# --- Ansicht und Freischaltung ----------------------------------------------------


def test_ohne_projekt_404(client_angemeldet: APIClient) -> None:
    """Ohne importiertes Jahresprojekt gibt es 404 statt eines leeren Objekts."""
    assert client_angemeldet.get(reverse("jahresprojekt")).status_code == 404


def test_steckbrief_und_alle_bauteile_sind_lesbar(client_angemeldet: APIClient) -> None:
    """Auch gesperrte Bauteile zeigen ihren vollständigen Steckbrief."""
    baue_projekt(3)

    daten = lade(client_angemeldet)

    assert (daten["titel"], daten["ziel"], daten["sinn"], daten["umfang"]) == (
        "Projekt",
        "Ziel",
        "Sinn",
        "Umfang",
    )
    assert (daten["abgeschlossen"], daten["gesamt"]) == (0, 3)
    letztes = daten["bauteile"][2]
    assert (letztes["titel"], letztes["ziel"], letztes["sinn"]) == ("Teil 3", "Ziel", "Sinn")
    assert (letztes["abdeckung"], letztes["zeit"], letztes["stufe"]) == ("Abdeckung", "Woche 1", 1)


def test_nur_das_erste_bauteil_ist_zu_beginn_bearbeitbar(client_angemeldet: APIClient) -> None:
    """Bauteil 1 ist offen, die übrigen sind gesperrt (aber lesbar)."""
    baue_projekt(3)

    bauteile = lade(client_angemeldet)["bauteile"]

    assert [(b["status"], b["bearbeitbar"]) for b in bauteile] == [
        ("offen", True),
        ("gesperrt", False),
        ("gesperrt", False),
    ]
    assert [b["nummer"] for b in bauteile] == [1, 2, 3]


def test_abschliessen_schaltet_das_naechste_frei(client_angemeldet: APIClient) -> None:
    """Nach Bauteil 1 wird Bauteil 2 offen; abgeschlossene bleiben bearbeitbar."""
    teile = baue_projekt(3)

    antwort = abschluss(client_angemeldet, teile[0], True)

    assert antwort.status_code == 200
    bauteile = antwort.json()["bauteile"]
    assert [(b["status"], b["bearbeitbar"]) for b in bauteile] == [
        ("abgeschlossen", True),
        ("offen", True),
        ("gesperrt", False),
    ]
    assert antwort.json()["abgeschlossen"] == 1
    assert bauteile[0]["abgeschlossen_am"] is not None


def test_gesperrtes_bauteil_laesst_sich_nicht_abschliessen(client_angemeldet: APIClient) -> None:
    """Bauteil 2 ohne Bauteil 1 ergibt 409 und speichert nichts."""
    teile = baue_projekt(3)

    antwort = abschluss(client_angemeldet, teile[1], True)

    assert antwort.status_code == 409
    assert not m.BauteilAbschluss.objects.exists()


def test_wiederoeffnen_nur_wenn_kein_spaeteres_fertig_ist(client_angemeldet: APIClient) -> None:
    """Ein Bauteil lässt sich zurücknehmen, solange das folgende nicht abgeschlossen ist."""
    teile = baue_projekt(3)
    abschluss(client_angemeldet, teile[0], True)
    abschluss(client_angemeldet, teile[1], True)

    gesperrt = abschluss(client_angemeldet, teile[0], False)
    frei = abschluss(client_angemeldet, teile[1], False)
    danach = abschluss(client_angemeldet, teile[0], False)

    assert (gesperrt.status_code, frei.status_code, danach.status_code) == (409, 200, 200)
    assert [b["status"] for b in danach.json()["bauteile"]] == ["offen", "gesperrt", "gesperrt"]


def test_abschliessen_ist_wiederholbar(client_angemeldet: APIClient) -> None:
    """Zweimal abschließen ergibt keinen Fehler und keinen doppelten Eintrag."""
    teile = baue_projekt(2)

    abschluss(client_angemeldet, teile[0], True)
    zweites = abschluss(client_angemeldet, teile[0], True)

    assert zweites.status_code == 200
    assert m.BauteilAbschluss.objects.count() == 1


@pytest.mark.parametrize("koerper", [{}, {"abgeschlossen": "vielleicht"}, {"erledigt": True}])
def test_ungueltiger_abschluss_ist_400(client_angemeldet: APIClient, koerper: Any) -> None:
    """Fehlendes oder unpassendes Feld ergibt 400."""
    teile = baue_projekt(2)

    antwort = client_angemeldet.put(
        reverse("bauteil-abschluss", kwargs={"pk": teile[0].pk}), koerper, format="json"
    )

    assert antwort.status_code == 400


def test_abschluss_gilt_je_nutzer(client_angemeldet: APIClient, nutzer: User) -> None:
    """Der Abschluss eines anderen Nutzers schaltet nichts frei."""
    teile = baue_projekt(2)
    fremder = User.objects.create_user(username="fremd", password="geheim-123")
    m.BauteilAbschluss.objects.create(nutzer=fremder, bauteil=teile[0])

    bauteile = lade(client_angemeldet)["bauteile"]

    assert [b["status"] for b in bauteile] == ["offen", "gesperrt"]
    assert m.BauteilAbschluss.objects.filter(nutzer=nutzer).count() == 0


def test_anmeldung_und_unbekanntes_bauteil(client_angemeldet: APIClient) -> None:
    """Ohne Anmeldung 401, unbekannte Bauteile 404."""
    baue_projekt(1)

    assert APIClient().get(reverse("jahresprojekt")).status_code == 401
    assert (
        client_angemeldet.put(
            reverse("bauteil-abschluss", kwargs={"pk": 99999}),
            {"abgeschlossen": True},
            format="json",
        ).status_code
        == 404
    )


# --- Projekttage und Fortschritt ----------------------------------------------------


def baue_projekttag(
    inhalte: Inhalte, bauteil: m.Projektbauteil | None, nummer: int = 1
) -> m.Projekttag:
    """Legt einen Projekttag mit eigener Woche an.

    Args:
        inhalte: Die Test-Inhalte.
        bauteil: Das Bauteil, zu dem der Tag gehört, oder None.
        nummer: Nummer der Woche (muss je Aufruf verschieden sein).

    Returns:
        Den Projekttag.
    """
    woche = m.Lektion.objects.create(
        phase=inhalte.phase, titel=f"W{nummer}", slug=f"w{nummer}", reihenfolge=10 + nummer
    )
    return m.Projekttag.objects.create(
        lektion=woche, bauteil=bauteil, titel=f"Tag {nummer}", beschreibung="Bauen"
    )


def erledigt(client: APIClient, tag: m.Projekttag, wert: Any) -> Any:
    """Setzt den Erledigt-Zustand eines Projekttags.

    Args:
        client: Angemeldeter API-Client.
        tag: Der Projekttag.
        wert: Wert von `erledigt`.

    Returns:
        Die Antwort des Servers.
    """
    return client.put(
        reverse("projekttag-erledigt", kwargs={"pk": tag.pk}), {"erledigt": wert}, format="json"
    )


def test_fortschritt_pro_bauteil_zaehlt_projekttage(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Der Stand zeigt erledigte und alle Projekttage je Bauteil."""
    teile = baue_projekt(2)
    erster = baue_projekttag(inhalte, teile[0], 1)
    baue_projekttag(inhalte, teile[0], 2)
    baue_projekttag(inhalte, teile[1], 3)

    assert erledigt(client_angemeldet, erster, True).json() == {"erledigt": True}
    bauteile = lade(client_angemeldet)["bauteile"]

    assert [(b["projekttage_erledigt"], b["projekttage_gesamt"]) for b in bauteile] == [
        (1, 2),
        (0, 1),
    ]


def test_projekttag_zuruecknehmen(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Ein erledigter Projekttag lässt sich wieder zurücknehmen."""
    teile = baue_projekt(1)
    tag = baue_projekttag(inhalte, teile[0])
    erledigt(client_angemeldet, tag, True)

    erledigt(client_angemeldet, tag, False)

    assert lade(client_angemeldet)["bauteile"][0]["projekttage_erledigt"] == 0


def test_projekttag_gesperrter_bauteile_ist_409(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Projekttage eines gesperrten Bauteils sind lesbar, aber nicht erledigbar."""
    teile = baue_projekt(2)
    tag = baue_projekttag(inhalte, teile[1])

    antwort = erledigt(client_angemeldet, tag, True)

    assert antwort.status_code == 409
    assert not m.ProjekttagErledigt.objects.exists()


def test_projekttag_abgeschlossenes_bauteil_bleibt_offen(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Nach dem Abschluss lässt sich am Bauteil weiter arbeiten."""
    teile = baue_projekt(2)
    tag = baue_projekttag(inhalte, teile[0])
    abschluss(client_angemeldet, teile[0], True)

    assert erledigt(client_angemeldet, tag, True).status_code == 200


def test_projekttag_ohne_bauteil_ist_immer_erledigbar(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Ein Projekttag ohne Bauteil unterliegt keiner Sperre."""
    baue_projekt(2)
    tag = baue_projekttag(inhalte, None)

    assert erledigt(client_angemeldet, tag, True).status_code == 200


@pytest.mark.parametrize("koerper", [{}, {"erledigt": "ja"}, {"abgeschlossen": True}])
def test_projekttag_ungueltig_ist_400(
    client_angemeldet: APIClient, inhalte: Inhalte, koerper: Any
) -> None:
    """Fehlendes oder unpassendes Feld ergibt 400."""
    tag = baue_projekttag(inhalte, None)

    antwort = client_angemeldet.put(
        reverse("projekttag-erledigt", kwargs={"pk": tag.pk}), koerper, format="json"
    )

    assert antwort.status_code == 400


def test_projekttag_pausiertes_thema_und_unbekannt(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Projekttage pausierter Themen und unbekannte Projekttage ergeben 404."""
    tag = baue_projekttag(inhalte, None)
    m.Thema.objects.filter(pk=inhalte.thema.pk).update(aktiv=False)

    assert erledigt(client_angemeldet, tag, True).status_code == 404
    unbekannt = client_angemeldet.put(
        reverse("projekttag-erledigt", kwargs={"pk": 99999}), {"erledigt": True}, format="json"
    )
    assert unbekannt.status_code == 404


def test_woche_zeigt_erledigt_und_bauteil(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Die Wochenansicht nennt Bauteil und Erledigt-Stand des Projekttags."""
    teile = baue_projekt(1)
    tag = baue_projekttag(inhalte, teile[0])
    erledigt(client_angemeldet, tag, True)

    daten = client_angemeldet.get(reverse("lektion", kwargs={"pk": tag.lektion_id})).json()

    assert (daten["projekttag"]["bauteil"], daten["projekttag"]["erledigt"]) == ("teil-1", True)


# --- Import ---------------------------------------------------------------------


def projekt_yaml() -> dict[str, Any]:
    """Baut ein gültiges `jahresprojekt.yaml` mit zwei Bauteilen.

    Returns:
        Den Inhalt der Datei als Dictionary.
    """
    bauteil = {
        "titel": "Erstes",
        "ziel": "Z",
        "sinn": "S",
        "abdeckung": "A",
        "zeit": "Woche 1",
        "stufe": 1,
    }
    return {
        "titel": "Projekt",
        "ziel": "Z",
        "sinn": "S",
        "umfang": "U",
        "bauteile": [
            {"slug": "erstes", **bauteil},
            {"slug": "zweites", **{**bauteil, "titel": "Zweites", "stufe": 2}},
        ],
    }


def schreibe_projekt(wurzel: Path, daten: dict[str, Any]) -> None:
    """Schreibt `jahresprojekt.yaml` in den Inhaltsordner.

    Args:
        wurzel: Inhaltsordner.
        daten: Der Inhalt der Datei.
    """
    (wurzel / "jahresprojekt.yaml").write_text(
        yaml.safe_dump(daten, allow_unicode=True), encoding="utf-8"
    )


def test_import_legt_steckbrief_und_bauteile_an(tmp_path: Path) -> None:
    """Gesamtsteckbrief und Bauteile entstehen in Dateireihenfolge."""
    schreibe(tmp_path)
    schreibe_projekt(tmp_path, projekt_yaml())

    importiere_inhalte(tmp_path)

    assert m.Jahresprojekt.objects.get().titel == "Projekt"
    assert list(m.Projektbauteil.objects.values_list("slug", "reihenfolge", "stufe")) == [
        ("erstes", 1, 1),
        ("zweites", 2, 2),
    ]


def test_import_ist_wiederholbar_und_tauscht_reihenfolge(tmp_path: Path) -> None:
    """Ein zweiter Import dupliziert nichts und kann die Reihenfolge ändern."""
    schreibe(tmp_path)
    daten = projekt_yaml()
    schreibe_projekt(tmp_path, daten)
    importiere_inhalte(tmp_path)

    daten["bauteile"].reverse()
    schreibe_projekt(tmp_path, daten)
    importiere_inhalte(tmp_path)

    assert m.Jahresprojekt.objects.count() == 1
    assert list(m.Projektbauteil.objects.values_list("slug", flat=True)) == ["zweites", "erstes"]


def test_import_loescht_keine_bauteile_aber_warnt(tmp_path: Path) -> None:
    """Fehlt ein Bauteil in der Datei, bleibt es samt Fortschritt und wird gemeldet."""
    schreibe(tmp_path)
    daten = projekt_yaml()
    schreibe_projekt(tmp_path, daten)
    importiere_inhalte(tmp_path)
    daten["bauteile"].pop()
    schreibe_projekt(tmp_path, daten)

    bericht = importiere_inhalte(tmp_path)

    assert m.Projektbauteil.objects.count() == 2
    assert any("zweites" in warnung for warnung in bericht.warnungen)


@pytest.mark.parametrize(
    ("aenderung", "teil"),
    [
        (lambda d: d["bauteile"][0].update(slug="Gross Schrift"), "slug"),
        (lambda d: d["bauteile"][0].update(stufe=7), "stufe"),
        (lambda d: d["bauteile"][0].update(stufe=True), "stufe"),
        (lambda d: d["bauteile"][1].update(slug="erstes"), "mehrfach"),
        (lambda d: d["bauteile"][0].pop("zeit"), "zeit"),
        (lambda d: d.update(bauteile=[]), "bauteile"),
        (lambda d: d.pop("umfang"), "umfang"),
    ],
)
def test_import_lehnt_fehlerhaften_steckbrief_ab(tmp_path: Path, aenderung: Any, teil: str) -> None:
    """Fehlerhafte Angaben werden benannt, nichts wird gespeichert."""
    schreibe(tmp_path)
    daten = projekt_yaml()
    aenderung(daten)
    schreibe_projekt(tmp_path, daten)

    meldungen = fehler_von(tmp_path)

    assert any(teil in meldung for meldung in meldungen)
    assert not m.Jahresprojekt.objects.exists()
    assert not m.Lektion.objects.exists()


def test_import_verknuepft_projekttag_mit_bauteil(tmp_path: Path) -> None:
    """`bauteil` im Projekttag der Wochendatei zeigt auf das Bauteil."""
    woche = copy.deepcopy(lektion_daten())
    woche["projekttag"] = {"titel": "Tag", "beschreibung": "Bauen", "bauteil": "erstes"}
    schreibe(tmp_path, woche)
    schreibe_projekt(tmp_path, projekt_yaml())

    importiere_inhalte(tmp_path)

    assert m.Projekttag.objects.get().bauteil.slug == "erstes"  # type: ignore[union-attr]


def test_import_lehnt_unbekanntes_bauteil_im_projekttag_ab(tmp_path: Path) -> None:
    """Ein Projekttag mit unbekanntem Bauteil verhindert den Import."""
    woche = copy.deepcopy(lektion_daten())
    woche["projekttag"] = {"titel": "Tag", "beschreibung": "Bauen", "bauteil": "gibt-es-nicht"}
    schreibe(tmp_path, woche)
    schreibe_projekt(tmp_path, projekt_yaml())

    assert any("gibt-es-nicht" in meldung for meldung in fehler_von(tmp_path))
    assert not m.Lektion.objects.exists()


def test_mitgelieferte_datei_ist_gueltig() -> None:
    """Die echte `inhalte/jahresprojekt.yaml` hat acht Bauteile, aufsteigend nach Stufe."""
    daten = yaml.safe_load(
        (Path(settings.BASE_DIR) / "inhalte" / "jahresprojekt.yaml").read_text("utf-8")
    )

    stufen = [b["stufe"] for b in daten["bauteile"]]
    assert len(daten["bauteile"]) == 8
    assert stufen == sorted(stufen)
    assert stufen[0] == 1 and stufen[-1] == 6
