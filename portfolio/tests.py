import tempfile
from io import StringIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Project, Resume


class PortfolioTests(TestCase):
    def test_seed_projects_syncs_projects_and_removes_retired(self):
        Project.objects.create(title="TA-DA", description="old", tech="Django", order=0)
        Project.objects.create(title="Online Exam Platform", description="old", tech="Django", order=1)
        Project.objects.create(title="Centre User Portal", description="old", tech="Django", order=2)
        Project.objects.create(title="Showcase", description="old", tech="Django", order=3)

        call_command("seed_projects", stdout=StringIO())

        projects = list(Project.objects.all())
        self.assertEqual(len(projects), 2)
        self.assertEqual(projects[0].title, "Showcase Website")
        self.assertEqual(projects[0].url, "https://restaurant-nine-beta-88.vercel.app/")
        self.assertEqual(projects[0].order, 0)
        self.assertEqual(projects[1].title, "Online-Exam-Platform")
        self.assertEqual(projects[1].url, "https://online-exam-platform-production-099be624.up.railway.app/")
        self.assertEqual(projects[1].order, 1)

    def test_index_renders_contact_links_projects_and_terminal(self):
        call_command("seed_projects", stdout=StringIO())

        response = self.client.get(reverse("index"))
        self.assertEqual(response.status_code, 200)

        html = response.content.decode()
        self.assertIn("Let's work together", html)
        self.assertIn("mailto:dev876651@gmail.com", html)
        self.assertIn("https://www.linkedin.com/in/dev-saini-8107ba252/", html)
        self.assertIn("https://github.com/devs8008", html)
        self.assertNotIn("Download resume", html)
        self.assertNotIn("Download Resume", html)
        self.assertIn("DRF / REST APIs", html)
        self.assertIn("Render", html)
        self.assertIn("Railway", html)
        self.assertIn("Deployment", html)
        self.assertIn("https://restaurant-nine-beta-88.vercel.app/", html)
        self.assertIn("https://online-exam-platform-production-099be624.up.railway.app/", html)
        self.assertIn("Showcase Website", html)
        self.assertIn("Online-Exam-Platform", html)
        self.assertIn("https://www.googletagmanager.com/gtm.js?id=GTM-T9RJKSQP", html)
        self.assertIn('id="term-form"', html)
        self.assertIn('id="term-input"', html)

    def test_resume_download_serves_latest_active_pdf(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with override_settings(MEDIA_ROOT=tmpdir):
                self.assertEqual(self.client.get(reverse("resume_download")).status_code, 404)

                Resume.objects.create(
                    title="Current Resume",
                    pdf=SimpleUploadedFile("dev_resume.pdf", b"%PDF-1.4 sample", content_type="application/pdf"),
                    is_active=True,
                )

                index_html = self.client.get(reverse("index")).content.decode()
                self.assertIn("Download Resume", index_html)
                self.assertIn("Download resume", index_html)
                self.assertIn(reverse("resume_download"), index_html)

                download_resp = self.client.get(reverse("resume_download"))
                self.assertEqual(download_resp.status_code, 200)
                self.assertEqual(download_resp["Content-Type"], "application/pdf")
                self.assertIn("attachment;", download_resp["Content-Disposition"])
                self.assertEqual(b"".join(download_resp.streaming_content), b"%PDF-1.4 sample")
