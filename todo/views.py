from __future__ import annotations

from http import HTTPStatus
from typing import cast

import pydantic
from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist

from dmr import Body, Controller, Path, ResponseSpec, modify
from dmr.errors import ErrorModel, ErrorType
from dmr.plugins.pydantic import PydanticSerializer
from dmr.response import APIError
from dmr.security.jwt import JWTSyncAuth
from dmr.throttling import Rate, SyncThrottle

from app.di import get_container
from todo.serializers import TodoCreateBody, TodoOut, TodoUpdateBody
from todo.services import TodoEditForbiddenError, TodoReadForbiddenError, TodoService


class _TodoPath(pydantic.BaseModel):
    pk: int


class TodoListController(Controller[PydanticSerializer]):
    """Controller for listing and creating todo items."""

    auth = [JWTSyncAuth()]
    throttling = [SyncThrottle(100, Rate.hour)]

    def _service(self) -> TodoService:
        return cast(TodoService, get_container().resolve(TodoService))

    def _user(self) -> User:
        return cast(User, self.request.user)

    def get(self) -> list[TodoOut]:
        """List all todos for the authenticated user."""
        todos = self._service().list_todos_for_user(self._user())
        return [TodoOut.from_model(t) for t in todos]

    @modify(status_code=HTTPStatus.CREATED)
    def post(self, parsed_body: Body[TodoCreateBody]) -> TodoOut:
        """Create a new todo item."""
        todo = self._service().create_todo(
            owner=self._user(),
            title=parsed_body.title,
            description=parsed_body.description,
        )
        return TodoOut.from_model(todo)


class TodoDetailController(Controller[PydanticSerializer]):
    """Controller for retrieving and updating a single todo item."""

    auth = [JWTSyncAuth()]
    throttling = [SyncThrottle(100, Rate.hour)]

    def _service(self) -> TodoService:
        return cast(TodoService, get_container().resolve(TodoService))

    def _user(self) -> User:
        return cast(User, self.request.user)

    @modify(
        extra_responses=[
            ResponseSpec(ErrorModel, status_code=HTTPStatus.NOT_FOUND),
            ResponseSpec(ErrorModel, status_code=HTTPStatus.FORBIDDEN),
        ],
    )
    def get(self, parsed_path: Path[_TodoPath]) -> TodoOut:
        """Retrieve a single todo item by ID."""
        try:
            todo = self._service().get_todo_for_read(
                self._user(), parsed_path.pk
            )
        except ObjectDoesNotExist:
            raise APIError(
                self.format_error(
                    'Not found', error_type=ErrorType.not_found
                ),
                status_code=HTTPStatus.NOT_FOUND,
            )
        except TodoReadForbiddenError:
            raise APIError(
                self.format_error(
                    'Forbidden', error_type=ErrorType.user_msg
                ),
                status_code=HTTPStatus.FORBIDDEN,
            )
        return TodoOut.from_model(todo)

    @modify(
        extra_responses=[
            ResponseSpec(ErrorModel, status_code=HTTPStatus.NOT_FOUND),
            ResponseSpec(ErrorModel, status_code=HTTPStatus.FORBIDDEN),
        ],
    )
    def patch(
        self, parsed_path: Path[_TodoPath], parsed_body: Body[TodoUpdateBody]
    ) -> TodoOut:
        """Update a todo item partially."""
        try:
            todo = self._service().update_todo(
                user=self._user(),
                todo_id=parsed_path.pk,
                title=parsed_body.title,
                description=parsed_body.description,
                is_done=parsed_body.is_done,
            )
        except ObjectDoesNotExist:
            raise APIError(
                self.format_error(
                    'Not found', error_type=ErrorType.not_found
                ),
                status_code=HTTPStatus.NOT_FOUND,
            )
        except TodoEditForbiddenError:
            raise APIError(
                self.format_error(
                    'Forbidden', error_type=ErrorType.user_msg
                ),
                status_code=HTTPStatus.FORBIDDEN,
            )
        return TodoOut.from_model(todo)


class TodoMarkDoneController(Controller[PydanticSerializer]):
    """Controller for marking a todo item as done."""

    auth = [JWTSyncAuth()]
    throttling = [SyncThrottle(100, Rate.hour)]

    def _service(self) -> TodoService:
        return cast(TodoService, get_container().resolve(TodoService))

    def _user(self) -> User:
        return cast(User, self.request.user)

    @modify(
        status_code=HTTPStatus.OK,
        extra_responses=[
            ResponseSpec(ErrorModel, status_code=HTTPStatus.NOT_FOUND),
            ResponseSpec(ErrorModel, status_code=HTTPStatus.FORBIDDEN),
        ],
    )
    def post(self, parsed_path: Path[_TodoPath]) -> TodoOut:
        """Mark a todo item as completed."""
        try:
            todo = self._service().mark_done(
                user=self._user(), todo_id=parsed_path.pk
            )
        except ObjectDoesNotExist:
            raise APIError(
                self.format_error(
                    'Not found', error_type=ErrorType.not_found
                ),
                status_code=HTTPStatus.NOT_FOUND,
            )
        except TodoEditForbiddenError:
            raise APIError(
                self.format_error(
                    'Forbidden', error_type=ErrorType.user_msg
                ),
                status_code=HTTPStatus.FORBIDDEN,
            )
        return TodoOut.from_model(todo)
