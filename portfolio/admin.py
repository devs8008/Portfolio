from django.contrib import admin

from .models import ContactMessage, DailyVisit, Experience, Project, Resume


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "order", "featured")
    list_editable = ("order", "featured")
    prepopulated_fields = {"slug": ("title",)}
    fields = (
        "title",
        "slug",
        "description",
        "features",
        "tech",
        "url",
        "github_url",
        "screenshot",
        "static_screenshot",
        "order",
        "featured",
    )


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("role", "company", "period", "order", "is_active")
    list_editable = ("order", "is_active")


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ("title", "pdf", "is_active", "uploaded_at")
    list_editable = ("is_active",)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "created_at", "is_read")
    list_editable = ("is_read",)
    readonly_fields = ("name", "email", "subject", "message", "created_at")


@admin.register(DailyVisit)
class DailyVisitAdmin(admin.ModelAdmin):
    list_display = ("date", "views")
    readonly_fields = ("date", "views")
