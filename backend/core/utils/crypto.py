from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag, AlreadyFinalized, AlreadyUpdated

import base64
import hashlib
import json
import os
from decouple import config
from django.conf import settings

from typing import Any, Dict


class Crypto:

    ENVELOPE_VERSION = 1
    NONCE_SIZE = 12  # 96-bit

    def __init__(self) -> None:

        # Load key from settings (which loads from .env)
        try:
            self.master_key = base64.urlsafe_b64decode(settings.ENC_KEY)
            if len(self.master_key) != 32:
                raise ValueError("Invalid key. key must be exactly 32 bytes (256 bits)")

        except Exception as e:
            raise ValueError("Invalid key", str(e))

        self.master_aesgcm = AESGCM(self.master_key)

    def encrypt_data_key(self, data_key: bytes) -> str:
        """Encrypt data key using master key (envelope step 1)."""

        nonce = os.urandom(self.NONCE_SIZE)
        ct = self.master_aesgcm.encrypt(nonce, data_key, None)
        return base64.urlsafe_b64encode(nonce + ct).decode()

    def decrypt_data_key(self, encrypted_data_key: str) -> bytes:
        """Decrypt data key using master key"""

        raw = base64.urlsafe_b64decode(encrypted_data_key)
        nonce, ct = raw[: self.NONCE_SIZE], raw[self.NONCE_SIZE :]
        return self.master_aesgcm.decrypt(nonce, ct, None)

    # Field-level encryption (envelope step 2)

    def encrypt_envelope(
        self,
        data: Any,
        data_key: bytes,
        associated_data: str | None = None,
    ) -> Dict[str, Any]:

        if data is None:
            return None  # type: ignore

        payload = data if isinstance(data, str) else json.dumps(data)
        payload_bytes = payload.encode("utf-8")
        aad = associated_data.encode("utf-8") if associated_data else None

        nonce = os.urandom(self.NONCE_SIZE)
        aesgcm = AESGCM(data_key)

        ct = aesgcm.encrypt(nonce, payload_bytes, aad)

        return {
            "v": self.ENVELOPE_VERSION,
            "alg": "AES-256-GCM",
            "nonce": base64.urlsafe_b64encode(nonce).decode(),
            "ct": base64.urlsafe_b64encode(ct).decode(),
        }

    def decrypt_envelope(
        self,
        envelope: Dict[str, Any],
        data_key: bytes,
        associated_data: str | None = None,
    ) -> Any:

        if envelope is None:
            return None

        if not isinstance(envelope, dict):
            raise ValueError("Invalid envelope format")

        if envelope.get("v") != self.ENVELOPE_VERSION:
            raise ValueError("Unsupported envelope version")

        try:
            nonce = base64.urlsafe_b64decode(envelope["nonce"])
            ct = base64.urlsafe_b64decode(envelope["ct"])

        except Exception:
            raise ValueError("Corrupted envelope encoding")

        aad = associated_data.encode("utf-8") if associated_data else None
        aesgcm = AESGCM(data_key)

        plaintext = aesgcm.decrypt(nonce, ct, aad)
        decoded = plaintext.decode("utf-8")

        try:
            return json.loads(decoded)
        except json.JSONDecodeError:
            return decoded

    def encrypt(self, data, associated_data: str) -> Any:

        if data is None:
            return None

        # 1. Serialize Data (Handle JSON or Strings)
        payload = data if isinstance(data, str) else json.dumps(data)
        payload_bytes = payload.encode(errors="strict")
        aad_bytes = associated_data.encode(errors="strict") if associated_data else b""

        # 2. Generate a Unique 96-bit (12-byte) Nonce
        nonce = os.urandom(12)
        try:
            assert len(nonce) == 12
            # 3. Encrypt
            cyphertext = self.aesgcm.encrypt(nonce, payload_bytes, aad_bytes)  # type: ignore

            combined = nonce + cyphertext
            final = base64.urlsafe_b64encode(combined).decode(errors="strict")
        except InvalidTag as i:
            print("Encryption failed: Invalid authentication tag.", i)
            return None
        except AssertionError as a:
            print("Encryption failed: Nonce length assertion failed.", a)
            return None
        except AlreadyUpdated as a:
            print("Encryption failed: Cipher already updated.", a)
            return None
        except Exception as e:
            print("Encryption failed:", str(e))
            return None

        return final

    def decrypt(self, encrypted_string, associated_data):

        # Decrypts Base64 string back to original data

        if not encrypted_string:
            return None

        try:

            # 1. Decode from DB format
            decoded = base64.urlsafe_b64decode(encrypted_string)

            # 2. Extract Nonce (First 12 bytes)
            nonce = decoded[:12]

            # 3. Extract actual Ciphertext + Tag (The rest)
            cypher_text = decoded[12:]

            # 4. Decrypt
            associated_data = (
                str(associated_data).encode(errors="strict") if associated_data else b""
            )
            cypher_text = (
                (cypher_text).encode(errors="strict")
                if isinstance(cypher_text, str)
                else cypher_text
            )

            decrypted_data = self.aesgcm.decrypt(nonce, cypher_text, associated_data)

            # 5. Deserialize
            decoded_str = decrypted_data.decode("utf-8")

            try:
                return json.loads(decoded_str)
            except json.JSONDecodeError:
                return decoded_str

        except InvalidTag as i:
            print("Decryption failed: Invalid authentication tag.", i)
            return None
        except AlreadyFinalized as a:
            print("Decryption failed: Cipher already finalized.", a)
            return None
        except Exception as e:
            # implies either data corruption or a tampering attempt.
            print("Decryption failed:", str(e))
            return None

    def hash_data(self, data: str) -> str:

        if data is None:
            return None

        peppered_data = f"{data}{settings.SECRET_PEPPER}"

        # Normalize and Hash
        normalized_data = peppered_data.lower().strip()

        encoded_data = normalized_data.encode()

        hashed_data = hashlib.sha256(encoded_data).hexdigest()

        return hashed_data
