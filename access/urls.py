from dmr.routing import Router, path

from access.controllers import AccessListController

router = Router(
    '',
    [
        path('', AccessListController.as_view(), name='access-list'),
    ],
)

urlpatterns = router.urls
