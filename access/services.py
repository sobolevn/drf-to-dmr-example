from django.contrib.auth.models import User

from access.models import AccessPermission, TodoAccess
from todo.models import TodoItem


class AccessForbiddenError(Exception):
    """Raised when a user cannot perform an access operation."""


class AccessService:
    """Manages shared access permissions for todo items."""

    def grant_access(
        self,
        *,
        owner: User,
        todo_id: int,
        target_user_id: int,
        permission: str,
    ) -> TodoAccess:
        """Grant or update access for a user on a todo item."""
        todo = TodoItem.objects.get(pk=todo_id)
        if todo.owner_id != owner.id:
            raise AccessForbiddenError('Only todo owner can grant access.')
        target_user = User.objects.get(pk=target_user_id)
        access, _ = TodoAccess.objects.update_or_create(
            todo=todo,
            user=target_user,
            defaults={'permission': permission},
        )
        return access

    def list_access_for_owner(self, owner: User) -> list[TodoAccess]:
        """List all access entries for todos owned by this user."""
        return list(
            TodoAccess.objects.filter(todo__owner=owner).select_related(
                'todo', 'user'
            )
        )

    @staticmethod
    def allowed_permissions() -> list[str]:
        """Return the list of allowed permission values."""
        return [AccessPermission.READ, AccessPermission.EDIT]
