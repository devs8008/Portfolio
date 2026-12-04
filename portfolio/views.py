import mimetypes
import os
from datetime import timedelta

from django.db.models import F
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .models import DailyVisit, Experience, Project, Resume

CONTACT = {
    "email": "dev876651@gmail.com",
    "github": "https://github.com/devs8008",
    "linkedin": "https://www.linkedin.com/in/dev-saini-8107ba252/",
}

SKILL_GROUPS = [
    ("Backend", ["Python", "Django", "Django REST Framework", "REST APIs"]),
    ("Databases", ["MySQL", "PostgreSQL", "SQL"]),
    ("Frontend", ["HTML", "CSS", "JavaScript", "Bootstrap"]),
    ("Tools", ["Git", "GitHub", "Postman", "Figma"]),
]

BOT_KEYWORDS = ("bot", "crawl", "spider", "slurp", "curl", "wget", "python-requests")


def _get_active_resume():
    """Return the latest active Resume whose PDF file exists in storage."""
    resume = Resume.objects.filter(is_active=True).first()
    if resume and resume.pdf and resume.pdf.storage.exists(resume.pdf.name):
        return resume
    return None


def _record_visit(request):
    """Increment the daily page view counter for non-bot GET requests."""
    if request.method != "GET":
        return
    purpose = (request.headers.get("Purpose") or request.headers.get("Sec-Purpose") or "").lower()
    if "prefetch" in purpose:
        return
    ua = (request.headers.get("User-Agent") or "").lower()
    if any(kw in ua for kw in BOT_KEYWORDS):
        return

    today = timezone.localdate()
    visit, _ = DailyVisit.objects.get_or_create(date=today, defaults={"views": 0})
    DailyVisit.objects.filter(pk=visit.pk).update(views=F("views") + 1)


def _get_analytics():
    """Return daily, 7-day, and 30-day page view totals."""
    today = timezone.localdate()
    week_start = today - timedelta(days=6)
    month_start = today - timedelta(days=29)

    rows = DailyVisit.objects.filter(date__gte=month_start).values_list("date", "views")
    daily = 0
    weekly = 0
    monthly = 0
    for day, views in rows:
        monthly += views
        if day >= week_start:
            weekly += views
        if day == today:
            daily += views
    return {"today": daily, "week": weekly, "month": monthly}


def _base_context():
    return {
        "contact": CONTACT,
        "has_resume": _get_active_resume() is not None,
        "analytics": _get_analytics(),
    }


def index(request):
    _record_visit(request)
    context = {
        **_base_context(),
        "projects": Project.objects.filter(featured=True),
        "experiences": Experience.objects.filter(is_active=True),
        "skill_groups": SKILL_GROUPS,
    }
    return render(request, "portfolio/index.html", context)


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug, featured=True)
    _record_visit(request)
    other_projects = Project.objects.filter(featured=True).exclude(pk=project.pk)
    context = {
        **_base_context(),
        "project": project,
        "other_projects": other_projects,
    }
    return render(request, "portfolio/project_detail.html", context)


def project_screenshot(request, slug):
    project = get_object_or_404(Project, slug=slug, featured=True)
    if not project.screenshot or not project.screenshot.storage.exists(project.screenshot.name):
        raise Http404("Screenshot not uploaded yet.")
    content_type, _ = mimetypes.guess_type(project.screenshot.name)
    return FileResponse(
        project.screenshot.open("rb"),
        content_type=content_type or "application/octet-stream",
    )


def resume_download(request):
    resume = _get_active_resume()
    if not resume:
        raise Http404("Resume not available.")
    return FileResponse(
        resume.pdf.open("rb"),
        as_attachment=True,
        filename=os.path.basename(resume.pdf.name),
        content_type="application/pdf",
    )


def custom_404(request, exception=None):
    return render(request, "404.html", _base_context(), status=404)
