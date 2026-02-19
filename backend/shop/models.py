import uuid
from django.db import models, transaction

from core.utils.model_fields import EncryptionMixin, EncryptedTextField
from core.utils.crypto import Crypto
from core.utils.key import generate_data_key

c = Crypto()

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    
    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        """indexes = [
            models.Index(fields=['slug']),
        ]"""

class Product(models.Model):

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4,
        null=False
    )

    data_key = models.TextField(editable=False)
    aad = models.TextField(editable=False)

    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE)
    name = EncryptedTextField()
    description = EncryptedTextField()
    price_cash = EncryptedTextField()
    image_url = EncryptedTextField()
    is_active = models.BooleanField(default=True) # type: ignore
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        """indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['category']),
            models.Index(fields=['is_active']),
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
    
class ProductVariant(models.Model):

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4,
        null=False
    )

    data_key = models.TextField(editable=False)
    aad = models.TextField(editable=False)

    product = models.ForeignKey(Product, related_name='variants', on_delete=models.CASCADE)
    size = models.CharField(max_length=50, help_text="e.g. 8.25 or Large")
    stock = EncryptedTextField()

    class Meta:
        verbose_name = 'Product Variant'
        verbose_name_plural = 'Product Variants'
        """indexes = [
            models.Index(fields=['product']),
            models.Index(fields=['size']),
            models.Index(fields=['stock']),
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


class Reservation(models.Model):
    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4,
        null=False
    )

    data_key = models.TextField(editable=False)
    aad = models.TextField(editable=False)  

    STATUS_CHOICES = [
        ('PENDING', 'Pending Pickup'),
        ('COMPLETED', 'Paid & Picked Up'),
        ('CANCELLED', 'Cancelled'),
    ]   

    customer_name = EncryptedTextField()
    customer_contact = EncryptedTextField() # Phone or IG handle
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    total_price = EncryptedTextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Reservation'
        verbose_name_plural = 'Reservations'
        """indexes = [
            models.Index(fields=['customer_name']),
            models.Index(fields=['customer_contact']),
            models.Index(fields=['status']),
        ]"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Track the status when the object is loaded from the DB
        self.__important_fields = ['status']
        for field in self.__important_fields:
            setattr(self, f'__original_{field}', getattr(self, field))

    @transaction.atomic
    def release_stock(self):
        """Returns items in this reservation back to the ProductVariant stock."""
        for item in self.items.all(): # type: ignore
            variant = item.variant
            variant.stock += item.quantity
            variant.save()


    def save(self, *args, **kwargs):
        if not self.data_key:
            raw_data_key = generate_data_key()
            self.data_key = c.encrypt_data_key(raw_data_key)
        
        if not self.aad:
            self.aad = str(self.id)
        
        # Check if status changed to CANCELLED from something else
        if self.id and self.status == 'CANCELLED' and self.__original_status != 'CANCELLED': # type: ignore
            self.release_stock() # type: ignore

        super().save(*args, **kwargs)
    
    
    def __setattr__(self, name, value):
        if hasattr(self, '_meta'): #type:ignore
            for field in self._meta.fields: #type:ignore    
                if field.name == name and isinstance(field, EncryptedTextField):
                    setattr(self, f"_{name}_plaintext", value)
        super().__setattr__(name, value)