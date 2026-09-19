import uuid

from django.db import models


class PendingVolunteer(models.Model):
    payment_reference = models.CharField(
        max_length=100,
        unique=True,
    )

    payment_id = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True,
    )
    token = models.CharField(
        unique=True,
        null=True,
        blank=True,
    )

    event_slug = models.CharField(
        max_length=255,
    )

    form_data = models.JSONField()

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return self.payment_reference