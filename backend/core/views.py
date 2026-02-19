
from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView

from django.contrib.auth import authenticate
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import (
    CustomUserCreateSerializer,
    SkaterProfileReadSerializer,
    SkaterProfileCreateSerializer,
    SponsorReadSerializer,
    SponsorCreateSerializer,
)
from .models import SkaterProfile, Sponsor
from .utils.sanitize import validate_request_data

import logging

logger = logging.getLogger(__name__)

class CreateUserView(APIView):
    """
    View for user registration.
    """
    permission_classes = [AllowAny]
    
    def post(self, request):

        try:
            validated_data = validate_request_data(request.data, content_length=500)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = CustomUserCreateSerializer(data=validated_data)
        if serializer.is_valid():
            serializer.save()
            logger.info(f"User created: {serializer.data}")
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        logger.error(f"Validation error: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """
    View for user login with JWT token authentication.
    Sets access and refresh tokens as HTTP-only cookies.
    """
    permission_classes = [AllowAny]
    
    def post(self, request):

        try:
            validated_data = validate_request_data(request.data, content_length=500)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

        username = validated_data.get('username')
        password = validated_data.get('password')

        # Validate required fields
        if not username or not password:
            return Response(
                {'error': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Authenticate user
        user = authenticate(username=username, password=password)
        user.last_login = timezone.now() #type:ignore
        user.save(update_fields=['last_login']) #type:ignore

        if user is None:
            logger.error(f"Invalid credentials for user: {username}")
            return Response(
                {'error': 'Invalid credentials.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_active:
            logger.error(f"User account is disabled: {username}")
            return Response(
                {'error': 'User account is disabled.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)
        
        # Get JWT cookie settings from Django settings
        jwt_settings = settings.SIMPLE_JWT
        
        # Prepare response data
        response_data = {
            'message': 'Login successful',
            'user': {
                'id': str(user.id),
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
            }
        }
        
        # Create response
        response = Response(response_data, status=status.HTTP_200_OK)
        
        # Set access token cookie
        response.set_cookie(
            key=jwt_settings.get('AUTH_COOKIE', 'access_token'),
            value=access_token,
            max_age=int(jwt_settings.get('ACCESS_TOKEN_LIFETIME').total_seconds()),
            secure=jwt_settings.get('AUTH_COOKIE_SECURE', False),
            httponly=jwt_settings.get('AUTH_COOKIE_HTTP_ONLY', True),
            samesite=jwt_settings.get('AUTH_COOKIE_SAMESITE', 'Lax'),
        )
        
        # Set refresh token cookie
        response.set_cookie(
            key=jwt_settings.get('AUTH_COOKIE_REFRESH', 'refresh_token'),
            value=refresh_token,
            max_age=int(jwt_settings.get('REFRESH_TOKEN_LIFETIME').total_seconds()),
            secure=jwt_settings.get('AUTH_COOKIE_SECURE', False),
            httponly=jwt_settings.get('AUTH_COOKIE_HTTP_ONLY', True),
            samesite=jwt_settings.get('AUTH_COOKIE_SAMESITE', 'Lax'),
        )
        
        return response


class LogoutView(APIView):
    """
    View for user logout.
    Clears JWT cookies.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        jwt_settings = settings.SIMPLE_JWT
        
        response = Response(
            {'message': 'Logout successful'},
            status=status.HTTP_200_OK
        )
        
        # Clear access token cookie
        response.delete_cookie(
            key=jwt_settings.get('AUTH_COOKIE', 'access_token'),
            samesite=jwt_settings.get('AUTH_COOKIE_SAMESITE', 'Lax'),
        )
        
        # Clear refresh token cookie
        response.delete_cookie(
            key=jwt_settings.get('AUTH_COOKIE_REFRESH', 'refresh_token'),
            samesite=jwt_settings.get('AUTH_COOKIE_SAMESITE', 'Lax'),
        )
        
        return response


# ============== SkaterProfile CRUD Views ==============


class SkaterProfileListView(APIView):
    """
    List all skater profiles or create a new one.
    GET: Returns list of all skater profiles
    POST: Creates a new skater profile
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """List all skater profiles."""
        profiles = SkaterProfile.objects.all()  # type: ignore
        serializer = SkaterProfileReadSerializer(profiles, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        """Create a new skater profile."""
        try:
            validated_data = validate_request_data(request.data, content_length=5000)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = SkaterProfileCreateSerializer(data=validated_data)
        if serializer.is_valid():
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
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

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
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

        profile = get_object_or_404(SkaterProfile, pk=pk)
        serializer = SkaterProfileCreateSerializer(profile, data=validated_data, partial=True)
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
            {'message': 'Skater profile deleted successfully'},
            status=status.HTTP_204_NO_CONTENT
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
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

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
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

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
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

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
            {'message': 'Sponsor deleted successfully'},
            status=status.HTTP_204_NO_CONTENT
        )