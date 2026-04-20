from http import HTTPStatus

import pytest

from dmr.test import DMRClient


@pytest.mark.django_db
def test_openapi_schema_contains_all_app_paths(api_client: DMRClient) -> None:
    response = api_client.get('/api/schema/')

    assert response.status_code == HTTPStatus.OK
    paths = response.json()['paths']
    assert '/api/identity/register/' in paths
    assert '/api/todos/' in paths
    assert '/api/access/' in paths
