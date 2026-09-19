from rest_framework import serializers


class VolunteerRegistrationSerializer(serializers.Serializer):
    event_slug = serializers.SlugField()

    full_name = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20)

    institution = serializers.CharField(max_length=255)
    department = serializers.CharField(max_length=255)
    occupation = serializers.CharField(max_length=255)

    tshirt_size = serializers.CharField(max_length=10)

    previous_experience = serializers.CharField()

    emergency_contact_name = serializers.CharField(
        max_length=255
    )

    emergency_contact_number = serializers.CharField(
        max_length=20
    )