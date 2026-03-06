import logging
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from django.http import HttpResponse
from django.contrib.auth.models import AbstractUser
from django.conf import settings

jwt_settings = settings.SIMPLE_JWT


class JWTProvider:

    @staticmethod
    def get_tokens_for_user(user: AbstractUser):
        if not user:
            raise ValueError("User is required to generate tokens.")

        try:
            refresh = RefreshToken.for_user(user)
            return {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            }
        except TokenError as e:
            logging.error(
                f"Token error while generating tokens for user {user.username}: {e}"
            )
            raise InvalidToken("Could not generate tokens for the user.")

    @staticmethod
    def set_cookies_for_user(
        response: HttpResponse, access_token: str, refresh_token: str
    ) -> HttpResponse:

        if not access_token or not refresh_token:
            raise ValueError(
                "Access and refresh tokens are required in the response data to set cookies."
            )

        response.set_cookie(
            key=jwt_settings.get("AUTH_COOKIE", "access_token"),
            value=access_token,
            max_age=jwt_settings.get("ACCESS_TOKEN_LIFETIME"),
            secure=jwt_settings.get("AUTH_COOKIE_SECURE", False),
            httponly=jwt_settings.get("AUTH_COOKIE_HTTP_ONLY", True),
            samesite=jwt_settings.get("AUTH_COOKIE_SAMESITE", "Lax"),
        )

        response.set_cookie(
            key=jwt_settings.get("AUTH_COOKIE_REFRESH", "refresh_token"),
            value=refresh_token,
            max_age=jwt_settings.get("REFRESH_TOKEN_LIFETIME"),
            secure=jwt_settings.get("AUTH_COOKIE_SECURE", False),
            httponly=jwt_settings.get("AUTH_COOKIE_HTTP_ONLY", True),
            samesite=jwt_settings.get("AUTH_COOKIE_SAMESITE", "Lax"),
        )

        return response

    @staticmethod
    def delete_cookies_for_user(response: HttpResponse) -> HttpResponse:

        response.delete_cookie(
            key=jwt_settings.get("AUTH_COOKIE", "access_token"),
        )

        response.delete_cookie(
            key=jwt_settings.get("AUTH_COOKIE_REFRESH", "refresh_token")
        )
        return response
