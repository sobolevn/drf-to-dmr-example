import msgspec


class TodoCreateRequest(msgspec.Struct):
    """Validates input for creating a new todo item."""

    title: str
    description: str = ''


class TodoUpdateRequest(msgspec.Struct):
    """Validates input for updating an existing todo item."""

    title: str | None = None
    description: str | None = None
    is_done: bool | None = None


class TodoPathParams(msgspec.Struct):
    """Path parameters for todo detail endpoints."""

    pk: int


class TodoItemResponse(msgspec.Struct):
    """Serializes todo items for API responses."""

    id: int
    owner: int
    title: str
    description: str
    is_done: bool
    created_at: str
    updated_at: str
