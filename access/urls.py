from django.urls import path

from access.views import AccessController

urlpatterns = [
    path('', AccessController.as_view(), name='access'),
]
