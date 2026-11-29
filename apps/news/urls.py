
from django.urls import path

from .views import (
    NewsListAPIView,
    FeaturedNewsAPIView,
    NewsDetailAPIView,
)


urlpatterns = [
    path(
        "",
        NewsListAPIView.as_view({
            "get": "list",
            "post": "create",
        }),
        name="news-list",
    ),

    path(
        "featured/",
        FeaturedNewsAPIView.as_view(),
        name="news-featured",
    ),

    path(
        "<slug:slug>/",
        NewsDetailAPIView.as_view({
                        "get": "retrieve",
            "put": "update",
            "patch": "partial_update",
            "delete": "destroy",}
        ),
        name="news-detail",
    ),
]
