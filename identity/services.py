from django.contrib.auth.models import User


class UsernameTakenError(Exception):
    pass


class IdentityService:
    def register_user(self, username: str, password: str) -> User:
        if User.objects.filter(username=username).exists():
            raise UsernameTakenError("Username is already taken.")
        return User.objects.create_user(username=username, password=password)
