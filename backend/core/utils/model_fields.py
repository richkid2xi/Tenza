
import json
import os
from decouple import config

from django.db import models
from django.core.exceptions import ImproperlyConfigured

from .crypto import Crypto

crypto = Crypto()


class EncryptedTextField(models.JSONField):
    def pre_save(self, model_instance, add):
        # We look for a plaintext value stored on the instance
        plaintext = getattr(model_instance, f"_{self.attname}_plaintext", None)
        
        # If no new plaintext was set, just save what's already in the field (the envelope)
        if plaintext is None:
            return super().pre_save(model_instance, add)

        # Get context (Note: we'll define these helpers on the model or keep them here)
        data_key_raw = model_instance.get_decrypted_data_key() #type:ignore
        aad = getattr(model_instance, "aad", None)

        envelope = crypto.encrypt_envelope(
            data=plaintext,
            data_key=data_key_raw,
            associated_data=aad,
        )
        
        # Update the field value to the new envelope
        setattr(model_instance, self.attname, envelope)
        return envelope
    
class EncryptedBaseModel(models.Model):

    class Meta:
        abstract = True

    @classmethod
    def from_db(cls, db, field_names, values):
        # 1. Standard Django hydration
        instance = super().from_db(db, field_names, values)
        
        # 2. Decrypt all EncryptedTextFields on this model
        for field in cls._meta.fields:
            if isinstance(field, EncryptedTextField):
                instance._decrypt_field(field.name)
        
        return instance

    def get_decrypted_data_key(self):
        # HANDLE MYSQL STABILITY HERE
        enc = self.data_key #type:ignore
        if isinstance(enc, (memoryview, bytes)):
            enc = bytes(enc).decode('utf-8')
        
        # This will be stable because it's called after from_db hydration
        return crypto.decrypt_data_key(str(enc))

    def _decrypt_field(self, field_name):
        envelope = getattr(self, field_name)
        if not envelope or not isinstance(envelope, dict):
            return

        try:
            raw_key = self.get_decrypted_data_key()
            aad = getattr(self, "aad", None)
            
            decrypted = crypto.decrypt_envelope(
                envelope=envelope,
                data_key=raw_key,
                associated_data=aad
            )
            
            if isinstance(decrypted, (bytes, bytearray)):
                decrypted = decrypted.decode("utf-8")

            # Store the decrypted string back in the field
            # and keep a copy to check for changes in pre_save
            setattr(self, field_name, decrypted)
            setattr(self, f"_{field_name}_plaintext", decrypted)
            
        except Exception as e:
            print(f"Decryption failed for {field_name}: {e}")

    def __setattr__(self, name, value):
        # If the user sets the field, we track it as the new plaintext
        if hasattr(self, '_meta'):
            for field in self._meta.fields:
                if field.name == name and isinstance(field, EncryptedTextField):
                    setattr(self, f"_{name}_plaintext", value)
        super().__setattr__(name, value)


class EncryptionMixin:

    """
    Mixin to add context-aware decryption to any model.
    Works perfectly with AbstractUser.
    """
    
    def get_decrypted_data_key(self):

        enc = self.data_key #type:ignore
        # Force conversion to string to fix the "random memory address" bug
        if isinstance(enc, (memoryview, bytes)):
            enc = bytes(enc).decode('utf-8')
        #print(enc)
        return crypto.decrypt_data_key(str(enc))

    def _decrypt_field(self, field_name):

        envelope = getattr(self, field_name)
        #print(f"DEBUG: Attempting decryption for {field_name}. Data type: {type(envelope)}")

        if not envelope or not isinstance(envelope, dict):
            #print(f"DEBUG: Skipping {field_name} - Not a dict or is empty.")
            return

        try:
            raw_key = self.get_decrypted_data_key()
            aad = getattr(self, "aad", None)
            
            # This is where we see if the crypto actually works
            from .crypto import Crypto
            decrypted = Crypto().decrypt_envelope(envelope, raw_key, aad)
            
            if isinstance(decrypted, (bytes, bytearray)):
                decrypted = decrypted.decode("utf-8")

            setattr(self, field_name, decrypted)
            setattr(self, f"_{field_name}_plaintext", decrypted)
            #print(f"DEBUG: Successfully decrypted {field_name}")
        except Exception as e:
            pass


    @classmethod
    def from_db(cls, db, field_names, values):
        instance = super().from_db(db, field_names, values) #type:ignore
        
        # Look for EncryptedTextFields and decrypt them
        for field in cls._meta.fields: #type:ignore
            if isinstance(field, EncryptedTextField):
                instance._decrypt_field(field.name)
        return instance
