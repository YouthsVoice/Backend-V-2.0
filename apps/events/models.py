from django.db import models
from django.utils.text import slugify


class Event(models.Model):
    STATUS_CHOICES = [
        ("upcoming", "Upcoming"),
        ("ongoing", "Ongoing"),
        ("completed", "Completed"),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)

    tagline = models.CharField(max_length=255)
    description = models.TextField()

    cover_image = models.TextField()

    date = models.DateField()
    time = models.TimeField()

    location = models.CharField(max_length=255)
    category = models.CharField(max_length=100)

    featured = models.BooleanField(default=False)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="upcoming",
    )

    registration_link = models.TextField(blank=True, null=True)
    volunteer_sheet_id = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    donation_sheet_id = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    volunteer_registration = models.BooleanField(default=False)

    registration_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    available_seats = models.PositiveIntegerField(default=0)

    # Overview
    overview = models.JSONField(default=dict)

    # Information
    information = models.JSONField(default=dict)

    # Schedule
    schedule = models.JSONField(default=list)

    # Gallery
    gallery = models.JSONField(default=list)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1

            while Event.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title