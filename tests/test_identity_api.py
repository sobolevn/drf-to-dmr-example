import pytest
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_register_user_success(api_client: APIClient) -> None:
    response = api_client.post(
        '/api/identity/register/',
        {'username': 'new-user', 'password': 'strong-password-123'},
        format='json',
    )

    assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.django_db
def test_register_user_duplicate_username_returns_400(
    api_client: APIClient,
) -> None:
    api_client.post(
        '/api/identity/register/',
        {'username': 'new-user', 'password': 'strong-password-123'},
        format='json',
    )

    response = api_client.post(
        '/api/identity/register/',
        {'username': 'new-user', 'password': 'strong-password-123'},
        format='json',
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_identity_throttle_applied(api_client: APIClient) -> None:
    for index in range(10):
        response = api_client.post(
            '/api/identity/register/',
            {
                'username': f'new-user-{index}',
                'password': 'strong-password-123',
            },
            format='json',
        )
        assert response.status_code == status.HTTP_201_CREATED

    throttled = api_client.post(
        '/api/identity/register/',
        {'username': 'new-user-throttled', 'password': 'strong-password-123'},
        format='json',
    )

    assert throttled.status_code == status.HTTP_429_TOO_MANY_REQUESTS


@pytest.mark.django_db
def test_jwt_token_obtain_success(api_client: APIClient) -> None:
    api_client.post(
        '/api/identity/register/',
        {'username': 'new-user', 'password': 'strong-password-123'},
        format='json',
    )

    response = api_client.post(
        '/api/identity/token/',
        {'username': 'new-user', 'password': 'strong-password-123'},
        format='json',
    )

    assert response.status_code == status.HTTP_200_OK
    assert 'access' in response.data
    assert 'refresh' in response.data


@pytest.mark.django_db
def test_token_endpoint_is_throttled(api_client: APIClient) -> None:
    User.objects.create_user(
        username='throttle-user', password='strong-password-123'
    )
    payload = {'username': 'throttle-user', 'password': 'strong-password-123'}
    for _ in range(10):
        response = api_client.post(
            '/api/identity/token/', payload, format='json'
        )
        assert response.status_code == status.HTTP_200_OK

    throttled = api_client.post('/api/identity/token/', payload, format='json')
    assert throttled.status_code == status.HTTP_429_TOO_MANY_REQUESTS
