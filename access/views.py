from __future__ import annotations

from http import HTTPStatus
from typing import cast

from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist

from dmr import Body, Controller, ResponseSpec, modify
from dmr.errors import ErrorModel, ErrorType
from dmr.plugins.pydantic import PydanticSerializer
from dmr.response import APIError
from dmr.security.jwt import JWTSyncAuth
from dmr.throttling import Rate, SyncThrottle

from access.serializers import AccessGrantBody, AccessOut
from access.services import AccessForbiddenError, AccessService
from app.di import get_container


class AccessController(Controller[PydanticSerializer]):
    """Controller for managing shared access permissions."""

    auth = [JWTSyncAuth()]
    throttling = [SyncThrottle(60, Rate.hour)]

    def _service(self) -> AccessService:
        return cast(AccessService, get_container().resolve(AccessService))

    def _user(self) -> User:
        return cast(User, self.request.user)

    def get(self) -> list[AccessOut]:
        """List all access entries for the authenticated user's todos."""
        entries = self._service().list_access_for_owner(self._user())
        return [AccessOut.from_model(e) for e in entries]

    @modify(
        status_code=HTTPStatus.CREATED,
        extra_responses=[
            ResponseSpec(ErrorModel, status_code=HTTPStatus.NOT_FOUND),
            ResponseSpec(ErrorModel, status_code=HTTPStatus.FORBIDDEN),
        ],
    )
    def post(self, parsed_body: Body[AccessGrantBody]) -> AccessOut:
        """Grant access to a todo item for another user."""
        try:
            entry = self._service().grant_access(
                owner=self._user(),
                todo_id=parsed_body.todo_id,
                target_user_id=parsed_body.user_id,
                permission=parsed_body.permission,
            )
        except ObjectDoesNotExist:
            raise APIError(
                self.format_error(
                    'Not found', error_type=ErrorType.not_found
                ),
                status_code=HTTPStatus.NOT_FOUND,
            )
        except AccessForbiddenError:
            raise APIError(
                self.format_error(
                    'Forbidden', error_type=ErrorType.user_msg
                ),
                status_code=HTTPStatus.FORBIDDEN,
            )
        return AccessOut.from_model(entry)
