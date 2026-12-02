import os

from django.http import FileResponse, Http404
from django.shortcuts import render

from .models import Project, Resume

# Change these to your real links.
CONTACT = {
    "email": "dev876651@gmail.com",
    "github": "https://github.com/devs8008",
    "linkedin": "https://www.linkedin.com/in/dev-saini-8107ba252/",
}


def _get_active_resume():
    """Return the latest active Resume whose PDF file exists in storage."""
    resume = Resume.objects.filter(is_active=True).first()
    if resume and resume.pdf and resume.pdf.storage.exists(resume.pdf.name):
        return resume
    return None


def index(request):
    projects = Project.objects.filter(featured=True)
    return render(
        request,
        "portfolio/index.html",
        {"projects": projects, "contact": CONTACT, "has_resume": _get_active_resume() is not None},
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
