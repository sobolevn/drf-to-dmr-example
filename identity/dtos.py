
import msgspec
from typing_extensions import TypedDict


class RegistrationRequest(msgspec.Struct):
    """Validates user registration input."""

    username: str
    password: str


class TokenObtainRequest(TypedDict):
    """Validates token obtain input."""

    username: str
    password: str


class TokenObtainResponse(msgspec.Struct):
    """Token obtain response with access and refresh tokens."""

    access: str
    refresh: str


class TokenRefreshRequest(TypedDict):
    """Validates token refresh input."""

    refresh: str


class TokenRefreshResponse(msgspec.Struct):
    """Token refresh response with new access and refresh tokens."""

    access: str
    refresh: str
