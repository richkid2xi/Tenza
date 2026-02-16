
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

import os
import base64

from django.contrib.auth import get_user_model

"""
This script generates a 4096-bit RSA key pair and outputs the private and public keys in PEM format.
"""

"""key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=4096
)

private_key = key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.TraditionalOpenSSL,
    encryption_algorithm=serialization.NoEncryption()
)

public_key = key.public_key().public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

print(private_key.decode())
print(public_key.decode())"""


def generate_enc_key() -> str:
    """
    Generates a 32-byte (256-bit) key and returns it as a URL-safe Base64 string.
    """
    key_bytes = os.urandom(32)
    return base64.urlsafe_b64encode(key_bytes).decode('utf-8')

def generate_data_key() -> bytes:
        """Generate a random 256-bit data key."""

        return os.urandom(32)


key = generate_enc_key()
print(key)



# --- Diagnostic / standalone test only; do not run at import time ---
if __name__ == "__main__":
    # If you want to run Django ORM here, initialize Django first:
    import django
    django.setup()

    from django.contrib.auth import get_user_model
    User = get_user_model()

    def check(user_id="019c1d3c-2bb8-7e97-b132-791b5ce6db59"):
        from .crypto import Crypto
        u = User.objects.get(id=user_id)
        enc = u.data_key #type:ignore
        c = Crypto()
        raw1 = c.decrypt_data_key(enc)
        raw2 = c.decrypt_data_key(enc)
        return raw1 == raw2, raw1, raw2

    # example: prints nothing on normal import; only runs
    print(generate_enc_key())
    print(check())