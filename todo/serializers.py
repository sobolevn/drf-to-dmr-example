from rest_framework import serializers

from todo.models import TodoItem


class TodoCreateSerializer(serializers.Serializer[dict[str, str]]):
    """Validates input for creating a new todo item."""

    title = serializers.CharField(max_length=255)
    description = serializers.CharField(
        required=False, allow_blank=True, default=''
    )


class TodoUpdateSerializer(serializers.Serializer[dict[str, object]]):
    """Validates input for updating an existing todo item."""

    title = serializers.CharField(max_length=255, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    is_done = serializers.BooleanField(required=False)


class TodoSerializer(serializers.ModelSerializer[TodoItem]):
    """Serializes todo items for API responses."""

    class Meta:
        model = TodoItem
        fields = (
            'id',
            'owner',
            'title',
            'description',
            'is_done',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'owner', 'created_at', 'updated_at')
