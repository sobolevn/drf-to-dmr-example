from django.urls import path

from todo.views import TodoDetailController, TodoListController, TodoMarkDoneController

urlpatterns = [
    path('', TodoListController.as_view(), name='todo-list'),
    path('<int:pk>/', TodoDetailController.as_view(), name='todo-detail'),
    path(
        '<int:pk>/mark-done/',
        TodoMarkDoneController.as_view(),
        name='todo-mark-done',
    ),
]
