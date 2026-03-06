import re
import uuid
import secrets

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.password_validation import validate_password
from django.core.validators import validate_email

from .formatting import generate_secure_password


def validate_username(value: str):
    """
    Custom validation logic for usernames.
    """
    normalised_value = value.lower().strip()
    # 1. Block specific forbidden words
    forbidden_usernames = [
        "admin",
        "superadmin",
        "root",
        "superuser",
        "staff",
        "support",
        "dev",
        "help",
    ]

    if normalised_value in forbidden_usernames:
        raise ValidationError(
            _("%(value)s cannot be used as a username."),
            params={"value": normalised_value},
        )

    # 2. Ensure it starts with a letter
    if not re.match(r"^[a-zA-Z]", normalised_value):
        raise ValidationError(
            _("Username must start with a letter."),
        )

    # 3. Check for minimum complexity
    if normalised_value.endswith((",", ".")):
        raise ValidationError(
            _("Username cannot end with a comma or a period."),
        )

    return True, normalised_value


def get_validated_password(user=None):
    """
    Generates a password and verifies it against settings.py logic.
    """
    while True:
        password = generate_secure_password()
        try:
            # This checks AGAINST AUTH_PASSWORD_VALIDATORS list in settings.py
            validate_password(password, user=user)
            return password
        except ValidationError:
            # If by some miracle it fails a validator, loop and try again
            continue


def validate_and_normalize_email(email_string: str):
    """
    Validates syntax and normalizes email for database consistency.
    """
    if not email_string:
        raise ValidationError("Email is required.")

    # 1. Clean whitespace and lowercase everything
    # (Normalization prevents 'User@Gmail.com' and 'user@gmail.com' being 2 accounts)
    email = email_string.strip().lower()

    # 2. RFC 5321 length check (Max 254 characters)
    if len(email) > 254:
        raise ValidationError("Email address is too long.")

    # 3. Use Django's internal moderately-complex regex validator
    try:
        validate_email(email)
    except ValidationError:
        raise ValidationError("Enter a valid email address.")

    return email


def is_valid_uuid(uuid_to_test) -> bool:
    """
    Check if uuid_to_test is a valid UUID.
    """
    try:
        # If the string is a valid hex-format UUID, this succeeds
        uuid_obj = uuid.UUID(str(uuid_to_test), version=4)
        return str(uuid_obj) == str(uuid_to_test)
    except ValueError:
        return False


def generate_session_id():
    return secrets.token_urlsafe(32)
