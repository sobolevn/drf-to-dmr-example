from django.urls import include, path
from rest_framework.routers import DefaultRouter

from access.views import AccessViewSet

router = DefaultRouter()
router.register("", AccessViewSet, basename="access")

urlpatterns = [
    path("", include(router.urls)),
]
