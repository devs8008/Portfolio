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
