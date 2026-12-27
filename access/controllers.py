from __future__ import annotations

from http import HTTPStatus

from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist
from dmr import APIError, Body, Controller, ResponseSpec, modify
from dmr.errors import ErrorType
from dmr.plugins.msgspec import MsgspecSerializer
from dmr.security import AuthenticatedHttpRequest
from dmr.throttling import Rate, SyncThrottle

from access.dtos import AccessEntryResponse, AccessGrantRequest
from access.models import TodoAccess
from access.services import AccessForbiddenError, AccessService
from app.di import get_container


def _access_to_response(entry: TodoAccess) -> AccessEntryResponse:
    """Convert a TodoAccess model instance to a response DTO."""
    return AccessEntryResponse(
        id=entry.id,
        todo=entry.todo_id,
        user=entry.user_id,
        permission=entry.permission,
    )


_FORBIDDEN_SPEC = ResponseSpec(None, status_code=HTTPStatus.FORBIDDEN)
_NOT_FOUND_SPEC = ResponseSpec(None, status_code=HTTPStatus.NOT_FOUND)


class AccessListController(Controller[MsgspecSerializer]):
    """Handles access entry listing and granting."""

    request: AuthenticatedHttpRequest[User]
    throttling = (SyncThrottle(60, Rate.hour),)
    exclude_validate_responses = {HTTPStatus.FORBIDDEN, HTTPStatus.NOT_FOUND}

    def get(self) -> list[AccessEntryResponse]:
        """List all access entries for the authenticated user's todos."""
        service = get_container().resolve(AccessService)
        entries = service.list_access_for_owner(self.request.user)
        return [_access_to_response(e) for e in entries]

    @modify(
        status_code=HTTPStatus.CREATED,
        extra_responses=[_FORBIDDEN_SPEC, _NOT_FOUND_SPEC],
    )
    def post(
        self,
        parsed_body: Body[AccessGrantRequest],
    ) -> AccessEntryResponse:
        """Grant access to a todo item for another user."""
        service = get_container().resolve(AccessService)
        try:
            entry = service.grant_access(
                owner=self.request.user,
                todo_id=parsed_body.todo_id,
                target_user_id=parsed_body.user_id,
                permission=parsed_body.permission,
            )
        except ObjectDoesNotExist as err:
            raise APIError(
                self.format_error('Not found', error_type=ErrorType.user_msg),
                status_code=HTTPStatus.NOT_FOUND,
            ) from err
        except AccessForbiddenError as err:
            raise APIError(
                self.format_error('Forbidden', error_type=ErrorType.user_msg),
                status_code=HTTPStatus.FORBIDDEN,
            ) from err
        return _access_to_response(entry)
