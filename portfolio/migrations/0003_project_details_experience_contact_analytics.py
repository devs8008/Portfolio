# Generated manually and verified against models.py

import django.core.validators
from django.db import migrations, models
from django.utils.text import slugify


def populate_project_slugs(apps, schema_editor):
    Project = apps.get_model("portfolio", "Project")
    seen = set()
    for project in Project.objects.order_by("id"):
        base = slugify(project.title) or "project"
        candidate = base
        counter = 2
        while candidate in seen:
            candidate = f"{base}-{counter}"
            counter += 1
        seen.add(candidate)
        project.slug = candidate
        project.save(update_fields=["slug"])


class Migration(migrations.Migration):

    dependencies = [
        ("portfolio", "0002_resume"),
    ]

    operations = [
        migrations.CreateModel(
            name="ContactMessage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100)),
                ("email", models.EmailField(max_length=254)),
                ("subject", models.CharField(max_length=160)),
                ("message", models.TextField(max_length=3000)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("is_read", models.BooleanField(default=False)),
            ],
            options={
                "ordering": ["-created_at", "-id"],
            },
        ),
        migrations.CreateModel(
            name="DailyVisit",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField(unique=True)),
                ("views", models.PositiveIntegerField(default=0)),
            ],
            options={
                "ordering": ["-date"],
            },
        ),
        migrations.CreateModel(
            name="Experience",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("role", models.CharField(max_length=120)),
                ("company", models.CharField(max_length=120)),
                ("period", models.CharField(help_text="e.g. Feb 2026 - Present", max_length=80)),
                ("tech", models.CharField(blank=True, max_length=200)),
                ("responsibilities", models.TextField(help_text="One verified responsibility per line.")),
                ("order", models.PositiveIntegerField(default=0)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={
                "ordering": ["order", "id"],
            },
        ),
        migrations.AddField(
            model_name="project",
            name="features",
            field=models.TextField(blank=True, help_text="One key feature per line (shown on cards and project detail page)."),
        ),
        migrations.AddField(
            model_name="project",
            name="github_url",
            field=models.URLField(blank=True, help_text="GitHub repository link (optional)"),
        ),
        migrations.AddField(
            model_name="project",
            name="screenshot",
            field=models.ImageField(blank=True, help_text="Project screenshot (optional, uploaded in admin).", upload_to="projects/"),
        ),
        migrations.AddField(
            model_name="project",
            name="slug",
            field=models.SlugField(blank=True, default="", max_length=140),
        ),
        migrations.AlterField(
            model_name="project",
            name="url",
            field=models.URLField(blank=True, help_text="Live demo link (optional)"),
        ),
        migrations.RunPython(populate_project_slugs, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="project",
            name="slug",
            field=models.SlugField(blank=True, max_length=140, unique=True),
        ),
    ]
