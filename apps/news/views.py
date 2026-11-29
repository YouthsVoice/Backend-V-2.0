
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny

from .models import News
from .serializers import NewsSerializer


class PublishedNewsQuerysetMixin:
    permission_classes = [AllowAny]

    def get_queryset(self):
        return News.objects.filter(
            status="published",
            published_at__lte=timezone.now(),
        )


class NewsListAPIView(viewsets.ModelViewSet):
    permission_classes = [AllowAny]
    queryset = News.objects.all()
    serializer_class = NewsSerializer


class FeaturedNewsAPIView(
    PublishedNewsQuerysetMixin,
    ListAPIView,
):
    serializer_class = NewsSerializer

    def get_queryset(self):
        return super().get_queryset().filter(
            featured=True
        )[:1]


class NewsDetailAPIView(viewsets.ModelViewSet):
    permission_classes = [AllowAny]
    queryset = News.objects.all()
    serializer_class = NewsSerializer
    lookup_field = "slug"