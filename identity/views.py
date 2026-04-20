from __future__ import annotations

from typing import cast

from rest_framework import permissions, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from app.di import get_container
from identity.serializers import RegistrationSerializer
from identity.services import IdentityService, UsernameTakenError


class RegistrationView(APIView):
    """Handles new user registration."""

    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'identity'

    def post(self, request: Request) -> Response:
        """Register a new user account."""
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identity_service = cast(
            IdentityService, get_container().resolve(IdentityService)
        )
        try:
            identity_service.register_user(
                username=serializer.validated_data['username'],
                password=serializer.validated_data['password'],
            )
        except UsernameTakenError:
            return Response(
                {'username': ['Username is already taken.']},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_201_CREATED)


class ThrottledTokenObtainPairView(TokenObtainPairView):
    """Token obtain view with rate limiting."""

    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = 'identity'


class ThrottledTokenRefreshView(TokenRefreshView):
    """Token refresh view with rate limiting."""

    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = 'identity'
