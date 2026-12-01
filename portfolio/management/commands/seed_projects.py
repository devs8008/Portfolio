from django.core.management.base import BaseCommand

from portfolio.models import Project

PROJECTS = [
    (
        "Showcase",
        "A fast restaurant website that shows the menu and the place, built as a freelance sample.",
        "HTML, CSS, Django",
        "https://restaurant-nine-beta-88.vercel.app/",
    ),
]

RETIRED_TITLES = ("TA-DA", "Online Exam Platform", "Centre User Portal")


class Command(BaseCommand):
    help = "Sync the starter projects (updates Showcase and removes retired placeholders)."

    def handle(self, *args, **options):
        deleted, _ = Project.objects.filter(title__in=RETIRED_TITLES).delete()
        if deleted:
            self.stdout.write(f"Removed {deleted} retired project(s)")

        for i, (title, desc, tech, url) in enumerate(PROJECTS):
            _, created = Project.objects.update_or_create(
                title=title,
                defaults={
                    "description": desc,
                    "tech": tech,
                    "url": url,
                    "order": i,
                    "featured": True,
                },
            )
            self.stdout.write(("Added " if created else "Updated ") + title)
