from collections.abc import Iterator

import pytest
from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework.test import APIClient


@pytest.fixture(autouse=True)
def clear_cache() -> Iterator[None]:
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def user_password() -> str:
    return 'strong-password-123'


@pytest.fixture
def user(user_password: str) -> User:
    return User.objects.create_user(username='owner', password=user_password)


@pytest.fixture
def second_user(user_password: str) -> User:
    return User.objects.create_user(username='second', password=user_password)


@pytest.fixture
def auth_client(
    api_client: APIClient, user: User, user_password: str
) -> APIClient:
    response = api_client.post(
        '/api/identity/token/',
        {'username': user.username, 'password': user_password},
        format='json',
    )
    token = response.data['access']
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    return api_client


@pytest.fixture
def second_auth_client(
    api_client: APIClient, second_user: User, user_password: str
) -> APIClient:
    response = api_client.post(
        '/api/identity/token/',
        {'username': second_user.username, 'password': user_password},
        format='json',
    )
    token = response.data['access']
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    return api_client
