from __future__ import annotations

import datetime as dt
from http import HTTPStatus
from typing import cast

from dmr import Body, Controller, ResponseSpec, modify
from dmr.errors import ErrorModel, ErrorType
from dmr.plugins.pydantic import PydanticSerializer
from dmr.response import APIError
from dmr.security.jwt.views import ObtainTokensPayload, ObtainTokensSyncController
from dmr.throttling import Rate, SyncThrottle

from app.di import get_container
from identity.serializers import ObtainTokensBody, RegistrationBody, TokensResponse
from identity.services import IdentityService, UsernameTakenError


class RegistrationController(Controller[PydanticSerializer]):
    """Handles new user registration."""

    auth = None
    throttling = [SyncThrottle(10, Rate.hour)]

    def _service(self) -> IdentityService:
        return cast(IdentityService, get_container().resolve(IdentityService))

    @modify(
        status_code=HTTPStatus.CREATED,
        extra_responses=[
            ResponseSpec(ErrorModel, status_code=HTTPStatus.BAD_REQUEST),
        ],
    )
    def post(self, parsed_body: Body[RegistrationBody]) -> None:
        """Register a new user account."""
        try:
            self._service().register_user(
                username=parsed_body.username,
                password=parsed_body.password,
            )
        except UsernameTakenError:
            raise APIError(
                self.format_error(
                    'Username is already taken.',
                    error_type=ErrorType.value_error,
                ),
                status_code=HTTPStatus.BAD_REQUEST,
            )


class TokenObtainController(
    ObtainTokensSyncController[PydanticSerializer, ObtainTokensBody, TokensResponse]
):
    """Controller for obtaining JWT access and refresh tokens."""

    auth = None
    throttling = [SyncThrottle(10, Rate.hour)]

    def convert_auth_payload(
        self, payload: ObtainTokensBody
    ) -> ObtainTokensPayload:
        """Convert the request body to Django authenticate kwargs."""
        return ObtainTokensPayload(
            username=payload['username'], password=payload['password']
        )

    def make_api_response(self) -> TokensResponse:
        """Build the token response with access and refresh tokens."""
        access_token = self.create_jwt_token(
            token_type='access',
            expiration=dt.datetime.now(dt.UTC) + self.jwt_expiration,
        )
        refresh_token = self.create_jwt_token(
            token_type='refresh',
            expiration=dt.datetime.now(dt.UTC) + self.jwt_refresh_expiration,
        )
        return TokensResponse(access=access_token, refresh=refresh_token)
