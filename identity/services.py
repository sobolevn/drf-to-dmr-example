from django.contrib.auth.models import User


class UsernameTakenError(Exception):
    """Raised when a registration username is already in use."""


class IdentityService:
    """Handles user registration and identity management."""

    def register_user(self, username: str, password: str) -> User:
        """Register a new user with the given credentials."""
        if User.objects.filter(username=username).exists():
            raise UsernameTakenError('Username is already taken.')
        return User.objects.create_user(username=username, password=password)
