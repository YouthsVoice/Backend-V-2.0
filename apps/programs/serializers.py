from rest_framework import serializers
from .models import Program


class ProgramSerializer(serializers.ModelSerializer):

    class Meta:
        model = Program
        fields = [
            "slug",
            "title",
            "tagline",
            "category",
            "cover_image",
            "overview",
            "objectives",
            "metrics",
            "gallery",
            "stories",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "slug",
            "created_at",
            "updated_at",
        ]