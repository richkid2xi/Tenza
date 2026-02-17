
from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from django.contrib.auth import authenticate
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import CustomUserCreateSerializer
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
            return Response(serializer.data, status=status.HTTP_201_CREATED)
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