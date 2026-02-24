from django.db import models
from django.contrib.auth.models import AbstractUser

import uuid

from .utils.model_fields import EncryptionMixin
from .utils.model_fields import EncryptedTextField
from .utils.crypto import Crypto
from .utils.key import generate_data_key

c = Crypto()


class CustomUser(EncryptionMixin, AbstractUser):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        editable=False,
        null=False,
        blank=False
    )

    data_key = models.TextField(editable=False)
    aad = models.TextField(editable=False)

    email = EncryptedTextField()
    email_hash = models.CharField(max_length=64, editable=False)
    phone_number = EncryptedTextField()
    first_name = EncryptedTextField()
    middle_name = EncryptedTextField(null=True, blank=True)
    last_name = EncryptedTextField()

    address = EncryptedTextField(null=True, blank=True)
    city = EncryptedTextField(null=True, blank=True)
    state = EncryptedTextField(null=True, blank=True)
    zip_code = EncryptedTextField(null=True, blank=True)
    country = EncryptedTextField(null=True, blank=True)

    class Meta:
        
        ordering = ['-date_joined']
        verbose_name = 'User'
        verbose_name_plural = 'Users'

        """indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['phone_number']),
        ]"""


    def save(self, *args, **kwargs):

        if not self.data_key:
            raw_data_key = generate_data_key()
            self.data_key = c.encrypt_data_key(raw_data_key)
        
        if not self.aad:
            self.aad = str(self.id)

        super().save(*args, **kwargs)
    

    def __setattr__(self, name, value):
        if hasattr(self, '_meta'): #type:ignore
            for field in self._meta.fields: #type:ignore    
                if field.name == name and isinstance(field, EncryptedTextField):
                    setattr(self, f"_{name}_plaintext", value)
        super().__setattr__(name, value)


class SkaterProfile(EncryptionMixin, models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        editable=False,
        null=False,
        blank=False
    )

    data_key = models.TextField(editable=False)
    aad = models.TextField(editable=False)

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='skator_profile',
        null=True
    )

    name = EncryptedTextField()
    tagline = models.CharField(max_length=255)
    bio = models.TextField()
    profile_image_url = EncryptedTextField()
    instagram_handle = models.CharField(max_length=50, blank=True)
    
    # Hero Video (YouTube/Vimeo ID or Direct Link)
    featured_video_url = models.URLField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Skater Profile"
        ordering = ['-created_at']
        """indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['profile_image_url']),
        ]"""
    
    def save(self, *args, **kwargs):

        if not self.data_key:
            raw_data_key = generate_data_key()
            self.data_key = c.encrypt_data_key(raw_data_key)
        
        if not self.aad:
            self.aad = str(self.id)

        super().save(*args, **kwargs)
    

    def __setattr__(self, name, value):
        if hasattr(self, '_meta'): #type:ignore
            for field in self._meta.fields: #type:ignore    
                if field.name == name and isinstance(field, EncryptedTextField):
                    setattr(self, f"_{name}_plaintext", value)
        super().__setattr__(name, value)


class Sponsor(EncryptionMixin, models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        editable=False,
        null=False,
        blank=False
    )

    data_key = models.TextField(editable=False)
    aad = models.TextField(editable=False)

    name = models.CharField(max_length=100)
    logo_url = EncryptedTextField()
    website_url = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0) #type:ignore For manual sorting

    class Meta:
        ordering = ['order']
    

    def save(self, *args, **kwargs):

        if not self.data_key:
            raw_data_key = generate_data_key()
            self.data_key = c.encrypt_data_key(raw_data_key)
        
        if not self.aad:
            self.aad = str(self.id)

        super().save(*args, **kwargs)
    

    def __setattr__(self, name, value):
        if hasattr(self, '_meta'): #type:ignore
            for field in self._meta.fields: #type:ignore    
                if field.name == name and isinstance(field, EncryptedTextField):
                    setattr(self, f"_{name}_plaintext", value)
        super().__setattr__(name, value)