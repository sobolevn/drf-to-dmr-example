from __future__ import annotations

from typing import TypedDict

import pydantic


class RegistrationBody(pydantic.BaseModel):
    """Request body for user registration."""

    username: str = pydantic.Field(max_length=150)
    password: str = pydantic.Field(min_length=8)


class TokensResponse(pydantic.BaseModel):
    """Response schema for JWT token endpoint."""

    access: str
    refresh: str


class ObtainTokensBody(TypedDict):
    """Request body for obtaining JWT tokens."""

    username: str
    password: str
