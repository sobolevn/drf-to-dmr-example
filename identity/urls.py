from dmr.routing import Router, path

from identity.controllers import (
    RegistrationController,
    TokenObtainController,
    TokenRefreshController,
)

router = Router(
    '',
    [
        path('register/', RegistrationController.as_view(), name='register'),
        path(
            'token/',
            TokenObtainController.as_view(),
            name='token_obtain_pair',
        ),
        path(
            'token/refresh/',
            TokenRefreshController.as_view(),
            name='token_refresh',
        ),
    ],
)

urlpatterns = router.urls
