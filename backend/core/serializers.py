from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import get_user_model
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError as DjangoValidationError
import re

from .utils.crypto import Crypto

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
