"""Datenmodell für Lerninhalte und Lernfortschritt.

Aufbau der Inhalte (siehe docs/ENTSCHEIDUNGEN.md, Abschnitt B1 und G3):

    Thema → Phase → Lektion → Abschnitt
    Seit der Neuplanung 2027 heißen die Ebenen in der Oberfläche
    Stufe (= Phase), Woche (= Lektion, mit Startmaske) und Kapitel (= Abschnitt).
    Die Namen im Code bleiben, damit API und Fortschritt stabil bleiben.
    Lektion   1:0..1 Projekttag (Freitag der Woche)
    Abschnitt 1:1 Quiz        (Quiz nach jedem Abschnitt)
    Lektion   1:1 Test        (Test nach jedem Themenfeld, max. 30 Minuten)
    Phase     1:n Projektaufgabe
    Quiz/Test 1:n Frage 1:n Antwort (höchstens eine richtig; „mindestens eine“
                                     prüft der spätere Import der Inhalte)
    Lektion   1:n Quelle      (Quellenangaben mit Link)

Fortschritt speichert pro Nutzer, was erledigt ist und mit welchem Ergebnis.
"""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q

#: Obergrenze für die Dauer eines Tests in Minuten (CLAUDE.md, Abschnitt 5).
TEST_MAX_MINUTEN = 30
#: Schwierigkeit eines Kapitels: 1 (leicht) bis 5 (schwer).
SCHWIERIGKEIT_MIN = 1
SCHWIERIGKEIT_MAX = 5


class Thema(models.Model):
    """Oberstes Lerngebiet, z. B. „PHP/Laravel“ oder „Englisch“."""

    titel = models.CharField(max_length=200)
    slug = models.SlugField(max_length=100, unique=True)
    beschreibung = models.TextField(blank=True)
    reihenfolge = models.PositiveIntegerField(unique=True)
    aktiv = models.BooleanField(
        default=True,
        help_text="Pausierte Themen bleiben im Repo, werden aber nicht angezeigt.",
    )

    class Meta:
        """Sortierung und Anzeigenamen."""

        ordering = ["reihenfolge"]
        verbose_name = "Thema"
        verbose_name_plural = "Themen"

    def __str__(self) -> str:
        """Gibt den Titel zurück."""
        return self.titel


class Phase(models.Model):
    """Stufe eines Themas, z. B. „PHP-Basics“ im Thema PHP/Laravel.

    In der Qualifizierung entspricht eine Phase einer der sechs Stufen (zwei Monate).
    """

    thema = models.ForeignKey(Thema, on_delete=models.CASCADE, related_name="phasen")
    titel = models.CharField(max_length=200)
    slug = models.SlugField(max_length=100)
    beschreibung = models.TextField(blank=True)
    monate = models.CharField(
        max_length=20, blank=True, help_text="Monate im Qualifizierungsplan, z. B. „1–2“."
    )
    reihenfolge = models.PositiveIntegerField()

    class Meta:
        """Sortierung, Eindeutigkeit innerhalb des Themas und Anzeigenamen."""

        ordering = ["thema__reihenfolge", "reihenfolge"]
        verbose_name = "Stufe"
        verbose_name_plural = "Stufen"
        constraints = [
            models.UniqueConstraint(
                fields=["thema", "reihenfolge"], name="phase_reihenfolge_je_thema"
            ),
            models.UniqueConstraint(fields=["thema", "slug"], name="phase_slug_je_thema"),
        ]

    def __str__(self) -> str:
        """Gibt den Titel zurück."""
        return self.titel


class Lektion(models.Model):
    """Eine Woche (Modul) innerhalb einer Stufe, z. B. „Arrays“. Endet mit einem Test.

    Die Startmaske der Woche besteht aus Thema (`titel`), `ziel`, `sinn`, `zeit` und den
    Quellen. Am Freitag steht ein optionaler Projekttag.
    """

    phase = models.ForeignKey(Phase, on_delete=models.CASCADE, related_name="lektionen")
    titel = models.CharField(max_length=200)
    slug = models.SlugField(max_length=100)
    zusammenfassung = models.TextField(blank=True)
    woche = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="Nummer der Woche im Plan (1 bis 48), falls bekannt."
    )
    ziel = models.TextField(blank=True, help_text="Startmaske: Was kannst du nach der Woche?")
    sinn = models.TextField(blank=True, help_text="Startmaske: Sinn und Zweck der Woche.")
    zeit = models.CharField(
        max_length=100, blank=True, help_text="Startmaske: Zeitaufwand, z. B. „5 Tage, 1–2 Std.“."
    )
    reihenfolge = models.PositiveIntegerField()

    class Meta:
        """Sortierung, Eindeutigkeit innerhalb der Phase und Anzeigenamen."""

        ordering = ["phase__thema__reihenfolge", "phase__reihenfolge", "reihenfolge"]
        verbose_name = "Woche"
        verbose_name_plural = "Wochen"
        constraints = [
            models.UniqueConstraint(
                fields=["phase", "reihenfolge"], name="lektion_reihenfolge_je_phase"
            ),
            models.UniqueConstraint(fields=["phase", "slug"], name="lektion_slug_je_phase"),
        ]

    def __str__(self) -> str:
        """Gibt den Titel zurück."""
        return self.titel


class Quelle(models.Model):
    """Quellenangabe einer Lektion mit Link (Pflicht laut CLAUDE.md, Abschnitt 5)."""

    lektion = models.ForeignKey(Lektion, on_delete=models.CASCADE, related_name="quellen")
    titel = models.CharField(max_length=300)
    url = models.URLField(max_length=500)

    class Meta:
        """Anzeigenamen und Eindeutigkeit des Links je Lektion."""

        verbose_name = "Quelle"
        verbose_name_plural = "Quellen"
        constraints = [
            models.UniqueConstraint(fields=["lektion", "url"], name="quelle_url_je_lektion"),
        ]

    def __str__(self) -> str:
        """Gibt Titel und Link zurück."""
        return f"{self.titel} ({self.url})"


class Abschnitt(models.Model):
    """Ein Kapitel einer Woche. Inhalt als Markdown. Endet mit einem Quiz.

    Die Schwierigkeit steigt innerhalb einer Woche von Kapitel zu Kapitel (oder bleibt gleich).
    """

    lektion = models.ForeignKey(Lektion, on_delete=models.CASCADE, related_name="abschnitte")
    titel = models.CharField(max_length=200)
    inhalt = models.TextField(help_text="Lerntext als Markdown.")
    schwierigkeit = models.PositiveSmallIntegerField(
        default=SCHWIERIGKEIT_MIN,
        validators=[MinValueValidator(SCHWIERIGKEIT_MIN), MaxValueValidator(SCHWIERIGKEIT_MAX)],
        help_text="1 (leicht) bis 5 (schwer).",
    )
    reihenfolge = models.PositiveIntegerField()

    class Meta:
        """Sortierung, Eindeutigkeit innerhalb der Lektion und Anzeigenamen."""

        ordering = ["lektion", "reihenfolge"]
        verbose_name = "Kapitel"
        verbose_name_plural = "Kapitel"
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    schwierigkeit__gte=SCHWIERIGKEIT_MIN, schwierigkeit__lte=SCHWIERIGKEIT_MAX
                ),
                name="abschnitt_schwierigkeit_1_bis_5",
            ),
            models.UniqueConstraint(
                fields=["lektion", "reihenfolge"], name="abschnitt_reihenfolge_je_lektion"
            ),
        ]

    def __str__(self) -> str:
        """Gibt den Titel zurück."""
        return self.titel


class Projekttag(models.Model):
    """Projekttag am Freitag einer Woche: eine Anwendungsaufgabe zum Jahresprojekt.

    Erledigt-Stände stehen in `ProjekttagErledigt`; das Bauteil gehört zum Jahresprojekt (G7).
    """

    lektion = models.OneToOneField(Lektion, on_delete=models.CASCADE, related_name="projekttag")
    bauteil = models.ForeignKey(
        "Projektbauteil",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="projekttage",
        help_text="Bauteil des Jahresprojekts, an dem an diesem Tag gearbeitet wird.",
    )
    titel = models.CharField(max_length=200)
    beschreibung = models.TextField(help_text="Aufgabenstellung als Markdown.")

    class Meta:
        """Anzeigenamen."""

        verbose_name = "Projekttag"
        verbose_name_plural = "Projekttage"

    def __str__(self) -> str:
        """Gibt den Titel zurück."""
        return self.titel


class Aufgabe(models.Model):
    """Aktive Übungsaufgabe eines Kapitels („Anwenden“), z. B. ein Code-Puzzle.

    Der Aufbau von `daten` hängt vom Typ ab und wird in `lernen/aufgaben.py` geprüft. Es gibt
    keine Fortschrittsspeicherung (siehe docs/ENTSCHEIDUNGEN.md, G4).
    """

    TYPEN = [
        ("ausgabe_vorhersagen", "Ausgabe vorhersagen"),
        ("code_puzzle", "Code-Puzzle"),
        ("fehler_finden", "Fehler im Code finden"),
        ("begriff_finden", "Begriff finden"),
    ]

    abschnitt = models.ForeignKey(Abschnitt, on_delete=models.CASCADE, related_name="aufgaben")
    typ = models.CharField(max_length=30, choices=TYPEN)
    anweisung = models.TextField(help_text="Was der Lernende tun soll (kurz).")
    daten = models.JSONField(help_text="Typabhängige Inhalte inklusive Lösung.")
    erklaerung = models.TextField(blank=True, help_text="Begründung der Lösung.")
    reihenfolge = models.PositiveIntegerField()

    class Meta:
        """Sortierung, Eindeutigkeit innerhalb des Kapitels und Anzeigenamen."""

        ordering = ["abschnitt", "reihenfolge"]
        verbose_name = "Aufgabe"
        verbose_name_plural = "Aufgaben"
        constraints = [
            models.UniqueConstraint(
                fields=["abschnitt", "reihenfolge"], name="aufgabe_reihenfolge_je_abschnitt"
            ),
        ]

    def __str__(self) -> str:
        """Gibt Typ und Anweisung zurück."""
        return f"{self.get_typ_display()}: {self.anweisung[:50]}"


class Quiz(models.Model):
    """Kurzes Quiz am Ende eines Abschnitts."""

    abschnitt = models.OneToOneField(Abschnitt, on_delete=models.CASCADE, related_name="quiz")

    class Meta:
        """Anzeigenamen."""

        verbose_name = "Quiz"
        verbose_name_plural = "Quizze"

    def __str__(self) -> str:
        """Gibt den Abschnitt an, zu dem das Quiz gehört."""
        return f"Quiz: {self.abschnitt.titel}"


class Test(models.Model):
    """Test am Ende einer Lektion (Themenfeld) mit Zeitlimit von höchstens 30 Minuten."""

    lektion = models.OneToOneField(Lektion, on_delete=models.CASCADE, related_name="test")
    zeitlimit_minuten = models.PositiveSmallIntegerField(
        default=TEST_MAX_MINUTEN,
        validators=[MinValueValidator(1), MaxValueValidator(TEST_MAX_MINUTEN)],
    )

    class Meta:
        """Anzeigenamen und Grenzen des Zeitlimits."""

        verbose_name = "Test"
        verbose_name_plural = "Tests"
        constraints = [
            models.CheckConstraint(
                condition=Q(zeitlimit_minuten__gte=1, zeitlimit_minuten__lte=TEST_MAX_MINUTEN),
                name="test_zeitlimit_1_bis_30",
            ),
        ]

    def __str__(self) -> str:
        """Gibt die Lektion an, zu der der Test gehört."""
        return f"Test: {self.lektion.titel}"


class Frage(models.Model):
    """Frage mit Antwortmöglichkeiten. Gehört entweder zu einem Quiz oder zu einem Test."""

    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE, null=True, blank=True, related_name="fragen"
    )
    test = models.ForeignKey(
        Test, on_delete=models.CASCADE, null=True, blank=True, related_name="fragen"
    )
    text = models.TextField()
    erklaerung = models.TextField(
        blank=True, help_text="Kurze Begründung der richtigen Antwort für die Auswertung."
    )
    reihenfolge = models.PositiveIntegerField()

    class Meta:
        """Sortierung, Zuordnung zu genau einem Quiz oder Test und Anzeigenamen."""

        ordering = ["reihenfolge"]
        verbose_name = "Frage"
        verbose_name_plural = "Fragen"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(quiz__isnull=False, test__isnull=True)
                    | Q(quiz__isnull=True, test__isnull=False)
                ),
                name="frage_gehoert_zu_quiz_oder_test",
            ),
            models.UniqueConstraint(
                fields=["quiz", "reihenfolge"], name="frage_reihenfolge_je_quiz"
            ),
            models.UniqueConstraint(
                fields=["test", "reihenfolge"], name="frage_reihenfolge_je_test"
            ),
        ]

    def __str__(self) -> str:
        """Gibt den Anfang des Fragetexts zurück."""
        return self.text[:60]


class Antwort(models.Model):
    """Antwortmöglichkeit einer Frage. Pro Frage ist höchstens eine Antwort richtig."""

    frage = models.ForeignKey(Frage, on_delete=models.CASCADE, related_name="antworten")
    text = models.CharField(max_length=500)
    ist_richtig = models.BooleanField(default=False)
    reihenfolge = models.PositiveIntegerField()

    class Meta:
        """Sortierung, höchstens eine richtige Antwort je Frage und Anzeigenamen."""

        ordering = ["reihenfolge"]
        verbose_name = "Antwort"
        verbose_name_plural = "Antworten"
        constraints = [
            models.UniqueConstraint(
                fields=["frage"],
                condition=Q(ist_richtig=True),
                name="hoechstens_eine_richtige_antwort",
            ),
            models.UniqueConstraint(
                fields=["frage", "reihenfolge"], name="antwort_reihenfolge_je_frage"
            ),
        ]

    def __str__(self) -> str:
        """Gibt den Antworttext zurück."""
        return self.text


class Projektaufgabe(models.Model):
    """Kleines Praxisprojekt am Ende einer Phase."""

    phase = models.ForeignKey(Phase, on_delete=models.CASCADE, related_name="projektaufgaben")
    titel = models.CharField(max_length=200)
    beschreibung = models.TextField(help_text="Aufgabenstellung als Markdown.")
    reihenfolge = models.PositiveIntegerField()

    class Meta:
        """Sortierung, Eindeutigkeit innerhalb der Phase und Anzeigenamen."""

        ordering = ["phase", "reihenfolge"]
        verbose_name = "Projektaufgabe"
        verbose_name_plural = "Projektaufgaben"
        constraints = [
            models.UniqueConstraint(
                fields=["phase", "reihenfolge"], name="projektaufgabe_reihenfolge_je_phase"
            ),
        ]

    def __str__(self) -> str:
        """Gibt den Titel zurück."""
        return self.titel


#: Felder von Fortschritt, von denen genau eines gesetzt sein muss.
FORTSCHRITT_ZIELE = ("abschnitt", "quiz", "test", "projektaufgabe")


def _genau_ein_ziel() -> Q:
    """Baut die Bedingung „genau eines der Fortschritts-Ziele ist gesetzt“.

    Returns:
        Eine Q-Bedingung, die genau dann erfüllt ist, wenn von den Feldern in
        FORTSCHRITT_ZIELE genau eines nicht NULL ist.
    """
    bedingung = Q()
    for gesetzt in FORTSCHRITT_ZIELE:
        teil = Q(**{f"{gesetzt}__isnull": False})
        for feld in FORTSCHRITT_ZIELE:
            if feld != gesetzt:
                teil &= Q(**{f"{feld}__isnull": True})
        bedingung |= teil
    return bedingung


class Fortschritt(models.Model):
    """Erledigter Lernschritt eines Nutzers: gelesener Abschnitt, Quiz, Test oder Projekt.

    Genau eines der Ziel-Felder ist gesetzt. Bei Quiz und Test stehen das erreichte
    und das maximale Ergebnis in `punkte` und `max_punkte`.
    """

    nutzer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="fortschritte"
    )
    abschnitt = models.ForeignKey(
        Abschnitt, on_delete=models.CASCADE, null=True, blank=True, related_name="fortschritte"
    )
    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE, null=True, blank=True, related_name="fortschritte"
    )
    test = models.ForeignKey(
        Test, on_delete=models.CASCADE, null=True, blank=True, related_name="fortschritte"
    )
    projektaufgabe = models.ForeignKey(
        Projektaufgabe,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="fortschritte",
    )
    punkte = models.PositiveIntegerField(null=True, blank=True)
    max_punkte = models.PositiveIntegerField(null=True, blank=True)
    erledigt_am = models.DateTimeField(auto_now=True)

    class Meta:
        """Genau ein Ziel, ein Eintrag je Nutzer und Ziel, gültige Punkte."""

        ordering = ["-erledigt_am"]
        verbose_name = "Fortschritt"
        verbose_name_plural = "Fortschritte"
        constraints = [
            models.CheckConstraint(condition=_genau_ein_ziel(), name="fortschritt_genau_ein_ziel"),
            models.CheckConstraint(
                condition=(
                    Q(punkte__isnull=True, max_punkte__isnull=True)
                    | Q(
                        punkte__isnull=False,
                        max_punkte__isnull=False,
                        max_punkte__gt=0,
                        punkte__lte=F("max_punkte"),
                    )
                ),
                name="fortschritt_punkte_gueltig",
            ),
            *[
                models.UniqueConstraint(
                    fields=["nutzer", ziel], name=f"fortschritt_einmal_je_{ziel}"
                )
                for ziel in FORTSCHRITT_ZIELE
            ],
        ]

    def __str__(self) -> str:
        """Gibt Nutzer und erledigtes Ziel zurück."""
        ziel = self.abschnitt or self.quiz or self.test or self.projektaufgabe
        return f"{self.nutzer}: {ziel}"


class TestVersuch(models.Model):
    """Ein gestarteter Testversuch. Der Server merkt sich den Start für das Zeitlimit.

    Solange `abgegeben_am` leer ist, läuft der Versuch. Je Nutzer und Test gibt es
    höchstens einen laufenden Versuch.
    """

    __test__ = False  # Kein pytest-Testfall, trotz des Namens.

    nutzer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="test_versuche"
    )
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name="versuche")
    gestartet_am = models.DateTimeField(auto_now_add=True)
    abgegeben_am = models.DateTimeField(null=True, blank=True)

    class Meta:
        """Höchstens ein laufender Versuch je Nutzer und Test sowie Anzeigenamen."""

        ordering = ["-gestartet_am"]
        verbose_name = "Testversuch"
        verbose_name_plural = "Testversuche"
        constraints = [
            models.UniqueConstraint(
                fields=["nutzer", "test"],
                condition=Q(abgegeben_am__isnull=True),
                name="hoechstens_ein_laufender_versuch",
            ),
        ]

    def __str__(self) -> str:
        """Gibt Nutzer, Test und Startzeit zurück."""
        return f"{self.nutzer}: {self.test} ({self.gestartet_am:%Y-%m-%d %H:%M})"


class ProjektPunkt(models.Model):
    """Ein Punkt der Checkliste einer Projektaufgabe."""

    projektaufgabe = models.ForeignKey(
        Projektaufgabe, on_delete=models.CASCADE, related_name="punkte"
    )
    text = models.CharField(max_length=300)
    reihenfolge = models.PositiveIntegerField()

    class Meta:
        """Sortierung, Eindeutigkeit innerhalb der Projektaufgabe und Anzeigenamen."""

        ordering = ["projektaufgabe", "reihenfolge"]
        verbose_name = "Projektpunkt"
        verbose_name_plural = "Projektpunkte"
        constraints = [
            models.UniqueConstraint(
                fields=["projektaufgabe", "reihenfolge"], name="projektpunkt_reihenfolge_je_projekt"
            ),
        ]

    def __str__(self) -> str:
        """Gibt den Text des Punkts zurück."""
        return self.text


class ProjektPunktErledigt(models.Model):
    """Ein Nutzer hat einen Punkt der Projekt-Checkliste abgehakt."""

    nutzer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erledigte_projektpunkte"
    )
    punkt = models.ForeignKey(ProjektPunkt, on_delete=models.CASCADE, related_name="erledigt")

    class Meta:
        """Ein Eintrag je Nutzer und Punkt sowie Anzeigenamen."""

        verbose_name = "Erledigter Projektpunkt"
        verbose_name_plural = "Erledigte Projektpunkte"
        constraints = [
            models.UniqueConstraint(
                fields=["nutzer", "punkt"], name="projektpunkt_einmal_je_nutzer"
            ),
        ]

    def __str__(self) -> str:
        """Gibt Nutzer und Punkt zurück."""
        return f"{self.nutzer}: {self.punkt}"


#: Anzahl der Fächer im Leitner-Karteikasten (Heimweg-Quiz, Backlog G6).
LEITNER_FAECHER = 5


class Karteikarte(models.Model):
    """Leitner-Karte: In welchem Fach liegt eine Frage für einen Nutzer und wann ist sie fällig?

    Die Karte entsteht, wenn der Nutzer die Frage zum ersten Mal im Heimweg-Quiz beantwortet.
    """

    nutzer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="karteikarten"
    )
    frage = models.ForeignKey(Frage, on_delete=models.CASCADE, related_name="karteikarten")
    fach = models.PositiveSmallIntegerField(
        default=1, help_text=f"1 bis {LEITNER_FAECHER}; falsch beantwortet = zurück in Fach 1."
    )
    faellig_am = models.DateField()
    richtig = models.PositiveIntegerField(default=0)
    falsch = models.PositiveIntegerField(default=0)
    zuletzt_am = models.DateTimeField(auto_now=True)

    class Meta:
        """Eine Karte je Nutzer und Frage, gültiges Fach, Anzeigenamen."""

        ordering = ["faellig_am", "fach"]
        verbose_name = "Karteikarte"
        verbose_name_plural = "Karteikarten"
        constraints = [
            models.UniqueConstraint(fields=["nutzer", "frage"], name="karteikarte_einmal_je_frage"),
            models.CheckConstraint(
                condition=Q(fach__gte=1, fach__lte=LEITNER_FAECHER),
                name="karteikarte_fach_1_bis_5",
            ),
        ]

    def __str__(self) -> str:
        """Gibt Nutzer, Frage und Fach zurück."""
        return f"{self.nutzer}: {self.frage} (Fach {self.fach})"


class HeimwegRunde(models.Model):
    """Eine Runde des Heimweg-Quiz mit 15 bis 20 Fragen.

    Die Trefferserie zählt nur innerhalb der Runde und beginnt mit jeder Runde bei 0.
    """

    nutzer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="heimweg_runden"
    )
    gestartet_am = models.DateTimeField(auto_now_add=True)
    beendet_am = models.DateTimeField(null=True, blank=True)
    serie = models.PositiveIntegerField(default=0, help_text="Aktuelle Trefferserie der Runde.")
    beste_serie = models.PositiveIntegerField(default=0, help_text="Längste Serie der Runde.")

    class Meta:
        """Neueste zuerst, Anzeigenamen."""

        ordering = ["-gestartet_am"]
        verbose_name = "Heimweg-Runde"
        verbose_name_plural = "Heimweg-Runden"

    def __str__(self) -> str:
        """Gibt Nutzer und Startzeit zurück."""
        return f"{self.nutzer}: Runde vom {self.gestartet_am:%d.%m.%Y}"


class HeimwegFrage(models.Model):
    """Eine Frage einer Runde und, sobald beantwortet, die gewählte Antwort."""

    runde = models.ForeignKey(HeimwegRunde, on_delete=models.CASCADE, related_name="eintraege")
    frage = models.ForeignKey(Frage, on_delete=models.CASCADE, related_name="heimweg_eintraege")
    reihenfolge = models.PositiveIntegerField()
    gewaehlte_antwort = models.ForeignKey(
        Antwort, on_delete=models.CASCADE, null=True, blank=True, related_name="+"
    )
    ist_richtig = models.BooleanField(null=True, blank=True)

    class Meta:
        """Sortierung, Eindeutigkeit in der Runde, Anzeigenamen."""

        ordering = ["reihenfolge"]
        verbose_name = "Heimweg-Frage"
        verbose_name_plural = "Heimweg-Fragen"
        constraints = [
            models.UniqueConstraint(
                fields=["runde", "frage"], name="heimweg_frage_einmal_je_runde"
            ),
            models.UniqueConstraint(
                fields=["runde", "reihenfolge"], name="heimweg_reihenfolge_je_runde"
            ),
        ]

    def __str__(self) -> str:
        """Gibt die Frage zurück."""
        return str(self.frage)


class Jahresprojekt(models.Model):
    """Gesamtsteckbrief des Jahresprojekts (es gibt genau einen Eintrag).

    Die App beschreibt das Projekt nur. Der Code des Projekts liegt im eigenen Repo.
    """

    titel = models.CharField(max_length=200)
    ziel = models.TextField(help_text="Was entsteht am Ende?")
    sinn = models.TextField(help_text="Warum dieses Projekt? Sinn und Zweck.")
    umfang = models.TextField(help_text="Was gehört dazu, was nicht?")

    class Meta:
        """Anzeigenamen."""

        verbose_name = "Jahresprojekt"
        verbose_name_plural = "Jahresprojekte"

    def __str__(self) -> str:
        """Gibt den Titel zurück."""
        return self.titel


class Projektbauteil(models.Model):
    """Ein Bauteil des Jahresprojekts mit Steckbrief.

    Alle Bauteile sind lesbar. Bearbeitbar ist ein Bauteil erst, wenn das vorherige
    abgeschlossen ist (Voraussetzungsregel). Abgeschlossene bleiben offen.
    """

    slug = models.SlugField(max_length=100, unique=True)
    titel = models.CharField(max_length=200)
    ziel = models.TextField(help_text="Steckbrief: Was soll das Bauteil können?")
    sinn = models.TextField(help_text="Steckbrief: Sinn und Zweck.")
    abdeckung = models.TextField(help_text="Welchen Teil des Gesamtprojekts deckt es ab?")
    zeit = models.CharField(max_length=100, help_text="Zeitschätzung, z. B. „Wochen 2–3“.")
    stufe = models.PositiveSmallIntegerField(help_text="Stufe (1 bis 6), in der es gebaut wird.")
    reihenfolge = models.PositiveIntegerField(unique=True)

    class Meta:
        """Sortierung und Anzeigenamen."""

        ordering = ["reihenfolge"]
        verbose_name = "Projektbauteil"
        verbose_name_plural = "Projektbauteile"

    def __str__(self) -> str:
        """Gibt den Titel zurück."""
        return self.titel


class BauteilAbschluss(models.Model):
    """Ein Nutzer hat ein Bauteil des Jahresprojekts abgeschlossen."""

    nutzer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bauteil_abschluesse"
    )
    bauteil = models.ForeignKey(
        Projektbauteil, on_delete=models.CASCADE, related_name="abschluesse"
    )
    abgeschlossen_am = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Ein Eintrag je Nutzer und Bauteil sowie Anzeigenamen."""

        verbose_name = "Bauteil-Abschluss"
        verbose_name_plural = "Bauteil-Abschlüsse"
        constraints = [
            models.UniqueConstraint(
                fields=["nutzer", "bauteil"], name="abschluss_einmal_je_bauteil"
            ),
        ]

    def __str__(self) -> str:
        """Gibt Nutzer und Bauteil zurück."""
        return f"{self.nutzer}: {self.bauteil}"


class ProjekttagErledigt(models.Model):
    """Ein Nutzer hat einen Projekttag erledigt."""

    nutzer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erledigte_projekttage"
    )
    projekttag = models.ForeignKey(Projekttag, on_delete=models.CASCADE, related_name="erledigt")
    erledigt_am = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Ein Eintrag je Nutzer und Projekttag sowie Anzeigenamen."""

        verbose_name = "Erledigter Projekttag"
        verbose_name_plural = "Erledigte Projekttage"
        constraints = [
            models.UniqueConstraint(
                fields=["nutzer", "projekttag"], name="projekttag_einmal_je_nutzer"
            ),
        ]

    def __str__(self) -> str:
        """Gibt Nutzer und Projekttag zurück."""
        return f"{self.nutzer}: {self.projekttag}"


class Wochenrueckblick(models.Model):
    """Die Wochenzusammenfassung eines Nutzers vom Freitag (eigene Worte, Backlog G9).

    Die Zahlen berechnet das Backend aus dem Fortschritt. Hier stehen nur die Texte,
    die der Lernende selbst schreibt.
    """

    nutzer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="wochenrueckblicke"
    )
    woche_start = models.DateField(help_text="Montag der Woche.")
    lief_gut = models.TextField(blank=True)
    lief_schlecht = models.TextField(blank=True)
    eigener_satz = models.TextField(blank=True)
    geaendert_am = models.DateTimeField(auto_now=True)

    class Meta:
        """Ein Eintrag je Nutzer und Woche sowie Anzeigenamen."""

        ordering = ["-woche_start"]
        verbose_name = "Wochenrückblick"
        verbose_name_plural = "Wochenrückblicke"
        constraints = [
            models.UniqueConstraint(
                fields=["nutzer", "woche_start"], name="wochenrueckblick_einmal_je_woche"
            ),
        ]

    def __str__(self) -> str:
        """Gibt Nutzer und Woche zurück."""
        return f"{self.nutzer}: Woche ab {self.woche_start}"
