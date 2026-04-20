from http import HTTPStatus

import pytest
from django.contrib.auth.models import User

from dmr.test import DMRClient


@pytest.mark.django_db
def test_register_user_success(api_client: DMRClient) -> None:
    response = api_client.post(
        '/api/identity/register/',
        {'username': 'new-user', 'password': 'strong-password-123'},
    )

    assert response.status_code == HTTPStatus.CREATED


@pytest.mark.django_db
def test_register_user_duplicate_username_returns_400(
    api_client: DMRClient,
) -> None:
    api_client.post(
        '/api/identity/register/',
        {'username': 'new-user', 'password': 'strong-password-123'},
    )

    response = api_client.post(
        '/api/identity/register/',
        {'username': 'new-user', 'password': 'strong-password-123'},
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST


@pytest.mark.django_db
def test_identity_throttle_applied(api_client: DMRClient) -> None:
    for index in range(10):
        response = api_client.post(
            '/api/identity/register/',
            {
                'username': f'new-user-{index}',
                'password': 'strong-password-123',
            },
        )
        assert response.status_code == HTTPStatus.CREATED

    throttled = api_client.post(
        '/api/identity/register/',
        {'username': 'new-user-throttled', 'password': 'strong-password-123'},
    )

    assert throttled.status_code == HTTPStatus.TOO_MANY_REQUESTS


@pytest.mark.django_db
def test_jwt_token_obtain_success(api_client: DMRClient) -> None:
    api_client.post(
        '/api/identity/register/',
        {'username': 'new-user', 'password': 'strong-password-123'},
    )

    response = api_client.post(
        '/api/identity/token/',
        {'username': 'new-user', 'password': 'strong-password-123'},
    )

    assert response.status_code == HTTPStatus.OK
    assert 'access' in response.json()
    assert 'refresh' in response.json()


@pytest.mark.django_db
def test_token_endpoint_is_throttled(api_client: DMRClient) -> None:
    User.objects.create_user(
        username='throttle-user', password='strong-password-123'
    )
    payload = {'username': 'throttle-user', 'password': 'strong-password-123'}
    for _ in range(10):
        response = api_client.post('/api/identity/token/', payload)
        assert response.status_code == HTTPStatus.OK

    throttled = api_client.post('/api/identity/token/', payload)
    assert throttled.status_code == HTTPStatus.TOO_MANY_REQUESTS
