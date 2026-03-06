import logging
from django.contrib.auth import authenticate
from django.http import HttpRequest
from django.utils import timezone
from django.contrib.auth.models import AbstractUser


class LoginUserService:

    @staticmethod
    def login_user(
        request: HttpRequest, username: str, password: str
    ) -> AbstractUser | None:
        user = authenticate(request, username=username, password=password)
        if user is not None:
            logging.info(f"User authenticated: {username}")
            user.last_login = timezone.now()  # type: ignore
            user.save(update_fields=["last_login"])  # type: ignore
            if not user.is_active:
                logging.warning(f"User account is disabled: {username}")
                return None
            return user
        else:
            logging.warning(f"Authentication failed for username: {username}")
            return None
