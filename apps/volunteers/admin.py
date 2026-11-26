from django.contrib import admin
from .models import PendingVolunteer


@admin.register(PendingVolunteer)
class PendingVolunteerAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "payment_reference",
        "payment_id",
        "event_slug",
        "token",
        "created_at",
    )

    search_fields = (
        "payment_reference",
        "payment_id",
        "token",
        "event_slug",
    )

    list_filter = (
        "created_at",
    )

    readonly_fields = (
        "created_at",
    )