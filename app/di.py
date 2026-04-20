import functools

from punq import Container

from access.services import AccessService
from identity.services import IdentityService
from todo.services import TodoService


def build_container() -> Container:
    """Build and configure the dependency injection container."""
    container = Container()
    container.register(IdentityService)
    container.register(TodoService)
    container.register(AccessService)
    return container


@functools.cache
def get_container() -> Container:
    """Return a singleton dependency injection container."""
    return build_container()
