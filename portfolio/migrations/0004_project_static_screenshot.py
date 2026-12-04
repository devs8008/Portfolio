# Generated manually and verified against models.py

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("portfolio", "0003_project_details_experience_contact_analytics"),
    ]

    operations = [
        migrations.AddField(
            model_name="project",
            name="static_screenshot",
            field=models.CharField(
                blank=True,
                help_text="Static image path fallback used when no admin screenshot is uploaded.",
                max_length=200,
            ),
        ),
    ]
