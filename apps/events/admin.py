from django.contrib import admin
from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "status",
        "featured",
        "date",
        "location",
        "available_seats",
    )

    list_filter = (
        "status",
        "featured",
        "category",
        "date",
    )

    search_fields = (
        "title",
        "tagline",
        "description",
        "location",
    )

    readonly_fields = (
        "slug",
        "created_at",
        "updated_at",
    )

    prepopulated_fields = {}

    ordering = ("-date",)

    fieldsets = (
        (
            "Basic Information",
            {
                "fields": (
                    "title",
                    "slug",
                    "tagline",
                    "description",
                    "cover_image",
                )
            },
        ),
        (
            "Event Details",
            {
                "fields": (
                    "date",
                    "time",
                    "location",
                    "category",
                    "status",
                    "featured",
                )
            },
        ),
        (
            "Registration",
            {
                "fields": (
                    "registration_link",
                    "volunteer_registration",
                    "registration_fee",
                    "available_seats",
                )
            },
        ),
        (
            "Overview",
            {
                "fields": (
                    "overview",
                )
            },
        ),
        (
            "Information",
            {
                "fields": (
                    "information",
                )
            },
        ),
        (
            "Schedule",
            {
                "fields": (
                    "schedule",
                )
            },
        ),
        (
            "Gallery",
            {
                "fields": (
                    "gallery",
                )
            },
        ),
        (
            "Timestamps",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )