from django.contrib.auth.models import User

from access.models import AccessPermission, TodoAccess
from todo.models import TodoItem


class AccessForbiddenError(Exception):
    pass


class AccessService:
    def grant_access(
        self,
        *,
        owner: User,
        todo_id: int,
        target_user_id: int,
        permission: str,
    ) -> TodoAccess:
        todo = TodoItem.objects.get(pk=todo_id)
        if todo.owner_id != owner.id:
            raise AccessForbiddenError("Only todo owner can grant access.")
        target_user = User.objects.get(pk=target_user_id)
        access, _ = TodoAccess.objects.update_or_create(
            todo=todo,
            user=target_user,
            defaults={"permission": permission},
        )
        return access

    def list_access_for_owner(self, owner: User) -> list[TodoAccess]:
        return list(TodoAccess.objects.filter(todo__owner=owner).select_related("todo", "user"))

    @staticmethod
    def allowed_permissions() -> list[str]:
        return [AccessPermission.READ, AccessPermission.EDIT]
