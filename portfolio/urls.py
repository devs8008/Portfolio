from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("projects/<slug:slug>/screenshot/", views.project_screenshot, name="project_screenshot"),
    path("resume/", views.resume_download, name="resume_download"),
]
