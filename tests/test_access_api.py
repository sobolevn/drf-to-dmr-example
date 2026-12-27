import pytest
from django.contrib.auth.models import User
from dmr.test import DMRClient

from access.models import AccessPermission, TodoAccess
from todo.models import TodoItem


@pytest.mark.django_db
def test_owner_can_grant_access_and_list_entries(
    auth_client: DMRClient,
    user: User,
    second_user: User,
) -> None:
    todo = TodoItem.objects.create(owner=user, title='one', description='')

    grant = auth_client.post(
        '/api/access/',
        {
            'todo_id': todo.id,
            'user_id': second_user.id,
            'permission': AccessPermission.READ,
        },
        content_type='application/json',
    )
    listing = auth_client.get('/api/access/')

    assert grant.status_code == 201
    assert listing.status_code == 200
    assert len(listing.json()) == 1


@pytest.mark.django_db
def test_non_owner_cannot_grant_access(
    second_auth_client: DMRClient,
    user: User,
    second_user: User,
) -> None:
    todo = TodoItem.objects.create(owner=user, title='one', description='')

    response = second_auth_client.post(
        '/api/access/',
        {
            'todo_id': todo.id,
            'user_id': user.id,
            'permission': AccessPermission.READ,
        },
        content_type='application/json',
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_access_create_updates_existing_permission(
    auth_client: DMRClient,
    user: User,
    second_user: User,
) -> None:
    todo = TodoItem.objects.create(owner=user, title='one', description='')
    TodoAccess.objects.create(
        todo=todo, user=second_user, permission=AccessPermission.READ
    )

    response = auth_client.post(
        '/api/access/',
        {
            'todo_id': todo.id,
            'user_id': second_user.id,
            'permission': AccessPermission.EDIT,
        },
        content_type='application/json',
    )

    assert response.status_code == 201
    assert (
        TodoAccess.objects.get(todo=todo, user=second_user).permission
        == AccessPermission.EDIT
    )
