from rest_framework import serializers


class DonationRegistrationSerializer(serializers.Serializer):
    event_slug = serializers.SlugField()

    full_name = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20)
    anonymous = serializers.BooleanField(default=False)
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
