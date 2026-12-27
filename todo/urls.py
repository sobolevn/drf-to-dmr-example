from dmr.routing import Router, path

from todo.controllers import (
    TodoDetailController,
    TodoListController,
    TodoMarkDoneController,
)

router = Router(
    '',
    [
        path('', TodoListController.as_view(), name='todo-list'),
        path('<int:pk>/', TodoDetailController.as_view(), name='todo-detail'),
        path(
            '<int:pk>/mark-done/',
            TodoMarkDoneController.as_view(),
            name='todo-mark-done',
        ),
    ],
)

urlpatterns = router.urls
