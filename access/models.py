from django.contrib.auth.models import User
from django.db import models

from todo.models import TodoItem


class AccessPermission(models.TextChoices):
    READ = "read", "Read"
    EDIT = "edit", "Edit"


class TodoAccess(models.Model):
    todo = models.ForeignKey(TodoItem, on_delete=models.CASCADE, related_name="access_entries")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="todo_access_entries")
    permission = models.CharField(max_length=10, choices=AccessPermission.choices)

    class Meta:
        unique_together = ("todo", "user")

    def __str__(self) -> str:
        return f"{self.todo_id}:{self.user.username}:{self.permission}"
