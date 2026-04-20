from django.urls import path

from identity.views import RegistrationController, TokenObtainController

urlpatterns = [
    path('register/', RegistrationController.as_view(), name='register'),
    path('token/', TokenObtainController.as_view(), name='token_obtain'),
]
