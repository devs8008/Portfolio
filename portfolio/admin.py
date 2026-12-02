from django.contrib import admin

from .models import Project, Resume


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "order", "featured")
    list_editable = ("order", "featured")


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ("title", "pdf", "is_active", "uploaded_at")
    list_editable = ("is_active",)
