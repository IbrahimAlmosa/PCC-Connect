"""Seeded conformance checks against the preserved matching reference."""
from datetime import date, datetime, timedelta
from fractions import Fraction
import random
import unittest

from app import matching as engine
from tests.golden import matching_ref as reference


SKILLS = {"First Aid", "Spanish", "Can lift 25 pounds or more", "Valid driver's license"}
CAUSES = {"Food security", "Youth", "Arts"}
ROLES = {"Mentoring", "Hands-on labor", "Event support"}
WEIGHTS = {"skills": 30, "role_type": 20, "cause": 15, "schedule": 15,
           "commitment": 10, "distance": 10}


def _subset(rng, choices):
    return {item for item in choices if rng.randrange(2)}


def _pair(rng, index):
    start = datetime(2026, 1, 1) + timedelta(days=rng.randrange(365), hours=rng.randrange(24))
    end = start + timedelta(minutes=rng.randrange(30, 1800))
    volunteer = reference.Volunteer(
        id=index,
        first_name=f"Person {index}",
        created_at=(date(2025, 1, 1) + timedelta(days=rng.randrange(365))).isoformat() + "T12:00:00",
        birth_date=None if rng.randrange(8) == 0 else date(1980 + rng.randrange(30), 1 + rng.randrange(12), 1 + rng.randrange(27)),
        zip=rng.choice(["00001", "00002", "00003", "missing"]),
        days=_subset(rng, {"mon", "tue", "wed", "thu", "fri", "sat", "sun"}),
        times=_subset(rng, {"morning", "afternoon", "evening"}),
        commitments=_subset(rng, {"one_time", "short_term", "ongoing"}),
        season=rng.choice(["year_round", "school_year", "summer", "specific"]),
        fmt=rng.choice(["in_person", "remote", "either"]),
        travel=rng.choice([5, 10, 25, 50]),
        consent=rng.choice([None, 0, 1]),
        skills=_subset(rng, SKILLS),
        causes=_subset(rng, CAUSES),
        roles=_subset(rng, ROLES),
    )
    opportunity = reference.Opportunity(
        id=index,
        title=f"Shift {index}",
        org="Sample Organization",
        org_causes=_subset(rng, CAUSES),
        role=rng.choice(sorted(ROLES)),
        commitment=rng.choice(["one_time", "short_term", "ongoing"]),
        start=start,
        end=end,
        zip=rng.choice(["00001", "00002", "00003", "missing"]),
        work_mode=rng.choice(["on_site", "hybrid", "remote"]),
        min_age=rng.choice([0, 16, 18, 21]),
        background_check=rng.randrange(2),
        required=_subset(rng, SKILLS),
        preferred=_subset(rng, SKILLS),
        created_at=(date(2026, 1, 1) + timedelta(days=rng.randrange(300))).isoformat() + "T08:00:00",
        spots_left=rng.choice([0, 1, 2]),
        status=rng.choice(["active", "paused", "closed"]),
        org_approved=bool(rng.randrange(2)),
        expires_on=rng.choice([None, date(2026, 12, 31), date(2025, 12, 31)]),
        recurrence=rng.choice(["none", "weekly"]),
    )
    weights = dict(WEIGHTS)
    if index % 5 == 0:
        weights["distance"] -= 1  # exercise unavailable scores
    zips = {"00001": (35.6, -77.37), "00002": (35.5, -77.37), "00003": (35.4553, -77.37)}
    return volunteer, opportunity, zips, weights


class MatchingRandomComparisonTests(unittest.TestCase):
    def test_TC_MAT_23_seeded_500_pairs_match_reference(self):
        rng = random.Random(4173)
        today = date(2026, 11, 9)
        for index in range(500):
            volunteer, opportunity, zips, weights = _pair(rng, index)
            actual = engine.evaluate_pair(volunteer, opportunity, zips, weights, today)
            expected = reference.evaluate_pair(volunteer, opportunity, zips, weights, today)
            self.assertEqual(actual["status"], expected["status"], index)
            self.assertEqual(actual["gate"], expected["gate"], index)
            self.assertEqual(actual["text"], expected["text"], index)
            self.assertEqual(actual["f"], expected["f"], index)
            self.assertEqual(actual["t"], expected["t"], index)

    def test_TC_MAT_22_engine_imports_and_score_rounding_are_isolated(self):
        from pathlib import Path

        source = Path(engine.__file__).read_text(encoding="utf-8")
        self.assertNotIn("round(", source)
        self.assertNotIn("import random", source)
        self.assertNotIn("import sqlite", source)
        self.assertNotIn("import flask", source)
        self.assertNotIn("import urllib", source)


if __name__ == "__main__":
    unittest.main()
