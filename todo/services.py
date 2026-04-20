from datetime import timedelta

from django.contrib.auth.models import User
from django.db.models import Q, QuerySet
from django.utils import timezone

from access.models import AccessPermission, TodoAccess
from todo.models import TodoItem


class TodoEditForbiddenError(Exception):
    """Raised when a user cannot edit a todo item."""


class TodoReadForbiddenError(Exception):
    """Raised when a user cannot read a todo item."""


class TodoService:
    """Business logic for todo item operations."""

    editable_for = timedelta(days=7)

    def create_todo(
        self, owner: User, title: str, description: str
    ) -> TodoItem:
        """Create a new todo item for the given owner."""
        return TodoItem.objects.create(
            owner=owner, title=title, description=description
        )

    def list_todos_for_user(self, user: User) -> QuerySet[TodoItem]:
        """Return all todos owned by or shared with the user."""
        return TodoItem.objects.filter(
            Q(owner=user) | Q(access_entries__user=user),
        ).distinct()

    def can_read(self, todo: TodoItem, user: User) -> bool:
        """Check whether a user can read a todo item."""
        return bool(
            todo.owner_id == user.id
            or TodoAccess.objects.filter(todo=todo, user=user).exists()
        )

    def can_edit(self, todo: TodoItem, user: User) -> bool:
        """Check whether a user can edit a todo item."""
        return bool(
            todo.owner_id == user.id
            or TodoAccess.objects.filter(
                todo=todo,
                user=user,
                permission=AccessPermission.EDIT,
            ).exists()
        )

    def _ensure_recently_created(self, todo: TodoItem) -> None:
        if timezone.now() - todo.created_at > self.editable_for:
            raise TodoEditForbiddenError(
                'Todo item can only be edited within 7 days of creation.'
            )

    def get_todo_for_read(self, user: User, todo_id: int) -> TodoItem:
        """Retrieve a todo item if the user has read access."""
        todo = TodoItem.objects.get(pk=todo_id)
        if not self.can_read(todo=todo, user=user):
            raise TodoReadForbiddenError(
                'You do not have read access to this todo.'
            )
        return todo

    def update_todo(
        self,
        *,
        user: User,
        todo_id: int,
        title: str | None,
        description: str | None,
        is_done: bool | None,
    ) -> TodoItem:
        """Update a todo item if the user has edit access."""
        todo = TodoItem.objects.get(pk=todo_id)
        if not self.can_edit(todo=todo, user=user):
            raise TodoEditForbiddenError(
                'You do not have edit access to this todo.'
            )
        self._ensure_recently_created(todo)
        if title is not None:
            todo.title = title
        if description is not None:
            todo.description = description
        if is_done is not None:
            todo.is_done = is_done
        todo.save(
            update_fields=['title', 'description', 'is_done', 'updated_at']
        )
        return todo

    def mark_done(self, *, user: User, todo_id: int) -> TodoItem:
        """Mark a todo item as done."""
        return self.update_todo(
            user=user,
            todo_id=todo_id,
            title=None,
            description=None,
            is_done=True,
        )
