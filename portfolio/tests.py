from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Project


class PortfolioTests(TestCase):
    def test_seed_projects_syncs_showcase_and_removes_retired(self):
        Project.objects.create(title="TA-DA", description="old", tech="Django", order=0)
        Project.objects.create(title="Online Exam Platform", description="old", tech="Django", order=1)
        Project.objects.create(title="Centre User Portal", description="old", tech="Django", order=2)

        call_command("seed_projects", stdout=StringIO())

        projects = list(Project.objects.all())
        self.assertEqual(len(projects), 1)
        self.assertEqual(projects[0].title, "Showcase")
        self.assertEqual(projects[0].url, "https://restaurant-nine-beta-88.vercel.app/")
        self.assertEqual(projects[0].order, 0)

    def test_index_renders_contact_links_projects_and_terminal(self):
        call_command("seed_projects", stdout=StringIO())

        response = self.client.get(reverse("index"))
        self.assertEqual(response.status_code, 200)

        html = response.content.decode()
        self.assertIn("https://www.linkedin.com/in/dev-saini-8107ba252/", html)
        self.assertIn("https://github.com/devs8008", html)
        self.assertNotIn("mailto:", html)
        self.assertNotIn("your-email@example.com", html)
        self.assertIn("https://restaurant-nine-beta-88.vercel.app/", html)
        self.assertIn('id="term-form"', html)
        self.assertIn('id="term-input"', html)
