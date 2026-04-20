from __future__ import annotations

import datetime

import pydantic

from todo.models import TodoItem


class TodoCreateBody(pydantic.BaseModel):
    """Request body for creating a new todo item."""

    title: str = pydantic.Field(max_length=255)
    description: str = ''


class TodoUpdateBody(pydantic.BaseModel):
    """Request body for partially updating an existing todo item."""

    title: str | None = pydantic.Field(default=None, max_length=255)
    description: str | None = None
    is_done: bool | None = None


class TodoOut(pydantic.BaseModel):
    """Response schema for a todo item."""

    id: int
    owner: int
    title: str
    description: str
    is_done: bool
    created_at: datetime.datetime
    updated_at: datetime.datetime

    @classmethod
    def from_model(cls, obj: TodoItem) -> TodoOut:
        """Build response from a TodoItem model instance."""
        return cls(
            id=obj.id,
            owner=obj.owner_id,
            title=obj.title,
            description=obj.description,
            is_done=obj.is_done,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
        )
