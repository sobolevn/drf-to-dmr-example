from __future__ import annotations

from typing import Literal

import pydantic

from access.models import TodoAccess


class AccessGrantBody(pydantic.BaseModel):
    """Request body for granting access to a todo item."""

    todo_id: int = pydantic.Field(ge=1)
    user_id: int = pydantic.Field(ge=1)
    permission: Literal['read', 'edit']


class AccessOut(pydantic.BaseModel):
    """Response schema for a todo access entry."""

    id: int
    todo: int
    user: int
    permission: str

    @classmethod
    def from_model(cls, obj: TodoAccess) -> AccessOut:
        """Build response from a TodoAccess model instance."""
        return cls(
            id=obj.id,
            todo=obj.todo_id,
            user=obj.user_id,
            permission=obj.permission,
        )
