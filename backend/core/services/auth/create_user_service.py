import logging
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.db import IntegrityError
from django.contrib.auth.models import AbstractUser

from ...utils.crypto import Crypto

logger = logging.getLogger(__name__)
CustomUser = get_user_model()
c = Crypto()


class CreateUserService:

    @staticmethod
    def create_user(
        username: str,
        email: str,
        password: str,
        phone_number: str,
        first_name: str,
        last_name: str,
        middle_name: str | None = None,
    ) -> AbstractUser | None:
        # Check if username  or email already exists
        email_hash = c.hash_data(email)
        if CustomUser.objects.filter(
            Q(username=username) | Q(email_hash=email_hash)
        ).exists():
            return None

        try:
            user = CustomUser.objects.create_user(
                username=username,
                email=email,
                password=password,
                phone_number=phone_number,
                first_name=first_name,
                middle_name=middle_name,
                last_name=last_name,
            )
            logger.info(f"User created: {user.username}")
            return user
        except IntegrityError as i:
            logger.error(f"Integrity error while creating user: {i}")
            return None
        except ValidationError as v:
            logger.error(f"Validation error while creating user: {v}")
            return None
