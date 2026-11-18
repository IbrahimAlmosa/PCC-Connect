"""Detect contact details in public or pre-connection text (Section I.4)."""

import re
import unicodedata


ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff"), None)
AT_WORD = re.compile(r"\s*[(\[{]\s*at\s*[)\]}]\s*", re.I)
DOT_WORD = re.compile(r"\s*[(\[{]\s*dot\s*[)\]}]\s*", re.I)
EMAIL = re.compile(r"[\w.%+\-]*\w@\w[\w\-]*(?:\.[\w\-]+)*")
PHONE_RUN = re.compile(r"\+?\(?\d[\d\s().\-]{5,}\d")
LOCAL7 = re.compile(r"(?<!\d)\d{3}[\s.\-]\d{4}(?!\d)")
LINK = re.compile(
    r"(?:https?|ftp)://|\bwww\."
    r"|\b[a-z0-9\-]{2,}(?:\.[a-z0-9\-]+)*\.(?:com|org|net|edu|gov|info|biz|app|dev|site|online)\b"
    r"|(?<!\w)@[a-z]\w{2,}",
    re.I,
)

CONTACT_LABELS = {
    "email": "email address",
    "phone": "phone number",
    "link": "web link",
}


def has_phone(text):
    for match in PHONE_RUN.finditer(text):
        if 10 <= sum(char.isdigit() for char in match.group()) <= 15:
            return True
    return bool(LOCAL7.search(text))


def find_contact(text, kinds=("email", "phone", "link")):
    """Return contact-detail kinds found, in the order email, phone, link."""
    normalized = unicodedata.normalize("NFKC", str(text or "")).translate(ZERO_WIDTH)
    normalized = DOT_WORD.sub(".", AT_WORD.sub("@", normalized))
    found = []
    if "email" in kinds and (EMAIL.search(normalized) or "mailto:" in normalized.lower()):
        found.append("email")
        normalized = EMAIL.sub(" ", normalized)
    if "phone" in kinds and has_phone(normalized):
        found.append("phone")
    if "link" in kinds and LINK.search(normalized):
        found.append("link")
    return found


def contact_free_message(text, field_label):
    """Return the specification's refusal message, or ``None`` when the text is clear."""
    found = find_contact(text)
    if not found:
        return None
    labels = [CONTACT_LABELS[kind] for kind in found]
    if len(labels) == 1:
        joined = labels[0]
    elif len(labels) == 2:
        joined = f"{labels[0]} and {labels[1]}"
    else:
        joined = f"{', '.join(labels[:-1])}, and {labels[-1]}"
    return (f"Please take the {joined} out of {field_label}. "
            "Contact details are shared only after you connect.")
