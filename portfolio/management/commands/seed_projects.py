from django.core.management.base import BaseCommand

from portfolio.models import Project

PROJECTS = [
    ("TA-DA", "Expense management for travel and dearness allowance claims, built as a multi-app Django project.", "Python, Django, MySQL"),
    ("Online Exam Platform", "Teachers and students with separate roles, MCQ and written questions, and manual grading.", "Python, Django, Roles"),
    ("Centre User Portal", "A portal for examination centres to onboard, manage their profile and complete audits.", "Django, MySQL"),
    ("Showcase", "A fast restaurant website that shows the menu and the place, built as a freelance sample.", "HTML, CSS, Django"),
]


class Command(BaseCommand):
    help = "Add the starter projects (skips ones that already exist)."

    def handle(self, *args, **options):
        for i, (title, desc, tech) in enumerate(PROJECTS):
            _, created = Project.objects.get_or_create(
                title=title, defaults={"description": desc, "tech": tech, "order": i}
            )
            self.stdout.write(("Added " if created else "Skipped ") + title)
