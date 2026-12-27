from django.contrib import admin
from django.urls import include, path
from dmr.openapi import build_schema
from dmr.openapi.views import OpenAPIJsonView
from dmr.routing import Router
from dmr.routing import path as dmr_path

router = Router(
    'api/',
    [
        dmr_path('identity/', include('identity.urls')),
        dmr_path('todos/', include('todo.urls')),
        dmr_path('access/', include('access.urls')),
    ],
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path(
        'api/schema/',
        OpenAPIJsonView.as_view(build_schema(router)),
        name='schema',
    ),
    router.to_urlpatterns(namespace='api'),
]
