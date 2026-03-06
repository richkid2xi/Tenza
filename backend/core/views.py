from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.exceptions import TokenError

from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404

from .services.auth.create_user_service import CreateUserService
from .services.auth.login_user_service import LoginUserService
from .providers.jwt_provider import JWTProvider


from .serializers import (
    CustomUserCreateSerializer,
    CustomUserReadSerializer,
    SkaterProfileReadSerializer,
    SkaterProfileCreateSerializer,
    SponsorReadSerializer,
    SponsorCreateSerializer,
)
from .models import SkaterProfile, Sponsor
from .utils.sanitize import validate_request_data
from .utils.model_fields import EncryptedTextField

import logging

logger = logging.getLogger(__name__)
CustomUser = get_user_model()


class CreateUserView(APIView):
    """
    View for user registration.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]

    def post(self, request):

        try:
            validated_data = validate_request_data(request.data, content_length=255)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            raise ValidationError(f"{e}")

        serializer = CustomUserCreateSerializer(data=validated_data)
        if serializer.is_valid(raise_exception=True):
            user = CreateUserService.create_user(
                username=serializer.validated_data["username"],  # type: ignore
                email=serializer.validated_data["email"],  # type: ignore
                password=serializer.validated_data["password"],  # type: ignore
                phone_number=serializer.validated_data["phone_number"],  # type: ignore
                first_name=serializer.validated_data["first_name"],  # type: ignore
                last_name=serializer.validated_data["last_name"],  # type: ignore
                middle_name=serializer.validated_data.get("middle_name"),  # type: ignore
            )
            if user:
                return Response(
                    CustomUserReadSerializer(user).data, status=status.HTTP_201_CREATED
                )
            else:
                raise AuthenticationFailed("User creation failed")


class LoginView(APIView):
    """
    View for user login with JWT token authentication.
    Sets access and refresh tokens as HTTP-only cookies.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]

    def post(self, request):

        try:
            validated_data = validate_request_data(request.data, content_length=50)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            raise ValidationError(f"{e}")

        username = validated_data["username"]
        password = validated_data["password"]

        # Authenticate user
        user = LoginUserService.login_user(
            request, username=username, password=password
        )

        if user is None:
            raise AuthenticationFailed("Invalid Credentials.")

        # Generate JWT tokens
        tokens = JWTProvider.get_tokens_for_user(user)
        access_token = tokens["access"]
        refresh_token = tokens["refresh"]

        db_user = CustomUser.objects.get(id=user.id)  # type: ignore

        for field in db_user._meta.fields:
            if isinstance(field, EncryptedTextField):
                db_user._decrypt_field(field.name)  # type: ignore

        # Prepare response data using serializer (returns decrypted values)
        response_data = {
            "message": "Login successful",
            "user": CustomUserReadSerializer(db_user).data,
        }

        # Create response
        response = Response(response_data, status=status.HTTP_200_OK)

        # Set JWT tokens as HTTP-only cookies
        return JWTProvider.set_cookies_for_user(response, access_token, refresh_token)


class LogoutView(APIView):
    """
    View for user logout.
    Clears JWT cookies.
    """
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]

    def post(self, request):
        response = Response({"message": "Logout successful"}, status=status.HTTP_200_OK)
        return JWTProvider.delete_cookies_for_user(response)


class CookieTokenRefreshView(APIView):
    """
    View for refreshing JWT tokens.
    Sets access token as HTTP-only cookie.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]

    def post(self, request):

        refresh_token = request.COOKIES.get("refresh_token")

        if not refresh_token:
            raise ValidationError("Tokens are required")

        try:
            tokens = JWTProvider.get_tokens_for_user(request.user)
            access_token = tokens["access"]
            refresh_token = tokens["refresh"]
        except TokenError:
            raise AuthenticationFailed("Invalid Credentials")

        response = Response({"detail": "token refreshed"}, status=status.HTTP_200_OK)

        return JWTProvider.set_cookies_for_user(response, access_token, refresh_token)


# ============== SkaterProfile CRUD Views ==============


class SkaterProfilePaginator(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class SkaterProfileListView(APIView):
    """
    List all skater profiles or create a new one.
    GET: Returns list of all skater profiles
    POST: Creates a new skater profile
    """

    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "skater-profile"
    pagination_class = SkaterProfilePaginator

    def get_queryset(self):
        return SkaterProfile.objects.all()

    def get(self, request):
        """List all skater profiles."""
        profiles = self.get_queryset()
        paginator = self.pagination_class()
        paginated_data = paginator.paginate_queryset(profiles, request)
        serializer = SkaterProfileReadSerializer(paginated_data, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        """Create a new skater profile."""
        try:
            validated_data = validate_request_data(request.data, content_length=5000)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        serializer = SkaterProfileCreateSerializer(data=validated_data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            logger.info(f"Skater profile created: {serializer.data}")
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        logger.error(f"Validation error: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SkaterProfileDetailView(APIView):
    """
    Retrieve, update or delete a skater profile instance.
    GET: Retrieve a specific skater profile
    PUT: Update a skater profile (full update)
    PATCH: Partial update a skater profile
    DELETE: Delete a skater profile
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        """Retrieve a specific skater profile."""
        profile = get_object_or_404(SkaterProfile, pk=pk)
        serializer = SkaterProfileReadSerializer(profile)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        """Full update a skater profile."""
        try:
            validated_data = validate_request_data(request.data, content_length=5000)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        profile = get_object_or_404(SkaterProfile, pk=pk)
        serializer = SkaterProfileCreateSerializer(profile, data=validated_data)
        if serializer.is_valid():
            serializer.save()
            logger.info(f"Skater profile updated: {serializer.data}")
            return Response(serializer.data, status=status.HTTP_200_OK)
        logger.error(f"Validation error: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        """Partial update a skater profile."""
        try:
            validated_data = validate_request_data(request.data, content_length=5000)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        profile = get_object_or_404(SkaterProfile, pk=pk)
        serializer = SkaterProfileCreateSerializer(
            profile, data=validated_data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            logger.info(f"Skater profile updated: {serializer.data}")
            return Response(serializer.data, status=status.HTTP_200_OK)
        logger.error(f"Validation error: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        """Delete a skater profile."""
        profile = get_object_or_404(SkaterProfile, pk=pk)
        profile.delete()
        logger.info(f"Skater profile deleted: {profile.id}")
        return Response(
            {"message": "Skater profile deleted successfully"},
            status=status.HTTP_204_NO_CONTENT,
        )


# ============== Sponsor CRUD Views ==============


class SponsorListView(APIView):
    """
    List all sponsors or create a new one.
    GET: Returns list of all sponsors (ordered by 'order' field)
    POST: Creates a new sponsor
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        """List all sponsors."""
        sponsors = Sponsor.objects.all()  # type: ignore
        serializer = SponsorReadSerializer(sponsors, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        """Create a new sponsor."""
        try:
            validated_data = validate_request_data(request.data, content_length=2000)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        serializer = SponsorCreateSerializer(data=validated_data)
        if serializer.is_valid():
            serializer.save()
            logger.info(f"Sponsor created: {serializer.data}")
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        logger.error(f"Validation error: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SponsorDetailView(APIView):
    """
    Retrieve, update or delete a sponsor instance.
    GET: Retrieve a specific sponsor
    PUT: Update a sponsor (full update)
    PATCH: Partial update a sponsor
    DELETE: Delete a sponsor
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        """Retrieve a specific sponsor."""
        sponsor = get_object_or_404(Sponsor, pk=pk)
        serializer = SponsorReadSerializer(sponsor)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        """Full update a sponsor."""
        try:
            validated_data = validate_request_data(request.data, content_length=2000)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        sponsor = get_object_or_404(Sponsor, pk=pk)
        serializer = SponsorCreateSerializer(sponsor, data=validated_data)
        if serializer.is_valid():
            serializer.save()
            logger.info(f"Sponsor updated: {serializer.data}")
            return Response(serializer.data, status=status.HTTP_200_OK)
        logger.error(f"Validation error: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        """Partial update a sponsor."""
        try:
            validated_data = validate_request_data(request.data, content_length=2000)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        sponsor = get_object_or_404(Sponsor, pk=pk)
        serializer = SponsorCreateSerializer(sponsor, data=validated_data, partial=True)
        if serializer.is_valid():
            serializer.save()
            logger.info(f"Sponsor updated: {serializer.data}")
            return Response(serializer.data, status=status.HTTP_200_OK)
        logger.error(f"Validation error: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        """Delete a sponsor."""
        sponsor = get_object_or_404(Sponsor, pk=pk)
        sponsor.delete()
        logger.info(f"Sponsor deleted: {sponsor.id}")
        return Response(
            {"message": "Sponsor deleted successfully"},
            status=status.HTTP_204_NO_CONTENT,
        )
