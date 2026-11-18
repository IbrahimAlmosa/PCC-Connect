"""Small helpers for reading and checking form input. Each check returns plain-language text."""
import re
from datetime import date, datetime
from urllib.parse import urlparse

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
ZIP_RE = re.compile(r"^\d{5}$")
PHONE_RE = re.compile(r"^[0-9+()\-.\s]{7,25}$")


def text(form, name, maxlen):
    """Trimmed text, cut to a safe length."""
    return (form.get(name) or "").strip()[:maxlen]


def check_required(errors, name, value, message):
    if not value:
        errors[name] = message
        return False
    return True


def check_email(errors, name, value):
    if not value:
        errors[name] = "Enter your email address."
    elif len(value) > 254 or not EMAIL_RE.match(value):
        errors[name] = "Enter an email address like name@example.org."


def check_phone(errors, name, value):
    if value and not PHONE_RE.match(value):
        errors[name] = "Enter a phone number using digits, spaces, dashes, or parentheses."


def check_zip(errors, name, value):
    if value and not ZIP_RE.match(value):
        errors[name] = "Enter a 5-digit ZIP code, or leave it blank."


def check_website(errors, name, value):
    if not value:
        return value
    if not re.match(r"^https?://", value, re.I):
        value = "https://" + value
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or "." not in (parsed.netloc or ""):
        errors[name] = "Enter a web address like https://www.example.org."
    return value


def parse_birth_date(value):
    """Return a date from YYYY-MM-DD, or None."""
    try:
        return datetime.strptime((value or "").strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def age_on(birth, today=None):
    today = today or date.today()
    years = today.year - birth.year
    if (today.month, today.day) < (birth.month, birth.day):
        years -= 1
    return years


def pick_ids(form, name, valid_ids):
    """Read a list of checked ids, keeping only ones that really exist."""
    chosen = []
    for raw in form.getlist(name):
        if raw.isdigit() and int(raw) in valid_ids and int(raw) not in chosen:
            chosen.append(int(raw))
    return chosen


def pick_codes(form, name, valid_codes):
    return [c for c in dict.fromkeys(form.getlist(name)) if c in valid_codes]
