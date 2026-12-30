"""Whether a manifest is the one its signer made.

Whoever reads a release carries a public key and accepts a manifest only when `manifest.json.sig` is a valid
signature of the manifest's bytes exactly as downloaded.

Formats that the common libraries read without help, `java.security` among them:
  signature   ECDSA over P-256 with SHA-256, in DER, written as one line of Base64
  public key  SubjectPublicKeyInfo in PEM
  key id      SHA-256 of the public key's DER

This module only checks. It is published with the data, for anyone to check a release with, and holds no way
to sign: it imports nothing of the pipeline.
"""

from __future__ import annotations

import base64
import binascii
import hashlib

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

ALGORITHM = "ECDSA-P256-SHA256"
ENCODING = "base64-der"


class SigningError(RuntimeError):
    pass


def public_key(pem: bytes) -> ec.EllipticCurvePublicKey:
    try:
        key = serialization.load_pem_public_key(pem)
    except ValueError as error:
        raise SigningError("the public key cannot be read") from error
    if not isinstance(key, ec.EllipticCurvePublicKey) or not isinstance(key.curve, ec.SECP256R1):
        raise SigningError("the public key is not a P-256 key")
    return key


def key_id(public: bytes) -> str:
    der = public_key(public).public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    return hashlib.sha256(der).hexdigest()


def verify(document: bytes, signature_file: bytes, public: bytes) -> None:
    """Raises unless the signature file holds a signature of exactly these bytes by the key's owner."""
    try:
        signature = base64.b64decode(signature_file.strip(), validate=True)
    except binascii.Error as error:
        raise SigningError("the signature is not Base64") from error
    try:
        public_key(public).verify(signature, document, ec.ECDSA(hashes.SHA256()))
    except InvalidSignature as error:
        raise SigningError("the signature does not match the document") from error
