import pytest
from rest_framework import status
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_openapi_schema_contains_all_app_paths(api_client: APIClient) -> None:
    response = api_client.get('/api/schema/')

    assert response.status_code == status.HTTP_200_OK
    paths = response.data['paths']
    assert '/api/identity/register/' in paths
    assert '/api/todos/' in paths
    assert '/api/access/' in paths
