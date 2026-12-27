from collections.abc import Iterator

import pytest
from django.contrib.auth.models import User
from django.core.cache import cache
from dmr.test import DMRClient


@pytest.fixture(autouse=True)
def clear_cache() -> Iterator[None]:
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def api_client() -> DMRClient:
    return DMRClient()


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
    api_client: DMRClient, user: User, user_password: str
) -> DMRClient:
    response = api_client.post(
        '/api/identity/token/',
        {'username': user.username, 'password': user_password},
        content_type='application/json',
    )
    token = response.json()['access']
    api_client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {token}'
    return api_client


@pytest.fixture
def second_auth_client(
    api_client: DMRClient, second_user: User, user_password: str
) -> DMRClient:
    response = api_client.post(
        '/api/identity/token/',
        {'username': second_user.username, 'password': user_password},
        content_type='application/json',
    )
    token = response.json()['access']
    api_client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {token}'
    return api_client
