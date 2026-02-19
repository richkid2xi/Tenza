
from django.db import models
from core.utils.model_fields import EncryptedTextField, EncryptionMixin

import uuid

class Bookings(EncryptionMixin, models.Model):

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4,
        null=False
    )

    type = EncryptedTextField()
    date = models.DateField(auto_now_add=True)
     