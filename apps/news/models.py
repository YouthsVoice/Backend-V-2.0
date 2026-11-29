
from django.db import models
from django.utils.text import slugify
from django.utils import timezone


class News(models.Model):

    CATEGORY_CHOICES = [
        ("news", "Organizational News"),
        ("press_release", "Press Release"),
        ("campaign", "Campaign Update"),
        ("announcement", "Announcement"),
        ("media_coverage", "Media Coverage"),
    ]

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
    ]

    title = models.CharField(max_length=255)

    slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True,
    )

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default="news",
    )

    excerpt = models.TextField(
        help_text="A short summary displayed on news cards."
    )

    content = models.TextField(
        help_text="Full article content."
    )

    cover_image = models.URLField(
        max_length=1000,
        help_text="ImageKit image URL."
    )

    source_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Optional publication or media organization."
    )

    article_url = models.URLField(
        max_length=1000,
        blank=True,
        help_text="Optional external article URL."
    )

    featured = models.BooleanField(default=False)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
    )

    published_at = models.DateTimeField(
        default=timezone.now,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]
        verbose_name = "News Article"
        verbose_name_plural = "News & Media"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1

            while News.objects.filter(
                slug=slug
            ).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
