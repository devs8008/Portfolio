from django.core.validators import FileExtensionValidator
from django.db import models


class Project(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField()
    tech = models.CharField(max_length=200, help_text="Comma separated, e.g. Python, Django, MySQL")
    url = models.URLField(blank=True, help_text="GitHub or live demo link (optional)")
    order = models.PositiveIntegerField(default=0)
    featured = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    @property
    def tech_list(self):
        return [t.strip() for t in self.tech.split(",") if t.strip()]


class Resume(models.Model):
    title = models.CharField(max_length=120, default="Dev Saini Resume")
    pdf = models.FileField(
        upload_to="resumes/",
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
        help_text="Upload a PDF file. The latest active resume is served on the portfolio.",
    )
    is_active = models.BooleanField(default=True)
    uploaded_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-uploaded_at", "-id"]

    def __str__(self):
        return self.title
