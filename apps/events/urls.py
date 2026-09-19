from django.urls import path
from .views import EventViewSet, EventListAPIView,TopEventAPIView,GridAPIView,VoluntterPageEventCardView,DonationPageEventCardView
urlpatterns = [
    path(
        "",
        EventViewSet.as_view({
            "get": "list",
            "post": "create",
        }),
        name="event-list",
    ),

    # Specific routes MUST come before <slug:slug>/
    path(
        "home/",
        EventListAPIView.as_view(),
        name="event-list-home",
    ),
    path(
        "home/top/",
        TopEventAPIView.as_view(),
        name="event-list-top",
    ),
    path(
        "home/grid/",
        GridAPIView.as_view(),
        name="event-grid",
    ),
    path(
        "volunteer/",
        VoluntterPageEventCardView.as_view(),
        name="volunteer-event-card",
    ),
    path(
        "donation/",
        DonationPageEventCardView.as_view(),
        name="donation-event-card",
    ),

    path(
        "<slug:slug>/",
        EventViewSet.as_view({
            "get": "retrieve",
            "put": "update",
            "patch": "partial_update",
            "delete": "destroy",
        }),
        name="event-detail",
    ),
]