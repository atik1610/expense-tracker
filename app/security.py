"""Password hashing and standards-compatible HS256 JWT helpers.

Only Python's standard library is used for security primitives, keeping local
setup small while still using salted scrypt password hashes and signed JWTs.
"""

import base64
import hashlib
import hmac
import json
import secrets
import time

from app.config import ACCESS_TOKEN_EXPIRE_MINUTES, ALGORITHM, SECRET_KEY


class TokenError(Exception):
    """Raised when a JWT is malformed, expired, or has an invalid signature."""


def _b64url_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _b64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


def hash_password(password: str) -> str:
    """Return a salted scrypt hash; the original password is never stored."""
    salt = secrets.token_bytes(16)
    n, r, p = 2**14, 8, 1
    derived_key = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=32)
    return "scrypt${}${}${}${}${}".format(
        n, r, p, _b64url_encode(salt), _b64url_encode(derived_key)
    )


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        algorithm, n, r, p, salt_text, expected_text = hashed_password.split("$", 5)
        if algorithm != "scrypt":
            return False
        actual = hashlib.scrypt(
            plain_password.encode("utf-8"),
            salt=_b64url_decode(salt_text),
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(_b64url_decode(expected_text)),
        )
        return hmac.compare_digest(actual, _b64url_decode(expected_text))
    except (ValueError, TypeError):
        return False


def create_access_token(subject: str) -> str:
    if ALGORITHM != "HS256":
        raise RuntimeError("This project currently supports HS256 JWT only")
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": subject,
        "exp": int(time.time()) + ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }
    signing_input = (
        _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
        + "."
        + _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    )
    signature = hmac.new(SECRET_KEY.encode("utf-8"), signing_input.encode("ascii"), hashlib.sha256).digest()
    return signing_input + "." + _b64url_encode(signature)


def decode_access_token(token: str) -> dict:
    try:
        header_part, payload_part, signature_part = token.split(".")
        header = json.loads(_b64url_decode(header_part))
        if header.get("alg") != "HS256" or ALGORITHM != "HS256":
            raise TokenError("Unsupported JWT algorithm")

        signing_input = header_part + "." + payload_part
        expected_signature = hmac.new(
            SECRET_KEY.encode("utf-8"), signing_input.encode("ascii"), hashlib.sha256
        ).digest()
        supplied_signature = _b64url_decode(signature_part)
        if not hmac.compare_digest(expected_signature, supplied_signature):
            raise TokenError("Invalid JWT signature")

        payload = json.loads(_b64url_decode(payload_part))
        if not isinstance(payload.get("sub"), str):
            raise TokenError("JWT subject is missing")
        if not isinstance(payload.get("exp"), (int, float)) or payload["exp"] <= time.time():
            raise TokenError("JWT has expired")
        return payload
    except TokenError:
        raise
    except Exception as exc:
        raise TokenError("Malformed JWT") from exc
