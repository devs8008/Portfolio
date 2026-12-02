from django.core.management.base import BaseCommand

from portfolio.models import Project

PROJECTS = [
    (
        "Showcase Website",
        "A responsive restaurant website with menu sections, Google Maps location embed and mobile-first layout. Built as a template for small-business clients.",
        "HTML, CSS, JavaScript, Google Maps Embed API, Responsive Web Design",
        "https://restaurant-nine-beta-88.vercel.app/",
    ),
    (
        "Online-Exam-Platform",
        "Online Exam Platform — A role-based web examination system where teachers create timed assessments with auto-graded MCQs and manually reviewed written questions, onboard students via unique teacher invite links, grade written responses with per-question feedback, and gate result visibility until explicitly published.",
        "Python, Django, MySQL, Django Templates, Bootstrap 5.3.3, HTML5/CSS3, GitHub & Railway",
        "https://online-exam-platform-production-099be624.up.railway.app/",
    ),
]

RETIRED_TITLES = ("TA-DA", "Online Exam Platform", "Centre User Portal", "Showcase")


class Command(BaseCommand):
    help = "Sync the starter projects (updates featured projects and removes retired entries)."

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
