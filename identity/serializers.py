from rest_framework import serializers


class RegistrationSerializer(serializers.Serializer[dict[str, str]]):
    """Validates user registration input."""

    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=8)
