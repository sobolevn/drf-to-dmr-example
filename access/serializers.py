from rest_framework import serializers

from access.models import TodoAccess
from access.services import AccessService


class AccessGrantSerializer(serializers.Serializer[dict[str, object]]):
    """Validates input for granting access to a todo item."""

    todo_id = serializers.IntegerField(min_value=1)
    user_id = serializers.IntegerField(min_value=1)
    permission = serializers.ChoiceField(
        choices=AccessService.allowed_permissions()
    )


class AccessSerializer(serializers.ModelSerializer[TodoAccess]):
    """Serializes todo access entries for API responses."""

    class Meta:
        model = TodoAccess
        fields = ('id', 'todo', 'user', 'permission')
        read_only_fields = ('id',)
