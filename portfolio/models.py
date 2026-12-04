from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils.text import slugify


class Project(models.Model):
    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField()
    features = models.TextField(
        blank=True,
        help_text="One key feature per line (shown on cards and project detail page).",
    )
    tech = models.CharField(max_length=200, help_text="Comma separated, e.g. Python, Django, MySQL")
    url = models.URLField(blank=True, help_text="Live demo link (optional)")
    github_url = models.URLField(blank=True, help_text="GitHub repository link (optional)")
    screenshot = models.ImageField(
        upload_to="projects/",
        blank=True,
        help_text="Project screenshot (optional, uploaded in admin).",
    )
    static_screenshot = models.CharField(
        max_length=200,
        blank=True,
        help_text="Static image path fallback used when no admin screenshot is uploaded.",
    )
    order = models.PositiveIntegerField(default=0)
    featured = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or "project"
            candidate = base
            counter = 2
            while Project.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base}-{counter}"
                counter += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    @property
    def tech_list(self):
        return [t.strip() for t in self.tech.split(",") if t.strip()]

    @property
    def feature_list(self):
        return [line.strip() for line in self.features.splitlines() if line.strip()]

    @property
    def has_uploaded_screenshot(self):
        return bool(self.screenshot and self.screenshot.storage.exists(self.screenshot.name))


class Experience(models.Model):
    role = models.CharField(max_length=120)
    company = models.CharField(max_length=120)
    period = models.CharField(max_length=80, help_text="e.g. Feb 2026 - Present")
    tech = models.CharField(max_length=200, blank=True)
    responsibilities = models.TextField(help_text="One verified responsibility per line.")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.role} at {self.company}"

    @property
    def responsibility_list(self):
        return [line.strip() for line in self.responsibilities.splitlines() if line.strip()]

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


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=160)
    message = models.TextField(max_length=3000)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.name} — {self.subject}"


class DailyVisit(models.Model):
    date = models.DateField(unique=True)
    views = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.date}: {self.views}"
