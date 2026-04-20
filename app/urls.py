from django.contrib import admin
from django.urls import include, path

from dmr.openapi import OpenAPIConfig, build_schema
from dmr.openapi.views import OpenAPIJsonView
from dmr.routing import Router

_api_patterns = [
    path('identity/', include('identity.urls')),
    path('todos/', include('todo.urls')),
    path('access/', include('access.urls')),
]

_router = Router('/api/', _api_patterns)
_schema = build_schema(
    _router,
    config=OpenAPIConfig(
        title='Django DMR TODO Example API',
        description='Identity, TODO, and access management API.',
        version='1.0.0',
    ),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/schema/', OpenAPIJsonView.as_view(schema=_schema), name='schema'),
    path('api/', include(_api_patterns)),
]

