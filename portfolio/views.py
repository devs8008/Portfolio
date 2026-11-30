from django.shortcuts import render

from .models import Project

# Change these to your real links.
CONTACT = {
    "email": "your-email@example.com",
    "github": "https://github.com/your-username",
    "linkedin": "https://www.linkedin.com/in/your-username",
}


def index(request):
    projects = Project.objects.filter(featured=True)
    return render(request, "portfolio/index.html", {"projects": projects, "contact": CONTACT})
