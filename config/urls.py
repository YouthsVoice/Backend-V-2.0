from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/events/", include("apps.events.urls")),
    path("api/volunteers/", include("apps.volunteers.urls")),
    path("api/donations/", include("apps.donations.urls")),
<<<<<<< HEAD
    path(
        "api/programs/",
        include("apps.programs.urls")
    ),
=======
>>>>>>> origin/main
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)