#!/usr/bin/env python3
"""Reference calculation for Section E of the PCC Connect specification.

File names: in the Project this file is PCC_matching_reference.py; in the repository it is tests/golden/matching_ref.py
(Specification, Appendix E, AE.3). Codex writes app/matching.py to give the same results as this file.


Pure Python 3, standard library only. All score arithmetic is exact (fractions). The only rounding is
(1) the distance, rounded half up to one decimal mile, and (2) the final score, rounded half up to one
decimal and kept as whole tenths.  The module touches no database: callers pass plain values.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F

EARTH_MILES = 3958.8
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
DAY_NAMES = dict(zip(DAYS, ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]))
BANDS = {"morning": (6 * 60, 12 * 60), "afternoon": (12 * 60, 17 * 60), "evening": (17 * 60, 21 * 60)}
FACTORS = ["skills", "role_type", "cause", "schedule", "commitment", "distance"]
DEFAULT_WEIGHTS = {"skills": 30, "role_type": 20, "cause": 15, "schedule": 15, "commitment": 10, "distance": 10}
COMMIT_LABEL = {"one_time": "one-time event", "short_term": "short-term project", "ongoing": "ongoing role"}
SEASON_LABEL = {"school_year": "the school year (September to May)", "summer": "the summer (June to August)"}
FIT_EXCELLENT, FIT_GOOD = 850, 700  # tenths; settings, [PROPOSED]


@dataclass
class PCC Connect:
    id: int
    first_name: str
    created_at: str
    birth_date: date | None
    zip: str
    days: set
    times: set  # empty set = any time of day
    commitments: set
    season: str  # year_round | school_year | summer | specific
    fmt: str  # in_person | remote | either
    travel: int  # 5, 10, 25 or 50 miles
    consent: int | None  # willing to do a background check: 1, 0 or None (never answered)
    skills: set  # skills, credentials, languages and physical abilities the PCC Connect ticked
    causes: set
    roles: set


@dataclass
class Opportunity:
    id: int
    title: str
    org: str
    org_causes: set
    role: str
    commitment: str  # one_time | short_term | ongoing
    start: datetime
    end: datetime
    zip: str
    work_mode: str  # on_site | hybrid | remote
    min_age: int
    background_check: int
    required: set
    preferred: set
    created_at: str
    spots_left: int = 1
    status: str = "active"
    org_approved: bool = True
    expires_on: date | None = None
    recurrence: str = "none"


# ---------------------------------------------------------------- rounding and labels
def round_half_up_tenths(x: F) -> int:
    """x is a Fraction (points, 0..100). Returns whole tenths, rounded half up, exactly."""
    t = x * 10
    return (2 * t.numerator + t.denominator) // (2 * t.denominator)


def fmt_tenths(t: int) -> str:
    return f"{t // 10}.{t % 10}"


def fmt_fit(x: F) -> str:
    return fmt_tenths(round_half_up_tenths(x))


def label(t: int) -> str:
    return "Excellent" if t >= FIT_EXCELLENT else "Good" if t >= FIT_GOOD else "Possible"


def haversine_miles(z1, z2) -> Decimal:
    (la1, lo1), (la2, lo2) = z1, z2
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = p2 - p1, math.radians(lo2 - lo1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    d = 2 * EARTH_MILES * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return Decimal(repr(d)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


# ---------------------------------------------------------------- dates and times
def age_on(birth: date, day: date) -> int:
    return day.year - birth.year - ((day.month, day.day) < (birth.month, birth.day))


def season_ok(season: str, d: date) -> bool:
    if season == "school_year":
        return d.month in (9, 10, 11, 12, 1, 2, 3, 4, 5)
    if season == "summer":
        return d.month in (6, 7, 8)
    return True  # year_round and specific never block


def _segments(start: datetime, end: datetime):
    cur = start
    while cur < end:
        nxt = min(end, datetime.combine(cur.date() + timedelta(days=1), time(0, 0)))
        yield cur, nxt
        cur = nxt


def schedule_minutes(start: datetime, end: datetime, days: set, times: set):
    """(minutes inside the PCC Connect's days and time bands, total minutes) for the first occurrence."""
    total = int((end - start).total_seconds() // 60)
    inside = 0
    for a, b in _segments(start, end):
        if DAYS[a.weekday()] not in days:
            continue
        s = a.hour * 60 + a.minute
        e = s + int((b - a).total_seconds() // 60)
        if not times:
            inside += e - s
        else:
            for band in times:
                bs, be = BANDS[band]
                inside += max(0, min(e, be) - max(s, bs))
    return inside, total


def weekdays_of(start: datetime, end: datetime):
    out = []
    for a, _ in _segments(start, end):
        n = DAYS[a.weekday()]
        if n not in out:
            out.append(n)
    return out


def hm(dt: datetime) -> str:
    return f"{dt.hour % 12 or 12}:{dt.minute:02d} {'am' if dt.hour < 12 else 'pm'}"


def month_day(dt) -> str:
    return f"{dt:%B} {dt.day}"


def join_and(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def item_list(missing):
    q = [f"“{m}”" for m in missing]
    if len(q) <= 2:
        return join_and(q)
    return f"{q[0]}, {q[1]} and {len(q) - 2} more"


def when_text(start: datetime, end: datetime) -> str:
    last = end - timedelta(minutes=1)
    if last.date() == start.date():
        return f"{hm(start)} to {hm(end)} on {DAY_NAMES[DAYS[start.weekday()]]}"
    return f"from {DAY_NAMES[DAYS[start.weekday()]]} {hm(start)} to {DAY_NAMES[DAYS[last.weekday()]]} {hm(end)}"


def hours_text(minutes: int) -> str:
    t = (minutes + 3) // 6  # tenths of an hour, half up
    return f"{t // 10}" if t % 10 == 0 else f"{t // 10}.{t % 10}"


# ---------------------------------------------------------------- G1 to G6
def is_open(o: Opportunity, today: date) -> bool:
    """G5, first half: the opportunity is open to anyone."""
    return (o.status == "active" and o.org_approved and o.spots_left > 0
            and (o.expires_on is None or o.expires_on >= today))


def gates(v: PCC Connect, o: Opportunity, zips: dict, today: date):
    """Returns (status, gate, reason, miles). status is closed | fail | undecided | pass.
    closed  = G5 failed: the pair is dropped silently (not listed, not counted as hidden).
    fail    = the first failed gate in the order G1, G2, G3, G4, G6 and its plain-language reason.
    undecided = nothing failed, but a gate lacks the profile information it needs.
    """
    if not is_open(o, today):
        return "closed", "G5", "", None
    checks = []
    # G1 age on the start date
    if v.birth_date is None:
        checks.append(("G1", "undecided", ""))
    elif age_on(v.birth_date, o.start.date()) < o.min_age:
        checks.append(("G1", "fail", f"You must be at least {o.min_age} to join this one. It starts on {month_day(o.start)}."))
    # G2 required skills or credentials
    missing = sorted(o.required - v.skills, key=str.casefold)
    if missing:
        checks.append(("G2", "fail", f"It needs {item_list(missing)}, which your profile doesn’t list."))
    # G3 background-check willingness
    if o.background_check:
        if v.consent is None:
            checks.append(("G3", "undecided", ""))
        elif v.consent == 0:
            checks.append(("G3", "fail", "It asks for PCC Connects who are willing to do a background check, and your profile says you are not."))
    # G4 availability and season
    if not v.days:
        checks.append(("G4", "undecided", ""))
    elif not season_ok(v.season, o.start.date()):
        checks.append(("G4", "fail", f"It starts on {month_day(o.start)}, but you are only free in {SEASON_LABEL[v.season]}."))
    else:
        inside, _ = schedule_minutes(o.start, o.end, v.days, v.times)
        if inside == 0:
            wd = weekdays_of(o.start, o.end)
            if not any(d in v.days for d in wd):
                checks.append(("G4", "fail", f"It happens on {join_and(DAY_NAMES[d] for d in wd)}, and none of those are days you are free."))
            else:
                checks.append(("G4", "fail", f"It runs {when_text(o.start, o.end)}, outside the times of day you chose."))
    # G6 place
    miles = None
    if o.work_mode == "remote":
        if v.fmt == "in_person":
            checks.append(("G6", "fail", "It is remote, and you chose in person only."))
    else:
        if v.fmt == "remote":
            checks.append(("G6", "fail", "It is in person, and you chose remote only."))
        elif v.zip not in zips or o.zip not in zips:
            checks.append(("G6", "undecided", ""))
        else:
            miles = haversine_miles(zips[v.zip], zips[o.zip])
            if miles > v.travel:
                checks.append(("G6", "fail", f"It is {miles} miles away, farther than the {v.travel} miles you chose."))
    for g, s, t in checks:
        if s == "fail":
            return "fail", g, t, miles
    for g, s, _ in checks:
        if s == "undecided":
            return "undecided", g, "", None
    return "pass", "", "", miles


# ---------------------------------------------------------------- fits, weights, score
def fits(v: PCC Connect, o: Opportunity, miles):
    listed = o.required | o.preferred
    held = listed & v.skills
    inside, total = schedule_minutes(o.start, o.end, v.days, v.times)
    f = {
        "skills": F(100) if not listed else F(100 * len(held), len(listed)),
        "role_type": F(100) if o.role in v.roles else F(0),
        "cause": F(100) if (v.causes & o.org_causes) else F(0),
        "schedule": F(100 * inside, total),
        "commitment": F(100) if o.commitment in v.commitments else F(0),
        "distance": F(100) if o.work_mode == "remote" else 100 * (1 - F(miles) / v.travel),
    }
    return f, (inside, total, listed, held)


def weights_valid(w: dict) -> bool:
    return (set(w) == set(FACTORS) and all(isinstance(x, int) and 0 <= x <= 100 for x in w.values())
            and sum(w.values()) == 100)


def exact_score(f: dict, w: dict) -> F:
    return sum(w[k] * f[k] for k in FACTORS) / sum(w.values())


def score_tenths(f: dict, w: dict):
    """Whole tenths 0..1000, or None when the weights are not valid (\"Score unavailable\")."""
    if not weights_valid(w):
        return None
    return round_half_up_tenths(exact_score(f, w))


# ---------------------------------------------------------------- reasons (PCC Connect's side only)
def reasons(v: PCC Connect, o: Opportunity, f: dict, extra, miles, w: dict):
    inside, total, listed, held = extra
    contrib = []
    for i, k in enumerate(FACTORS):
        if w[k] > 0 and f[k] > 0 and not (k == "skills" and not listed):
            contrib.append((-(w[k] * f[k]), i, k))
    contrib.sort()
    out = []
    for _, _, k in contrib[:3]:
        if k == "skills":
            if f[k] == 100:
                out.append("You have all the skills it lists.")
            else:
                first = sorted(held, key=str.casefold)[0]
                out.append(f"You have {len(held)} of the {len(listed)} skills it lists, including {first}.")
        elif k == "role_type":
            out.append(f"It is the kind of help you chose: {o.role}.")
        elif k == "cause":
            shared = sorted(v.causes & o.org_causes, key=str.casefold)[:2]
            if len(shared) == 1:
                out.append(f"It supports a cause you chose: {shared[0]}.")
            else:
                out.append(f"It supports causes you chose: {shared[0]}, {shared[1]}.")
        elif k == "schedule":
            if f[k] == 100:
                out.append("It happens when you are free.")
            else:
                out.append(f"It happens when you are free for {hours_text(inside)} of its {hours_text(total)} hours.")
        elif k == "commitment":
            out.append(f"The commitment fits what you chose: {COMMIT_LABEL[o.commitment]}.")
        elif k == "distance":
            if o.work_mode == "remote":
                out.append("You can do it remotely.")
            else:
                out.append(f"It is {miles} miles from you, inside your {v.travel}-mile limit.")
    if not out:
        out.append("It meets every must-have requirement for you.")
    return out


# ---------------------------------------------------------------- one pair on its own
def evaluate_pair(v: PCC Connect, o: Opportunity, zips: dict, w: dict, today: date):
    """Gates and score for one pair, WITHOUT the 'new' half of G5 (whether the pair has been answered).
    Used for PCC Connects who have already expressed interest, for the re-check when someone expresses interest,
    accepts or confirms (FR-12), and for the N4 batch.
    Returns dict(status closed|fail|undecided|pass, gate, text, miles, f, extra, t)."""
    st, g, text, miles = gates(v, o, zips, today)
    if st != "pass":
        return dict(status=st, gate=g, text=text, miles=None, f=None, extra=None, t=None)
    f, extra = fits(v, o, miles)
    return dict(status="pass", gate="", text="", miles=miles, f=f, extra=extra, t=score_tenths(f, w))


# ---------------------------------------------------------------- the two lists
def PCC Connect_list(v: PCC Connect, opps, zips, w, answered=frozenset(), today=None):
    """Returns (shown, hidden, need_profile) for one PCC Connect."""
    shown, hidden, need_profile = [], [], []
    for o in opps:
        if o.id in answered:
            continue  # G5, second half: the PCC Connect has already answered
        st, g, text, miles = gates(v, o, zips, today)
        if st == "closed":
            continue
        if st == "undecided":
            need_profile.append((o.id, g))
            continue
        if st == "fail":
            hidden.append((o.id, o.title, o.org, g, text))
            continue
        f, extra = fits(v, o, miles)
        t = score_tenths(f, w)
        shown.append(dict(o=o, t=t, f=f, miles=miles, extra=extra,
                          reasons=reasons(v, o, f, extra, miles, w) if t is not None else []))
    by_id = {o.id: o for o in opps}
    hidden.sort(key=lambda h: (by_id[h[0]].created_at, h[0]))
    ranked = sorted([s for s in shown if s["t"] is not None], key=lambda s: (-s["t"], s["o"].created_at, s["o"].id))
    unavail = sorted([s for s in shown if s["t"] is None], key=lambda s: (s["o"].created_at, s["o"].id))
    return ranked + unavail, hidden, need_profile


def organization_list(o: Opportunity, vols, zips, w, answered=frozenset(), today=None):
    """Returns (shown, absent): shown is the ranked list; absent maps PCC Connect id -> why not shown."""
    shown, absent = [], {}
    for v in vols:
        if v.id in answered:
            absent[v.id] = "answered"
            continue
        st, g, text, miles = gates(v, o, zips, today)
        if st != "pass":
            absent[v.id] = f"{st} {g}"
            continue
        f, extra = fits(v, o, miles)
        shown.append(dict(v=v, t=score_tenths(f, w), f=f, miles=miles))
    ranked = sorted([s for s in shown if s["t"] is not None], key=lambda s: (-s["t"], s["v"].created_at, s["v"].id))
    unavail = sorted([s for s in shown if s["t"] is None], key=lambda s: (s["v"].created_at, s["v"].id))
    return ranked + unavail, absent
