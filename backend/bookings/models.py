
from django.db import models
from core.utils.model_fields import EncryptedTextField, EncryptionMixin
from core.utils.key import generate_data_key
from core.utils.crypto import Crypto

import uuid

c = Crypto()


class Service(EncryptionMixin, models.Model):

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4,
        null=False
    )

    data_key = models.TextField(editable=False)
    aad = models.TextField(editable=False)

    title = models.CharField(max_length=100) # e.g., "Flatground Basics"
    price_cash = EncryptedTextField()
    duration_minutes = EncryptedTextField()
    description = EncryptedTextField()
    is_active = models.BooleanField(default=True) # type: ignore 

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


    def __str__(self):
        return f"{self.title} (${self.price_cash})"


class TimeSlot(EncryptionMixin, models.Model):

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4,
        null=False
    )

    data_key = models.TextField(editable=False)
    aad = models.TextField(editable=False)

    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    location = EncryptedTextField(default="Local Park")
    is_reserved = models.BooleanField(default=False) # type: ignore 

    class Meta:
        ordering = ['start_time']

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

    def __str__(self):
        return f"{self.start_time.strftime('%Y-%m-%d %H:%M')}" # type: ignore


class Booking(EncryptionMixin, models.Model):

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4,
        null=False
    )

    data_key = models.TextField(editable=False)
    aad = models.TextField(editable=False)

    STATUS_CHOICES = [
        ('PENDING', 'Pending Approval'),
        ('CONFIRMED', 'Confirmed'),
        ('COMPLETED', 'Completed (Paid)'),
        ('CANCELLED', 'Cancelled'),
    ] 

    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    slot = models.OneToOneField(TimeSlot, on_delete=models.CASCADE, related_name='booking')
    
    # Customer Details
    customer_name = EncryptedTextField()
    customer_phone = EncryptedTextField()
    customer_email = EncryptedTextField()
    
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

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

    def __str__(self):
        return f"{self.status}"