from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("lernen", "0002_testversuch_projektpunkte"),
    ]

    operations = [
        migrations.AddField(
            model_name="thema",
            name="aktiv",
            field=models.BooleanField(
                default=True,
                help_text="Pausierte Themen bleiben im Repo, werden aber nicht angezeigt.",
            ),
        ),
    ]
