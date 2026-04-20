from __future__ import annotations

from typing import cast

from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from app.di import get_container
from todo.serializers import (
    TodoCreateSerializer,
    TodoSerializer,
    TodoUpdateSerializer,
)
from todo.services import (
    TodoEditForbiddenError,
    TodoReadForbiddenError,
    TodoService,
)


class TodoViewSet(viewsets.ViewSet):
    """ViewSet for todo item CRUD operations."""

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'todo'

    def _service(self) -> TodoService:
        return cast(TodoService, get_container().resolve(TodoService))

    @staticmethod
    def _user(request: Request) -> User:
        user = request.user
        if not isinstance(user, User):
            raise PermissionError('Authenticated user required')
        return user

    def list(self, request: Request) -> Response:
        """List all todos for the authenticated user."""
        todos = self._service().list_todos_for_user(self._user(request))
        return Response(TodoSerializer(todos, many=True).data)

    def create(self, request: Request) -> Response:
        """Create a new todo item."""
        serializer = TodoCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        todo = self._service().create_todo(
            owner=self._user(request),
            title=serializer.validated_data['title'],
            description=serializer.validated_data['description'],
        )
        return Response(
            TodoSerializer(todo).data, status=status.HTTP_201_CREATED
        )

    def retrieve(self, request: Request, pk: str) -> Response:
        """Retrieve a single todo item by ID."""
        try:
            todo = self._service().get_todo_for_read(
                self._user(request), int(pk)
            )
        except ObjectDoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        except TodoReadForbiddenError:
            return Response(status=status.HTTP_403_FORBIDDEN)
        return Response(TodoSerializer(todo).data)

    def partial_update(self, request: Request, pk: str) -> Response:
        """Update a todo item partially."""
        serializer = TodoUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            todo = self._service().update_todo(
                user=self._user(request),
                todo_id=int(pk),
                title=serializer.validated_data.get('title'),
                description=serializer.validated_data.get('description'),
                is_done=serializer.validated_data.get('is_done'),
            )
        except ObjectDoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        except TodoEditForbiddenError:
            return Response(status=status.HTTP_403_FORBIDDEN)
        return Response(TodoSerializer(todo).data)

    @action(detail=True, methods=['post'], url_path='mark-done')
    def mark_done(self, request: Request, pk: str) -> Response:
        """Mark a todo item as completed."""
        try:
            todo = self._service().mark_done(
                user=self._user(request), todo_id=int(pk)
            )
        except ObjectDoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        except TodoEditForbiddenError:
            return Response(status=status.HTTP_403_FORBIDDEN)
        return Response(TodoSerializer(todo).data)
