from django.core.management.base import BaseCommand

from portfolio.models import Experience, Project

PROJECTS = [
    {
        "title": "Showcase Website",
        "slug": "showcase-website",
        "description": (
            "A responsive restaurant website with menu sections, Google Maps location embed "
            "and mobile-first layout. Built as a template for small-business clients."
        ),
        "features": "\n".join(
            [
                "Structured menu sections for clear browsing across dishes and categories",
                "Embedded Google Maps location integration for direct customer directions",
                "Mobile-first responsive layout built as a reusable small-business template",
            ]
        ),
        "tech": "HTML, CSS, JavaScript, Google Maps Embed API, Responsive Web Design",
        "url": "https://restaurant-nine-beta-88.vercel.app/",
        "static_screenshot": "portfolio/projects/showcase-home-desktop.png",
    },
    {
        "title": "Online-Exam-Platform",
        "slug": "online-exam-platform",
        "description": (
            "A role-based web examination system where teachers create timed assessments with "
            "auto-graded MCQs and manually reviewed written questions, onboard students via unique "
            "teacher invite links, grade written responses with per-question feedback, and gate "
            "result visibility until explicitly published."
        ),
        "features": "\n".join(
            [
                "Role-based teacher and student workflows with unique teacher invite links",
                "Timed assessments combining auto-graded MCQs and manually reviewed written answers",
                "Per-question written feedback and explicit teacher-controlled result publication",
                "MySQL-backed data persistence deployed on Railway with Django Templates and Bootstrap 5.3.3",
            ]
        ),
        "tech": "Python, Django, MySQL, Django Templates, Bootstrap 5.3.3, HTML5/CSS3, GitHub & Railway",
        "url": "https://online-exam-platform-production-099be624.up.railway.app/",
        "static_screenshot": "portfolio/projects/exam-home-desktop.png",
    },
    {
        "title": "SmileCraft Dental Clinic",
        "slug": "smilecraft-dental-clinic",
        "description": (
            "A multi-page static website for a dental clinic in Vaishali Nagar, Jaipur, featuring "
            "service listings, practitioner background, clinic hours, and an appointment booking layout "
            "deployed on Cloudflare Workers."
        ),
        "features": "\n".join(
            [
                "Dedicated static pages for Home, About, Services, Contact, and Appointment booking",
                "Responsive header with mobile menu drawer, direct phone link, and appointment action",
                "Accessible semantic HTML5 and lightweight custom CSS/JavaScript served on Cloudflare Workers",
            ]
        ),
        "tech": "HTML5, CSS3, JavaScript, Responsive Web Design, Cloudflare Workers",
        "url": "https://freelancing-clinic.dev876651.workers.dev/",
        "static_screenshot": "portfolio/projects/clinic-home-desktop.png",
    },
]

RETIRED_TITLES = ("TA-DA", "Online Exam Platform", "Centre User Portal", "Showcase")

EXPERIENCES = [
    {
        "role": "Junior Software Developer",
        "company": "AssessInfra Technology",
        "period": "Feb 2026 - Present",
        "tech": "Python, Django, MySQL, Git",
        "responsibilities": "\n".join(
            [
                "Worked on examination software used for managing and processing student and examination data for MHT-CET examination operations across Maharashtra.",
                "Worked with MySQL databases to manage application data, develop database queries, and support efficient data retrieval and processing.",
                "Tested application and database compatibility across systems with varying hardware and software configurations.",
                "Diagnosed and resolved software, database, networking, and system-level issues during testing and live examination environments.",
                "Collaborated on an internal company dashboard built with Python, Django, and MySQL for centralized employee and operational tracking.",
                "Conducted technical infrastructure audits for examination centres, validating network connectivity, system readiness, server availability, and hardware compatibility.",
            ]
        ),
    }
]


class Command(BaseCommand):
    help = "Sync featured projects and verified experience records."

    def handle(self, *args, **options):
        deleted, _ = Project.objects.filter(title__in=RETIRED_TITLES).delete()
        if deleted:
            self.stdout.write(f"Removed {deleted} retired project(s)")

        for i, data in enumerate(PROJECTS):
            _, created = Project.objects.update_or_create(
                title=data["title"],
                defaults={
                    "slug": data["slug"],
                    "description": data["description"],
                    "features": data["features"],
                    "tech": data["tech"],
                    "url": data["url"],
                    "static_screenshot": data["static_screenshot"],
                    "order": i,
                    "featured": True,
                },
            )
            self.stdout.write(("Added " if created else "Updated ") + data["title"])

        for i, exp in enumerate(EXPERIENCES):
            _, created = Experience.objects.update_or_create(
                role=exp["role"],
                company=exp["company"],
                defaults={
                    "period": exp["period"],
                    "tech": exp["tech"],
                    "responsibilities": exp["responsibilities"],
                    "order": i,
                    "is_active": True,
                },
            )
            self.stdout.write(("Added " if created else "Updated ") + f"{exp['role']} at {exp['company']}")
