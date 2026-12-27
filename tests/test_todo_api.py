from datetime import timedelta

import pytest
from django.contrib.auth.models import User
from django.utils import timezone
from dmr.test import DMRClient

from access.models import AccessPermission, TodoAccess
from todo.models import TodoItem


@pytest.mark.django_db
def test_todo_requires_authentication(api_client: DMRClient) -> None:
    response = api_client.get('/api/todos/')

    assert response.status_code == 401


@pytest.mark.django_db
def test_owner_can_create_and_list_todo(
    auth_client: DMRClient, user: User
) -> None:
    create = auth_client.post(
        '/api/todos/',
        {'title': 'buy milk', 'description': '2L'},
        content_type='application/json',
    )
    list_response = auth_client.get('/api/todos/')

    assert create.status_code == 201
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1
    assert list_response.json()[0]['title'] == 'buy milk'


@pytest.mark.django_db
def test_user_with_read_access_can_retrieve_but_not_edit(
    auth_client: DMRClient,
    second_auth_client: DMRClient,
    user: User,
    second_user: User,
) -> None:
    todo = TodoItem.objects.create(owner=user, title='one', description='')
    TodoAccess.objects.create(
        todo=todo, user=second_user, permission=AccessPermission.READ
    )

    retrieve = second_auth_client.get(f'/api/todos/{todo.id}/')
    edit = second_auth_client.patch(
        f'/api/todos/{todo.id}/',
        {'title': 'new'},
        content_type='application/json',
    )

    assert retrieve.status_code == 200
    assert edit.status_code == 403


@pytest.mark.django_db
def test_user_with_edit_access_can_edit_and_mark_done(
    second_auth_client: DMRClient,
    user: User,
    second_user: User,
) -> None:
    todo = TodoItem.objects.create(owner=user, title='one', description='')
    TodoAccess.objects.create(
        todo=todo, user=second_user, permission=AccessPermission.EDIT
    )

    edit = second_auth_client.patch(
        f'/api/todos/{todo.id}/',
        {'title': 'new'},
        content_type='application/json',
    )
    mark_done = second_auth_client.post(f'/api/todos/{todo.id}/mark-done/')
    todo.refresh_from_db()

    assert edit.status_code == 200
    assert mark_done.status_code == 200
    assert todo.title == 'new'
    assert todo.is_done is True


@pytest.mark.django_db
def test_cannot_edit_todo_older_than_7_days(
    auth_client: DMRClient, user: User
) -> None:
    todo = TodoItem.objects.create(owner=user, title='old', description='')
    todo.created_at = timezone.now() - timedelta(days=8)
    todo.save(update_fields=['created_at'])

    response = auth_client.patch(
        f'/api/todos/{todo.id}/',
        {'title': 'updated'},
        content_type='application/json',
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_user_without_access_cannot_read(
    second_auth_client: DMRClient, user: User
) -> None:
    todo = TodoItem.objects.create(owner=user, title='private', description='')

    response = second_auth_client.get(f'/api/todos/{todo.id}/')

    assert response.status_code == 403
