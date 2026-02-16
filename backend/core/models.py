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
    phone_number = EncryptedTextField()
    first_name = EncryptedTextField()
    middle_name = EncryptedTextField()
    last_name = EncryptedTextField()

    address = EncryptedTextField()
    city = EncryptedTextField()
    state = EncryptedTextField()
    zip_code = EncryptedTextField()
    country = EncryptedTextField()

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
