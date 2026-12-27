from __future__ import annotations

from http import HTTPStatus

from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist
from dmr import APIError, Body, Controller, Path, ResponseSpec, modify
from dmr.errors import ErrorType
from dmr.plugins.msgspec import MsgspecSerializer
from dmr.security import AuthenticatedHttpRequest
from dmr.throttling import Rate, SyncThrottle

from app.di import get_container
from todo.dtos import (
    TodoCreateRequest,
    TodoItemResponse,
    TodoPathParams,
    TodoUpdateRequest,
)
from todo.models import TodoItem
from todo.services import (
    TodoEditForbiddenError,
    TodoReadForbiddenError,
    TodoService,
)


def _todo_to_response(todo: TodoItem) -> TodoItemResponse:
    """Convert a TodoItem model instance to a response DTO."""
    return TodoItemResponse(
        id=todo.id,
        owner=todo.owner_id,
        title=todo.title,
        description=todo.description,
        is_done=todo.is_done,
        created_at=todo.created_at.isoformat(),
        updated_at=todo.updated_at.isoformat(),
    )


_FORBIDDEN_SPEC = ResponseSpec(None, status_code=HTTPStatus.FORBIDDEN)
_NOT_FOUND_SPEC = ResponseSpec(None, status_code=HTTPStatus.NOT_FOUND)


class TodoListController(Controller[MsgspecSerializer]):
    """Handles todo list and creation."""

    request: AuthenticatedHttpRequest[User]
    throttling = (SyncThrottle(100, Rate.hour),)

    def get(self) -> list[TodoItemResponse]:
        """List all todos for the authenticated user."""
        service = get_container().resolve(TodoService)
        todos = service.list_todos_for_user(self.request.user)
        return [_todo_to_response(t) for t in todos]

    @modify(status_code=HTTPStatus.CREATED)
    def post(
        self,
        parsed_body: Body[TodoCreateRequest],
    ) -> TodoItemResponse:
        """Create a new todo item."""
        service = get_container().resolve(TodoService)
        todo = service.create_todo(
            owner=self.request.user,
            title=parsed_body.title,
            description=parsed_body.description,
        )
        return _todo_to_response(todo)


class TodoDetailController(Controller[MsgspecSerializer]):
    """Handles single todo item retrieval and update."""

    request: AuthenticatedHttpRequest[User]
    throttling = (SyncThrottle(100, Rate.hour),)
    exclude_validate_responses = {HTTPStatus.FORBIDDEN, HTTPStatus.NOT_FOUND}

    def get(
        self,
        parsed_path: Path[TodoPathParams],
    ) -> TodoItemResponse:
        """Retrieve a single todo item by ID."""
        service = get_container().resolve(TodoService)
        try:
            todo = service.get_todo_for_read(
                self.request.user, parsed_path.pk
            )
        except ObjectDoesNotExist as err:
            raise APIError(
                self.format_error('Not found', error_type=ErrorType.user_msg),
                status_code=HTTPStatus.NOT_FOUND,
            ) from err
        except TodoReadForbiddenError as err:
            raise APIError(
                self.format_error('Forbidden', error_type=ErrorType.user_msg),
                status_code=HTTPStatus.FORBIDDEN,
            ) from err
        return _todo_to_response(todo)

    def patch(
        self,
        parsed_body: Body[TodoUpdateRequest],
        parsed_path: Path[TodoPathParams],
    ) -> TodoItemResponse:
        """Update a todo item partially."""
        service = get_container().resolve(TodoService)
        try:
            todo = service.update_todo(
                user=self.request.user,
                todo_id=parsed_path.pk,
                title=parsed_body.title,
                description=parsed_body.description,
                is_done=parsed_body.is_done,
            )
        except ObjectDoesNotExist as err:
            raise APIError(
                self.format_error('Not found', error_type=ErrorType.user_msg),
                status_code=HTTPStatus.NOT_FOUND,
            ) from err
        except TodoEditForbiddenError as err:
            raise APIError(
                self.format_error('Forbidden', error_type=ErrorType.user_msg),
                status_code=HTTPStatus.FORBIDDEN,
            ) from err
        return _todo_to_response(todo)


class TodoMarkDoneController(Controller[MsgspecSerializer]):
    """Handles marking a todo item as completed."""

    request: AuthenticatedHttpRequest[User]
    throttling = (SyncThrottle(100, Rate.hour),)
    exclude_validate_responses = {HTTPStatus.FORBIDDEN, HTTPStatus.NOT_FOUND}

    @modify(status_code=HTTPStatus.OK)
    def post(
        self,
        parsed_path: Path[TodoPathParams],
    ) -> TodoItemResponse:
        """Mark a todo item as completed."""
        service = get_container().resolve(TodoService)
        try:
            todo = service.mark_done(
                user=self.request.user,
                todo_id=parsed_path.pk,
            )
        except ObjectDoesNotExist as err:
            raise APIError(
                self.format_error('Not found', error_type=ErrorType.user_msg),
                status_code=HTTPStatus.NOT_FOUND,
            ) from err
        except TodoEditForbiddenError as err:
            raise APIError(
                self.format_error('Forbidden', error_type=ErrorType.user_msg),
                status_code=HTTPStatus.FORBIDDEN,
            ) from err
        return _todo_to_response(todo)
