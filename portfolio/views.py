from django.shortcuts import render

from .models import Project

# Change these to your real links.
CONTACT = {
    "github": "https://github.com/devs8008",
    "linkedin": "https://www.linkedin.com/in/dev-saini-8107ba252/",
}


def index(request):
    projects = Project.objects.filter(featured=True)
    return render(request, "portfolio/index.html", {"projects": projects, "contact": CONTACT})
