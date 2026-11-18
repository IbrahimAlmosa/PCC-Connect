"""Passwords, CSRF protection, signed email links, and two-step sign-in codes.

Everything here uses Flask's own dependencies and the Python standard library, so there is
nothing extra to install, update, or learn.
"""
import base64
import hashlib
import hmac
import secrets
import struct
import time
from urllib.parse import quote

from flask import current_app, session
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

# ---------------------------------------------------------------- passwords

# A short list of the passwords people choose most. It is a floor, not a full check.
COMMON_PASSWORDS = {
    "password", "password1", "password12", "password123", "passw0rd", "p@ssw0rd",
    "123456789", "1234567890", "12345678910", "0123456789", "1q2w3e4r5t", "qwertyuiop",
    "qwerty123", "qwerty12345", "iloveyou12", "welcome123", "welcome1234", "letmein123",
    "admin12345", "administrator", "changeme123", "abc123456", "abcd123456", "monkey1234",
    "dragon1234", "football123", "baseball123", "sunshine123", "princess123", "trustno1234",
    "pittcountycares", "pittcounty123", "volunteer123", "volunteer1234", "greenville123",
    "eastcarolina", "pirates1234", "ecupirates", "gopirates123",
}

# Used to keep "no such account" and "wrong password" equally slow.
_DUMMY_HASH = generate_password_hash("not-a-real-password", method="scrypt")


def hash_password(password):
    return generate_password_hash(password, method="scrypt")


def check_password(user_row, password):
    """True if the password matches. Works the same speed whether or not the account exists."""
    if user_row is None:
        check_password_hash(_DUMMY_HASH, password)
        return False
    return check_password_hash(user_row["password_hash"], password)


def password_problems(password, email="", first_name="", last_name=""):
    """Return a list of plain-language problems, or an empty list if the password is fine."""
    problems = []
    minimum = current_app.config["PASSWORD_MIN_LENGTH"]
    if len(password) < minimum:
        problems.append(f"Use at least {minimum} characters. A few random words in a row works well.")
    if len(password) > 200:
        problems.append("Use 200 characters or fewer.")
    low = password.lower()
    if low in COMMON_PASSWORDS or low.strip("0123456789") in COMMON_PASSWORDS:
        problems.append("That password is too common. Choose something less guessable.")
    local = email.split("@")[0].lower() if email else ""
    if (email and email.lower() in low) or (local and len(local) >= 4 and local in low):
        problems.append("Do not include your email address in your password.")
    for name in (first_name, last_name):
        if len(name) >= 4 and name.lower() in low:
            problems.append("Do not include your name in your password.")
            break
    if len(set(password)) < 4 and password:
        problems.append("Use a mix of different characters.")
    return problems


# ---------------------------------------------------------------- CSRF

def csrf_token():
    token = session.get("_csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf"] = token
    return token


def csrf_ok(submitted):
    expected = session.get("_csrf")
    return bool(expected and submitted) and hmac.compare_digest(expected, submitted)


# ---------------------------------------------------------------- signed links

def _serializer(salt):
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=salt)


def make_token(salt, payload):
    return _serializer(salt).dumps(payload)


def read_token(salt, token, max_age_seconds):
    """Return the payload, or None if the link is forged, damaged, or too old."""
    try:
        return _serializer(salt).loads(token, max_age=max_age_seconds)
    except (BadSignature, SignatureExpired):
        return None


def password_fingerprint(user_row):
    """Changes whenever the password changes, so a reset link works only once."""
    return hashlib.sha256(user_row["password_hash"].encode()).hexdigest()[:16]


# ---------------------------------------------------------------- two-step codes (TOTP, RFC 6238)

STEP_SECONDS = 30


def new_totp_secret():
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")


def _hotp(secret, counter, digits=6):
    key = base64.b32decode(secret + "=" * (-len(secret) % 8), casefold=True)
    digest = hmac.new(key, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    value = struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return str(value % (10 ** digits)).zfill(digits)


def totp_now(secret, at=None):
    return _hotp(secret, int((at if at is not None else time.time()) // STEP_SECONDS))


def verify_totp(secret, code, last_step=0, at=None, window=1):
    """Return the matching time step, or None. A step can only be used once."""
    code = (code or "").strip().replace(" ", "").replace("-", "")
    if len(code) != 6 or not code.isdigit():
        return None
    now_step = int((at if at is not None else time.time()) // STEP_SECONDS)
    for step in range(now_step - window, now_step + window + 1):
        if step > last_step and hmac.compare_digest(_hotp(secret, step), code):
            return step
    return None


def totp_uri(secret, email, issuer):
    return (
        f"otpauth://totp/{quote(issuer)}:{quote(email)}"
        f"?secret={secret}&issuer={quote(issuer)}&algorithm=SHA1&digits=6&period={STEP_SECONDS}"
    )


def group_secret(secret):
    return " ".join(secret[i:i + 4] for i in range(0, len(secret), 4))


# ---------------------------------------------------------------- backup codes

_CODE_ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"  # no look-alike characters


def new_backup_codes(count=8):
    def one():
        raw = "".join(secrets.choice(_CODE_ALPHABET) for _ in range(10))
        return f"{raw[:5]}-{raw[5:]}"
    return [one() for _ in range(count)]


def backup_code_hash(code):
    cleaned = (code or "").strip().lower().replace("-", "").replace(" ", "")
    return hashlib.sha256(cleaned.encode()).hexdigest()
