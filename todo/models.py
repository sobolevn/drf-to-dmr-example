from typing import override

from django.contrib.auth.models import User
from django.db import models


class TodoItem(models.Model):
    """A single todo item owned by a user."""

    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='owned_todos'
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_done = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @override
    def __str__(self) -> str:
        """Return a string representation of this todo item."""
        return f'{self.title} ({self.owner.username})'
