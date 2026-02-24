from rest_framework import serializers

from django.db import IntegrityError
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import get_user_model
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError as DjangoValidationError
import re

from .utils.crypto import Crypto
from .models import SkaterProfile, Sponsor

c = Crypto()

CustomUser = get_user_model()


class CustomUserCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating CustomUser instances with validation.
    Uses create_user method for proper user creation.
    """
    
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        validators=[validate_password]
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )
    email = serializers.CharField(required=True)
    
    class Meta:
        model = CustomUser
        fields = [
            'id',
            'username',
            'password',
            'password_confirm',
            'email',
            'phone_number',
            'first_name',
            'middle_name',
            'last_name',
            'address',
            'city',
            'state',
            'zip_code',
            'country',
        ]
        read_only_fields = ['id']
        extra_kwargs = {
            'username': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
            'middle_name': {'required': False},
            'phone_number': {'required': True},
            'address': {'required': False},
            'city': {'required': False},
            'state': {'required': False},
            'zip_code': {'required': False},
            'country': {'required': False},
        }
    
    def validate_username(self, value):
        """
        Validate username is unique and meets requirements.
        """
        if not value:
            raise serializers.ValidationError("Username is required.")
        
        if len(value) < 3:
            raise serializers.ValidationError("Username must be at least 3 characters long.")
        
        if len(value) > 30:
            raise serializers.ValidationError("Username must be 30 characters or fewer.")
        
        # Check if username already exists
        if CustomUser.objects.filter(username=value).exists():
            raise serializers.ValidationError("A user with this username already exists.")
        
        return value
    
    def validate_email(self, value):
        """
        Validate email format and uniqueness.
        """
        if not value:
            raise serializers.ValidationError("Email is required.")
        
        # Validate email format
        email_validator = EmailValidator()
        try:
            email_validator(value)
        except DjangoValidationError:
            raise serializers.ValidationError("Enter a valid email address.")
        
        # Check if email already exists (case-insensitive)
        if CustomUser.objects.filter(email_hash=c.hash_data(value)).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        
        return value.lower()
    
    def validate_phone_number(self, value):
        """
        Validate phone number format if provided.
        """
        if value:
            # Remove common separators
            cleaned = re.sub(r'[\s\-\(\)]', '', value)
            
            # Check if it contains only digits and optional + prefix
            if not re.match(r'^\+?\d{10,15}$', cleaned):
                raise serializers.ValidationError(
                    "Phone number must contain 10-15 digits and can start with +."
                )
        
        return value
    
    def validate_zip_code(self, value):
        """
        Validate zip code format if provided.
        """
        if value:
            # Accept various zip code formats (US, international)
            if not re.match(r'^[\d\s\-A-Za-z]{3,10}$', value):
                raise serializers.ValidationError("Enter a valid zip code.")
        
        return value
    
    def validate(self, attrs):
        """
        Validate password confirmation matches.
        """
        password = attrs.get('password')
        password_confirm = attrs.pop('password_confirm', None)
        
        if password != password_confirm:
            raise serializers.ValidationError({
                'password_confirm': "Password fields didn't match."
            })
        
        return attrs
    
    def create(self, validated_data):
        """
        Create and return a new CustomUser instance using create_user method.
        This ensures proper password hashing and user creation.
        """
        # Extract password from validated data
        password = validated_data.pop('password')
        
        # Extract required fields for create_user
        username = validated_data.pop('username')
        email = validated_data.pop('email', '')
        
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            email_hash=c.hash_data(email),
            password=password,
            **validated_data
        )
        
        return user


class CustomUserReadSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for returning decrypted CustomUser data.
    """

    class Meta:
        model = CustomUser
        fields = [
            "id",
            "username",
            "email",
            "phone_number",
            "first_name",
            "middle_name",
            "last_name",
            "address",
            "city",
            "state",
            "zip_code",
            "country",
            "date_joined",
        ]
        read_only_fields = fields


# ============== SkaterProfile Serializers ==============


class SkaterProfileReadSerializer(serializers.ModelSerializer):
    """GET serializer for SkaterProfile (list/retrieve)."""
    user_id = serializers.UUIDField(source='user.id', read_only=True)

    class Meta:
        model = SkaterProfile
        fields = [
            'id',
            'user_id',
            'name',
            'tagline',
            'bio',
            'profile_image_url',
            'instagram_handle',
            'featured_video_url',
        ]
        read_only_fields = fields


class SkaterProfileCreateSerializer(serializers.ModelSerializer):
    """POST serializer for creating/updating SkaterProfile with validation."""
    user = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = SkaterProfile
        fields = [
            'id',
            'user',
            'name',
            'tagline',
            'bio',
            'profile_image_url',
            'instagram_handle',
            'featured_video_url',
        ]
        read_only_fields = ['id']
        extra_kwargs = {
            'name': {'required': True},
            'tagline': {'required': True, 'max_length': 255},
            'bio': {'required': True, 'max_length': 500},
            'profile_image_url': {'required': False},
            'instagram_handle': {'required': False, 'max_length': 50},
            'featured_video_url': {'required': False, 'max_length': 5000},
        }

    def validate_tagline(self, value):
        if value and len(value) > 255:
            raise serializers.ValidationError("Tagline must be 255 characters or fewer.")
        return value

    def validate_instagram_handle(self, value):
        if value:
            # Strip @ if present for consistency
            value = value.lstrip('@')
            if len(value) > 50:
                raise serializers.ValidationError("Instagram handle must be 50 characters or fewer.")
        return value or ''

    def validate_featured_video_url(self, value):
        if value and not value.startswith(('http://', 'https://')):
            raise serializers.ValidationError("Enter a valid URL.")
        return value or ''
    
    def save(self, **kwargs):
        """
        Save the SkaterProfile instance, check for duplicates
        """
        
        try:
            return super().save(**self.validated_data)
        except IntegrityError as e:
            raise serializers.ValidationError("This profile already exists.")
        except DjangoValidationError as e:
            raise serializers.ValidationError(e)
        except Exception as e:
            raise serializers.ValidationError(e)


# ============== Sponsor Serializers ==============


class SponsorReadSerializer(serializers.ModelSerializer):
    """GET serializer for Sponsor (list/retrieve)."""

    class Meta:
        model = Sponsor
        fields = [
            'id',
            'name',
            'logo_url',
            'website_url',
            'order',
        ]
        read_only_fields = fields


class SponsorCreateSerializer(serializers.ModelSerializer):
    """POST serializer for creating/updating Sponsor with validation."""

    class Meta:
        model = Sponsor
        fields = [
            'id',
            'name',
            'logo_url',
            'website_url',
            'order',
        ]
        read_only_fields = ['id']
        extra_kwargs = {
            'name': {'required': True, 'max_length': 100},
            'logo_url': {'required': True},
            'website_url': {'required': False, 'allow_blank': True},
            'order': {'required': False, 'default': 0},
        }

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Name is required.")
        if len(value) > 100:
            raise serializers.ValidationError("Name must be 100 characters or fewer.")
        return value.strip()

    def validate_website_url(self, value):
        if value and not value.startswith(('http://', 'https://')):
            raise serializers.ValidationError("Enter a valid URL.")
        return value or ''

    def validate_order(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError("Order must be 0 or greater.")
        return value or 0
