import tempfile
from datetime import timedelta
from io import StringIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import ContactMessage, DailyVisit, Experience, Project, Resume

TINY_PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0"
    b"\x00\x00\x03\x01\x01\x00\x18\xdd\x8d\xb0\x00\x00\x00\x00IEND\xaeB`\x82"
)


class PortfolioTests(TestCase):
    def test_seed_projects_syncs_projects_and_experience(self):
        Project.objects.create(title="TA-DA", description="old", tech="Django", order=0)
        Project.objects.create(title="Online Exam Platform", description="old", tech="Django", order=1)
        Project.objects.create(title="Centre User Portal", description="old", tech="Django", order=2)
        Project.objects.create(title="Showcase", description="old", tech="Django", order=3)

        call_command("seed_projects", stdout=StringIO())

        projects = list(Project.objects.all())
        self.assertEqual(len(projects), 3)
        self.assertEqual(projects[0].title, "Showcase Website")
        self.assertEqual(projects[0].slug, "showcase-website")
        self.assertEqual(projects[0].url, "https://restaurant-nine-beta-88.vercel.app/")
        self.assertEqual(projects[0].static_screenshot, "portfolio/projects/showcase-home-desktop.png")
        self.assertEqual(projects[1].title, "Online-Exam-Platform")
        self.assertEqual(projects[1].slug, "online-exam-platform")
        self.assertEqual(projects[1].url, "https://online-exam-platform-production-099be624.up.railway.app/")
        self.assertEqual(projects[1].static_screenshot, "portfolio/projects/exam-home-desktop.png")
        self.assertEqual(projects[2].title, "SmileCraft Dental Clinic")
        self.assertEqual(projects[2].slug, "smilecraft-dental-clinic")
        self.assertEqual(projects[2].url, "https://freelancing-clinic.dev876651.workers.dev/")
        self.assertEqual(projects[2].static_screenshot, "portfolio/projects/clinic-home-desktop.png")

        experiences = list(Experience.objects.all())
        self.assertEqual(len(experiences), 1)
        self.assertEqual(experiences[0].company, "AssessInfra Technology")
        self.assertEqual(experiences[0].role, "Junior Software Developer")

    def test_index_renders_identity_skills_projects_experience_and_console(self):
        call_command("seed_projects", stdout=StringIO())

        response = self.client.get(reverse("index"))
        self.assertEqual(response.status_code, 200)

        html = response.content.decode()
        self.assertIn("Building reliable backend systems with Python.", html)
        self.assertIn("Python Backend Developer", html)
        self.assertNotIn("full-stack", html.lower())
        self.assertIn("Django REST Framework", html)
        self.assertIn("PostgreSQL", html)
        self.assertIn("Postman", html)
        self.assertIn("Figma", html)
        self.assertIn("AssessInfra Technology", html)
        self.assertIn("SmileCraft Dental Clinic", html)
        self.assertIn("https://freelancing-clinic.dev876651.workers.dev/", html)
        self.assertIn("showcase-home-desktop.png", html)
        self.assertIn("exam-home-desktop.png", html)
        self.assertIn("clinic-home-desktop.png", html)
        self.assertIn("JECRC University", html)
        self.assertIn("mailto:dev876651@gmail.com", html)
        self.assertIn("https://www.linkedin.com/in/dev-saini-8107ba252/", html)
        self.assertIn("https://github.com/devs8008", html)
        self.assertIn("https://www.googletagmanager.com/gtm.js?id=GTM-T9RJKSQP", html)
        self.assertIn('id="term-form"', html)
        self.assertIn('id="term-input"', html)
        self.assertIn('id="contact-form"', html)
        self.assertNotIn("Download Resume", html)

    def test_project_detail_and_screenshot_routes(self):
        call_command("seed_projects", stdout=StringIO())

        detail_url = reverse("project_detail", kwargs={"slug": "online-exam-platform"})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Online-Exam-Platform", response.content.decode())
        self.assertIn("Key features", response.content.decode())
        self.assertIn("exam-home-desktop.png", response.content.decode())

        clinic_detail = self.client.get(reverse("project_detail", kwargs={"slug": "smilecraft-dental-clinic"}))
        self.assertEqual(clinic_detail.status_code, 200)
        self.assertIn("clinic-home-desktop.png", clinic_detail.content.decode())

        shot_url = reverse("project_screenshot", kwargs={"slug": "online-exam-platform"})
        self.assertEqual(self.client.get(shot_url).status_code, 404)

        with tempfile.TemporaryDirectory() as tmpdir:
            with override_settings(MEDIA_ROOT=tmpdir):
                project = Project.objects.get(slug="online-exam-platform")
                project.screenshot = SimpleUploadedFile("exam.png", TINY_PNG, content_type="image/png")
                project.save()

                shot_resp = self.client.get(shot_url)
                self.assertEqual(shot_resp.status_code, 200)
                self.assertEqual(shot_resp["Content-Type"], "image/png")
                self.assertEqual(b"".join(shot_resp.streaming_content), TINY_PNG)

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
                self.assertIn(reverse("resume_download"), index_html)

                download_resp = self.client.get(reverse("resume_download"))
                self.assertEqual(download_resp.status_code, 200)
                self.assertEqual(download_resp["Content-Type"], "application/pdf")
                self.assertIn("attachment;", download_resp["Content-Disposition"])
                self.assertEqual(b"".join(download_resp.streaming_content), b"%PDF-1.4 sample")

    def test_contact_form_submission_and_honeypot(self):
        resp = self.client.post(
            reverse("index"),
            {
                "name": "Recruiter",
                "email": "recruiter@example.com",
                "subject": "Backend Role",
                "message": "Interested in discussing a Django position.",
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)

        ajax_resp = self.client.post(
            reverse("index"),
            {
                "name": "Client",
                "email": "client@example.com",
                "subject": "API Work",
                "message": "Need a REST API built with DRF.",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(ajax_resp.status_code, 200)
        self.assertTrue(ajax_resp.json()["ok"])
        self.assertEqual(ContactMessage.objects.count(), 2)

        spam_resp = self.client.post(
            reverse("index"),
            {
                "name": "Spam",
                "email": "spam@example.com",
                "subject": "Promo",
                "message": "Spam text",
                "website": "https://spam.example.com",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(spam_resp.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 2)

    def test_daily_weekly_monthly_analytics_and_404(self):
        today = timezone.localdate()
        DailyVisit.objects.create(date=today - timedelta(days=3), views=5)
        DailyVisit.objects.create(date=today - timedelta(days=15), views=10)
        DailyVisit.objects.create(date=today - timedelta(days=45), views=99)

        self.client.get(reverse("index"))
        self.client.get(reverse("index"), HTTP_USER_AGENT="Googlebot/2.1")

        today_row = DailyVisit.objects.get(date=today)
        self.assertEqual(today_row.views, 1)

        resp = self.client.get(reverse("index"))
        self.assertEqual(resp.context["analytics"], {"today": 2, "week": 7, "month": 17})

        missing = self.client.get("/does-not-exist/")
        self.assertEqual(missing.status_code, 404)
        self.assertIn("That page does not exist.", missing.content.decode())
