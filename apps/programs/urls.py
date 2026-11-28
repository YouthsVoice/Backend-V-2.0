from django.urls import path

from .views import (
    ProgramViewSet,
    LatestProgramsAPIView,
    FeaturedStoriesAPIView,
    AllStoriesAPIView,
    StoryDetailAPIView,
)


urlpatterns = [
    path(
        "",
        ProgramViewSet.as_view({
            "get": "list",
            "post": "create",
        }),
        name="program-list",
    ),

    path(
        "home/latest/",
        LatestProgramsAPIView.as_view(),
        name="program-latest",
    ),

    path(
        "slug/<slug:slug>/",
        ProgramViewSet.as_view({
            "get": "retrieve",
            "put": "update",
            "patch": "partial_update",
            "delete": "destroy",
        }),
        name="program-detail",
    ),
    path(
    "stories/featured/",
    FeaturedStoriesAPIView.as_view(),
    name="featured-stories",
),

path(
    "stories/",
    AllStoriesAPIView.as_view(),
    name="all-stories",
),

path(
    "stories/<slug:slug>/",
    StoryDetailAPIView.as_view(),
    name="story-detail",
),
]  