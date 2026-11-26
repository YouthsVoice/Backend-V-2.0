from rest_framework import serializers
from .models import Event
from common.google_services import create_event_sheets


class OverviewSerializer(serializers.Serializer):
    title = serializers.CharField()
    subtitle = serializers.CharField()
    description = serializers.ListField(
        child=serializers.CharField()
    )
    image = serializers.CharField()


class InformationSerializer(serializers.Serializer):
    participants = serializers.CharField()
    duration = serializers.CharField()
    entry = serializers.CharField()
    language = serializers.CharField()


class ScheduleSerializer(serializers.Serializer):
    time = serializers.CharField()
    title = serializers.CharField()
    description = serializers.CharField()

class EventListHomeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = [
            "title",
            "location",
            "slug",
            "status",
        ]


class TopEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = [
            "title",
            "location",
            "date",
            "time",
            "description",
            "category",
            "cover_image",
            "slug",
            "volunteer_registration",
            "status",
        ]

class VoluntterPageEventCardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = [
            "title",
            "location",
            "date",
            "time",
            "description",
            "category",
            "cover_image",
            "slug",
            "volunteer_registration",
            "available_seats",
            "registration_fee",
            "status",
        ]


class DonationPageEventCardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = [
            "title",
            "description",
            "category",
            "slug"
        ]



class EventSerializer(serializers.ModelSerializer):
    overview = OverviewSerializer()
    information = InformationSerializer()
    schedule = ScheduleSerializer(many=True)

    class Meta:
        model = Event
        fields = "__all__"

    def create(self, validated_data):

        sheets = create_event_sheets(validated_data["title"])

        validated_data["volunteer_sheet_id"] = sheets["volunteer_sheet_id"]
        validated_data["donation_sheet_id"] = sheets["donation_sheet_id"]


        return Event.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for key, value in validated_data.items():
            setattr(instance, key, value)

        instance.save()
        return instance