from punq import Container

from access.services import AccessService
from identity.services import IdentityService
from todo.services import TodoService


def build_container() -> Container:
    container = Container()
    container.register(IdentityService)
    container.register(TodoService)
    container.register(AccessService)
    return container


_container: Container | None = None


def get_container() -> Container:
    global _container
    if _container is None:
        _container = build_container()
    return _container
