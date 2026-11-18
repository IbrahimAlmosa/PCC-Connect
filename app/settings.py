"""Typed access and validation for values stored in ``site_settings``."""

import re


SETTING_RANGES = {
    "reminder_hour": (0, 23),
    "reminder_lead_hours": (1, 72),
    "ending_soon_days": (1, 14),
    "no_interest_days": (3, 60),
    "fit_excellent_min_tenths": (501, 1000),
    "fit_good_min_tenths": (0, 999),
    "inactive_months": (6, 60),
}
TECHNICAL_SETTINGS = frozenset(SETTING_RANGES)


def validate_setting(key, value, db=None):
    """Return a normalized value or raise ``ValueError`` when it is invalid."""
    if key not in SETTING_RANGES:
        raise ValueError(f"{key} is not a technical setting that can be changed with this command.")
    if not re.fullmatch(r"-?\d+", str(value)):
        raise ValueError(f"{key} must be a whole number.")
    number = int(value)
    low, high = SETTING_RANGES[key]
    if not low <= number <= high:
        raise ValueError(f"{key} must be from {low} to {high}.")
    if db is not None and key in {"fit_excellent_min_tenths", "fit_good_min_tenths"}:
        other_key = "fit_good_min_tenths" if key == "fit_excellent_min_tenths" else "fit_excellent_min_tenths"
        other = db.execute("SELECT value FROM site_settings WHERE key = ?", (other_key,)).fetchone()
        if other is not None:
            other_value = int(other["value"])
            if key == "fit_excellent_min_tenths" and number <= other_value:
                raise ValueError("fit_excellent_min_tenths must be above fit_good_min_tenths.")
            if key == "fit_good_min_tenths" and number >= other_value:
                raise ValueError("fit_good_min_tenths must be below fit_excellent_min_tenths.")
    return str(number)


def get_setting(db, key, default=None):
    row = db.execute("SELECT value FROM site_settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row is not None else default
