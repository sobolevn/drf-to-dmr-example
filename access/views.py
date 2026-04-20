from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist
from rest_framework import status, viewsets
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from typing import cast

from access.serializers import AccessGrantSerializer, AccessSerializer
from access.services import AccessForbiddenError, AccessService
from app.di import get_container


class AccessViewSet(viewsets.ViewSet):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "access"

    def _service(self) -> AccessService:
        return cast(AccessService, get_container().resolve(AccessService))

    @staticmethod
    def _user(request: Request) -> User:
        user = request.user
        if not isinstance(user, User):
            raise PermissionError("Authenticated user required")
        return user

    def list(self, request: Request) -> Response:
        entries = self._service().list_access_for_owner(self._user(request))
        return Response(AccessSerializer(entries, many=True).data)

    def create(self, request: Request) -> Response:
        serializer = AccessGrantSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            entry = self._service().grant_access(
                owner=self._user(request),
                todo_id=serializer.validated_data["todo_id"],
                target_user_id=serializer.validated_data["user_id"],
                permission=serializer.validated_data["permission"],
            )
        except ObjectDoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        except AccessForbiddenError:
            return Response(status=status.HTTP_403_FORBIDDEN)
        return Response(AccessSerializer(entry).data, status=status.HTTP_201_CREATED)
