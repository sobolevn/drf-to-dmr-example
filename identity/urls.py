from django.urls import path

from identity.views import (
    RegistrationView,
    ThrottledTokenObtainPairView,
    ThrottledTokenRefreshView,
)

urlpatterns = [
    path('register/', RegistrationView.as_view(), name='register'),
    path(
        'token/',
        ThrottledTokenObtainPairView.as_view(),
        name='token_obtain_pair',
    ),
    path(
        'token/refresh/',
        ThrottledTokenRefreshView.as_view(),
        name='token_refresh',
    ),
]
