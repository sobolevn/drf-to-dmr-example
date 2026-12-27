from __future__ import annotations

from datetime import UTC, datetime
from http import HTTPStatus
from typing import override

from dmr import APIError, Body, Controller, modify
from dmr.errors import ErrorType
from dmr.plugins.msgspec import MsgspecSerializer
from dmr.security.jwt.views import (
    ObtainTokensPayload,
    ObtainTokensSyncController,
    RefreshTokenSyncController,
)
from dmr.throttling import Rate, SyncThrottle

from app.di import get_container
from identity.dtos import (
    RegistrationRequest,
    TokenObtainRequest,
    TokenObtainResponse,
    TokenRefreshRequest,
    TokenRefreshResponse,
)
from identity.services import IdentityService, UsernameTakenError


class RegistrationController(Controller[MsgspecSerializer]):
    """Handles new user registration."""

    auth = None
    throttling = (SyncThrottle(10, Rate.hour),)

    @modify(status_code=HTTPStatus.CREATED)
    def post(self, parsed_body: Body[RegistrationRequest]) -> None:
        """Register a new user account."""
        identity_service = get_container().resolve(IdentityService)
        try:
            identity_service.register_user(
                username=parsed_body.username,
                password=parsed_body.password,
            )
        except UsernameTakenError as err:
            raise APIError(
                self.format_error(
                    'Username is already taken.',
                    error_type=ErrorType.user_msg,
                ),
                status_code=HTTPStatus.BAD_REQUEST,
            ) from err


class TokenObtainController(
    ObtainTokensSyncController[
        MsgspecSerializer,
        TokenObtainRequest,
        TokenObtainResponse,
    ],
):
    """Token obtain controller with rate limiting."""

    auth = None
    throttling = (SyncThrottle(10, Rate.hour),)

    @override
    def convert_auth_payload(
        self,
        payload: TokenObtainRequest,
    ) -> ObtainTokensPayload:
        """Convert the request payload for authentication."""
        return ObtainTokensPayload(
            username=payload['username'],
            password=payload['password'],
        )

    @override
    def make_api_response(self) -> TokenObtainResponse:
        """Return tokens with access/refresh keys for parity."""
        now = datetime.now(UTC)
        return TokenObtainResponse(
            access=self.create_jwt_token(
                expiration=now + self.jwt_expiration,
                token_type='access',
            ),
            refresh=self.create_jwt_token(
                expiration=now + self.jwt_refresh_expiration,
                token_type='refresh',
            ),
        )


class TokenRefreshController(
    RefreshTokenSyncController[
        MsgspecSerializer,
        TokenRefreshRequest,
        TokenRefreshResponse,
    ],
):
    """Token refresh controller with rate limiting."""

    auth = None
    throttling = (SyncThrottle(10, Rate.hour),)

    @override
    def convert_refresh_payload(
        self,
        payload: TokenRefreshRequest,
    ) -> str:
        """Extract the refresh token from the request."""
        return payload['refresh']

    @override
    def make_api_response(self) -> TokenRefreshResponse:
        """Return new tokens with access/refresh keys for parity."""
        now = datetime.now(UTC)
        return TokenRefreshResponse(
            access=self.create_jwt_token(
                expiration=now + self.jwt_expiration,
                token_type='access',
            ),
            refresh=self.create_jwt_token(
                expiration=now + self.jwt_refresh_expiration,
                token_type='refresh',
            ),
        )
