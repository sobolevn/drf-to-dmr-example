import msgspec


class AccessGrantRequest(msgspec.Struct):
    """Validates input for granting access to a todo item."""

    todo_id: int
    user_id: int
    permission: str


class AccessEntryResponse(msgspec.Struct):
    """Serializes todo access entries for API responses."""

    id: int
    todo: int
    user: int
    permission: str
