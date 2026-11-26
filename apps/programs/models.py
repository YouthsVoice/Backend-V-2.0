from django.db import models
from django.utils.text import slugify


class Program(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True
    )

    tagline = models.CharField(max_length=255)
    category = models.CharField(max_length=100)

    cover_image = models.TextField()

    overview = models.JSONField(default=dict)

    objectives = models.JSONField(default=list)

    metrics = models.JSONField(default=list)

    gallery = models.JSONField(default=list)

    stories = models.JSONField(default=list)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1

            while Program.objects.filter(
                slug=slug
            ).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title