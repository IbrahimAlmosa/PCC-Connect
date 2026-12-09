#!/usr/bin/env python3
"""Golden test world for Section E.8 and Appendix E of the PCC Connect specification.
Run:  python3 -I golden_world.py [output.md]   (prints Markdown tables, checks every number with assert, and
writes the tables to output.md if a file name is given).
File names: in the Project this file is PCC_golden_world.py and the reference is PCC_matching_reference.py; in the
repository they are tests/golden/golden_world.py and tests/golden/matching_ref.py (Specification, Appendix E, AE.3).
Keep the two files in one folder."""
import os
import sys
from datetime import date, datetime
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import matching_ref as M
except ImportError:  # the Project copy has a longer name
    import PCC_matching_reference as M

TODAY = date(2026, 11, 9)  # Monday; the "today" of the golden world
W = dict(M.DEFAULT_WEIGHTS)
OUT = []


def p(s=""):
    OUT.append(s)


def row(*cells):
    return "| " + " | ".join(str(c) for c in cells) + " |"


def dt(s):
    return datetime.strptime(s, "%Y-%m-%d %H:%M")


# ------------------------------------------------------------------ fixture ZIP table (invented positions)
ZIPS = {"00001": (35.6000, -77.3700), "00002": (35.5000, -77.3700), "00003": (35.4553, -77.3700),
        "00004": (35.4000, -77.3700), "00005": (35.3000, -77.3700), "00006": (35.9000, -77.3700)}

# ------------------------------------------------------------------ PCC Connects
HUNGER, YOUTH = "Hunger and food security", "Youth and education"


def V(**k):
    d = dict(birth_date=date(1999, 7, 7), zip="00002", days={"sat"}, times=set(), commitments={"one_time"},
             season="year_round", fmt="either", travel=25, consent=1, skills=set(), causes={HUNGER},
             roles={"Hands-on labor"})
    d.update(k)
    return M.PCC Connect(**d)


VOLS = [
    V(id=1, first_name="Jordan", created_at="2026-09-02T10:00:00", birth_date=date(2001, 3, 14), zip="00001",
      days={"sat", "sun"}, times={"morning", "afternoon"}, commitments={"one_time", "short_term"},
      skills={"Event planning", "Social media", "CPR or First Aid certified", "Spanish", "English"},
      causes={HUNGER, YOUTH}, roles={"Event support", "Hands-on labor"}),
    V(id=2, first_name="Maya", created_at="2026-09-15T14:00:00", birth_date=date(2008, 5, 2), days={"sat"},
      times={"morning"}, fmt="in_person", travel=10, skills={"Can lift 25 pounds or more"}),
    V(id=3, first_name="Luis", created_at="2026-08-30T09:00:00", birth_date=date(1990, 1, 20), zip="00004",
      days={"sat", "sun"}, commitments={"one_time", "short_term", "ongoing"}, season="school_year", travel=50,
      skills={"CPR or First Aid certified", "Can lift 25 pounds or more", "Spanish"},
      roles={"Hands-on labor", "Event support"}),
    V(id=4, first_name="Priya", created_at="2026-09-20T14:00:00", birth_date=date(2008, 5, 2), days={"sat"},
      times={"morning"}, fmt="in_person", travel=10, skills={"Can lift 25 pounds or more"}),
    V(id=5, first_name="Ana", created_at="2026-09-21T10:00:00"),
    V(id=6, first_name="Tom", created_at="2026-09-22T10:00:00", birth_date=None),
    V(id=7, first_name="Sam", created_at="2026-09-23T10:00:00", birth_date=date(2007, 12, 1)),
    V(id=8, first_name="Zoe", created_at="2026-09-24T10:00:00", birth_date=date(2005, 11, 15), zip="00001",
      skills={"Valid driver's license"}),
    V(id=9, first_name="Nora", created_at="2026-09-25T10:00:00", season="summer"),
    V(id=10, first_name="Evan", created_at="2026-09-26T10:00:00", times={"evening"}),
    V(id=11, first_name="Rae", created_at="2026-09-27T10:00:00", fmt="remote"),
    V(id=12, first_name="Ben", created_at="2026-09-28T10:00:00", days={"sat", "sun"}, fmt="in_person"),
    V(id=13, first_name="Kim", created_at="2026-09-29T10:00:00", zip="00006", travel=10),
    V(id=14, first_name="Dee", created_at="2026-09-30T10:00:00", consent=0, causes={YOUTH}, roles={"Mentoring"}),
    V(id=15, first_name="Lou", created_at="2026-09-30T10:00:00", consent=None, causes={YOUTH}, roles={"Mentoring"}),
    V(id=16, first_name="Zed", created_at="2026-10-02T10:00:00", zip="00099"),
]
VB = {v.first_name: v for v in VOLS}

# ------------------------------------------------------------------ opportunities
ART = dict(org="Greenville Arts Council", org_causes={"Arts and culture"}, role="Event support", zip="00003",
           preferred={"Event planning", "Social media", "CPR or First Aid certified", "Photography or video"})
RIVER = dict(org="Riverbend Food Pantry", org_causes={HUNGER}, zip="00002")
READ = dict(org="Pitt Reading Partners", org_causes={YOUTH}, zip="00001")
SENIOR = dict(org="Senior Link", org_causes={"Seniors and aging"}, zip="00001")


def O(**k):
    d = dict(commitment="one_time", work_mode="on_site", min_age=18, background_check=0, required=set(),
             preferred=set(), spots_left=1)
    d.update(k)
    return M.Opportunity(**d)


OPS = [
    O(id=101, title="Saturday Pantry Sorting", role="Hands-on labor", start=dt("2026-11-14 09:00"),
      end=dt("2026-11-14 13:00"), preferred={"CPR or First Aid certified", "Can lift 25 pounds or more"},
      created_at="2026-10-20T10:00:00", spots_left=3, **RIVER),
    O(id=102, title="Gallery Opening Setup", start=dt("2026-11-21 09:00"), end=dt("2026-11-21 13:00"),
      created_at="2026-10-22T09:30:00", **ART),
    O(id=103, title="Saturday Tutoring Table", role="Mentoring", commitment="ongoing", recurrence="weekly",
      start=dt("2026-11-14 10:00"), end=dt("2026-11-14 12:00"), preferred={"Tutoring", "Spanish"},
      created_at="2026-10-25T08:00:00", **READ),
    O(id=104, title="Trail Cleanup Day", org="Coastal Trail Alliance", org_causes={"Environment and shared spaces"},
      role="Hands-on labor", start=dt("2026-11-28 08:00"), end=dt("2026-11-28 14:00"), zip="00005",
      required={"Comfortable with outdoor work"}, created_at="2026-10-24T08:00:00"),
    O(id=105, title="Remote Newsletter Help", role="Marketing or design help", commitment="short_term",
      start=dt("2026-11-15 13:00"), end=dt("2026-11-15 15:00"), work_mode="remote",
      preferred={"Social media", "Graphic design"}, created_at="2026-10-26T12:00:00", **SENIOR),
    O(id=106, title="Board Meeting Support", role="Event support", start=dt("2026-11-17 18:00"),
      end=dt("2026-11-17 20:00"), created_at="2026-10-27T08:00:00", **RIVER),
    O(id=107, title="Holiday Meal Packing", role="Hands-on labor", start=dt("2026-12-19 09:00"),
      end=dt("2026-12-19 12:00"), spots_left=0, status="filled", created_at="2026-10-28T08:00:00", **RIVER),
    O(id=108, title="Gallery Opening Setup, Second Shift", start=dt("2026-11-28 09:00"), end=dt("2026-11-28 13:00"),
      created_at="2026-10-23T09:30:00", **ART),
    O(id=109, title="Gallery Reception Cleanup", start=dt("2026-12-05 09:00"), end=dt("2026-12-05 13:00"),
      created_at="2026-10-22T09:30:00", **ART),
    O(id=110, title="Meal Delivery Driver", role="Hands-on labor", start=dt("2026-11-21 10:00"),
      end=dt("2026-11-21 12:00"), min_age=21, required={"Valid driver's license"}, preferred={"Driving or delivery"},
      created_at="2026-10-30T08:00:00", **SENIOR),
    O(id=111, title="Youth Mentor Day", role="Mentoring", start=dt("2026-12-12 10:00"), end=dt("2026-12-12 14:00"),
      background_check=1, created_at="2026-10-29T08:00:00", **READ),
    O(id=112, title="Paused Sorting Shift", role="Hands-on labor", start=dt("2026-11-14 09:00"),
      end=dt("2026-11-14 13:00"), status="paused", created_at="2026-10-31T08:00:00", **RIVER),
    O(id=113, title="Expired Sorting Shift", role="Hands-on labor", start=dt("2026-11-14 09:00"),
      end=dt("2026-11-14 13:00"), expires_on=date(2026, 11, 8), created_at="2026-10-31T09:00:00", **RIVER),
    O(id=114, title="Unapproved Organization Shift", role="Hands-on labor", start=dt("2026-11-14 09:00"),
      end=dt("2026-11-14 13:00"), org_approved=False, created_at="2026-10-31T10:00:00",
      org="Marsh Creek Helpers", org_causes={HUNGER}, zip="00002"),
]
OP = {o.id: o for o in OPS}
JORDAN = VB["Jordan"]


def fit_cells(f):
    return [M.fmt_fit(f[k]) for k in M.FACTORS]


# ------------------------------------------------------------------ 1. ZIP table and distances
p("### Z. Fixture ZIP table and distances")
p(row("ZIP", "Latitude", "Longitude"))
p(row("---", "---", "---"))
for z, (la, lo) in ZIPS.items():
    p(row(z, f"{la:.4f}", f"{lo:.4f}"))
p()
pairs = [("00001", "00002"), ("00001", "00003"), ("00001", "00004"), ("00001", "00005"), ("00001", "00006"),
         ("00002", "00003"), ("00002", "00004"), ("00002", "00005"), ("00002", "00006")]
p(row("From", "To", "Miles (one decimal, half up)"))
p(row("---", "---", "---"))
dist = {}
for a, b in pairs:
    dist[(a, b)] = M.haversine_miles(ZIPS[a], ZIPS[b])
    p(row(a, b, dist[(a, b)]))
assert [str(dist[x]) for x in pairs] == ["6.9", "10.0", "13.8", "20.7", "20.7", "3.1", "6.9", "13.8", "27.6"]
p()

# ------------------------------------------------------------------ 2. arithmetic cases
p("### AR. Score arithmetic")
AR = []


def ar(code, fits_list, w=None):
    w = w or W
    f = dict(zip(M.FACTORS, [F(x) for x in fits_list]))
    total = sum(w[k] * f[k] for k in M.FACTORS)
    ex = M.exact_score(f, w)
    t = M.score_tenths(f, w)
    AR.append((code, fits_list, list(w.values()), total, ex, t))
    return t


assert ar("AR-1", ["75", "100", "0", "75", "100", "60"]) == 698
assert ar("AR-2", ["100", "100", "100", "65", "100", "2"]) == 850
assert ar("AR-3", ["100", "100", "100", "65", "100", "1"]) == 849
assert ar("AR-4", ["50", "100", "100", "65", "100", "2"]) == 700
assert ar("AR-5", ["50", "100", "100", "65", "100", "1"]) == 699
assert ar("AR-6", ["0", "0", "0", "25", "0", "0"]) == 38
assert ar("AR-7", ["100"] * 6) == 1000
assert ar("AR-8", ["0"] * 6) == 0
assert ar("AR-9", ["75", "100", "0", "75", "100", "60"],
          dict(skills=40, role_type=20, cause=10, schedule=10, commitment=10, distance=10)) == 735
assert ar("AR-10", ["75", "100", "0", "75", "100", "60"],
          dict(skills=30, role_type=20, cause=15, schedule=15, commitment=10, distance=5)) is None
assert ar("AR-11", ["100", "100", "100", "100", "100", "99.6"]) == 1000
assert ar("AR-12", ["100/3", "100", "0", "25", "0", "0"]) == 338
wrong = M.round_half_up_tenths(sum(W[k] * x for k, x in zip(M.FACTORS, [F("33.3"), F(100), F(0), F(25), F(0), F(0)])) / 100)
assert wrong == 337
p(row("Case", "Skills", "Role", "Cause", "Schedule", "Commit.", "Distance", "Weights", "Sum of weight × fit",
      "Exact score", "Shown"))
p(row(*(["---"] * 11)))
for code, fl, wl, total, ex, t in AR:
    p(row(code, *fl, "/".join(map(str, wl)), total if total.denominator == 1 else float(total), float(ex),
          (f"{M.fmt_tenths(t)} {M.label(t)}" if t is not None else "Score unavailable")))
p()

# ------------------------------------------------------------------ 3. S4 and S6 examples
p("### S4. Schedule fit examples")
S4 = [
    ("S4-1", "Sat 9:00 am to 1:00 pm", {"sat"}, {"morning"}),
    ("S4-2", "Sat 9:00 am to 1:00 pm", {"sat"}, set()),
    ("S4-3", "Sat 9:00 am to 1:00 pm", {"sat"}, {"evening"}),
    ("S4-4", "Sat 8:00 pm to 10:00 pm", {"sat"}, {"evening"}),
    ("S4-5", "Fri 5:00 pm to Sun 12:00 pm", {"sat", "sun"}, {"morning", "afternoon"}),
    ("S4-6", "Fri 5:00 pm to Sun 12:00 pm", {"sat", "sun"}, set()),
    ("S4-7", "Wed 4:00 pm to 7:00 pm", {"wed"}, {"afternoon"}),
    ("S4-8", "Wed 4:00 pm to 7:00 pm", {"mon"}, {"afternoon"}),
]
S4T = {"Sat 9:00 am to 1:00 pm": (dt("2026-11-14 09:00"), dt("2026-11-14 13:00")),
       "Sat 8:00 pm to 10:00 pm": (dt("2026-11-14 20:00"), dt("2026-11-14 22:00")),
       "Fri 5:00 pm to Sun 12:00 pm": (dt("2026-11-13 17:00"), dt("2026-11-15 12:00")),
       "Wed 4:00 pm to 7:00 pm": (dt("2026-11-18 16:00"), dt("2026-11-18 19:00"))}
p(row("Case", "Opportunity", "PCC Connect days", "Time bands", "Minutes inside", "Total minutes", "Fit"))
p(row(*(["---"] * 7)))
s4res = {}
for code, name, days, bands in S4:
    a, b = S4T[name]
    inside, total = M.schedule_minutes(a, b, days, bands)
    fit = F(100 * inside, total)
    s4res[code] = (inside, total, fit)
    p(row(code, name, ", ".join(d.title() for d in M.DAYS if d in days), ", ".join(sorted(bands)) or "any time",
          inside, total, M.fmt_fit(fit) + ("  (gate G4 fails)" if inside == 0 else "")))
assert s4res["S4-1"][2] == 75 and s4res["S4-2"][2] == 100 and s4res["S4-3"][2] == 0
assert s4res["S4-4"][:2] == (60, 120) and s4res["S4-5"][:2] == (17 * 60, 43 * 60) and s4res["S4-6"][:2] == (36 * 60, 43 * 60)
assert s4res["S4-7"][:2] == (60, 180) and s4res["S4-8"][2] == 0
p()

p("### S6. Distance fit examples")
p(row("Case", "Miles", "Travel limit", "Format of opportunity", "Fit"))
p(row(*(["---"] * 5)))
for code, miles, lim, mode in [("S6-1", "0.0", 25, "on site"), ("S6-2", "6.9", 25, "on site"), ("S6-3", "10.0", 25, "hybrid"),
                               ("S6-4", "25.0", 25, "on site"), ("S6-5", "3.1", 5, "on site"),
                               ("S6-6", "13.8", 50, "on site"), ("S6-7", "—", 10, "remote")]:
    fit = F(100) if mode == "remote" else 100 * (1 - F(miles) / lim)
    p(row(code, miles, lim, mode, M.fmt_fit(fit)))
p()

# ------------------------------------------------------------------ 4. Jordan's lists
EXPECT = {
    "default": [(101, 822, "Good"), (111, 800, "Good"), (102, 735, "Good"), (109, 735, "Good"), (108, 735, "Good"),
                (103, 550, "Possible"), (105, 500, "Possible")],
    "alt": [(111, 800, "Good"), (101, 772, "Good"), (102, 760, "Good"), (109, 760, "Good"), (108, 760, "Good"),
            (103, 500, "Possible"), (105, 500, "Possible")],
}


def jordan_table(title, w, key):
    shown, hidden, need = M.PCC Connect_list(JORDAN, OPS, ZIPS, w, answered=frozenset(), today=TODAY)
    p(f"### {title}")
    p(row("Rank", "Opportunity", "Skills", "Role", "Cause", "Schedule", "Commit.", "Distance", "Miles", "Score", "Label"))
    p(row(*(["---"] * 11)))
    got = []
    for i, s in enumerate(shown, 1):
        o = s["o"]
        sc = f"{M.fmt_tenths(s['t'])}" if s["t"] is not None else "Score unavailable"
        lb = M.label(s["t"]) if s["t"] is not None else "—"
        miles = "remote" if o.work_mode == "remote" else s["miles"]
        p(row(i, f"OP{o.id} {o.title}", *fit_cells(s["f"]), miles, sc, lb))
        got.append((o.id, s["t"], lb if s["t"] is not None else None))
    if key:
        assert got == EXPECT[key], got
    p()
    return shown, hidden, need


shown, hidden, need = jordan_table("J1. Jordan, default weights 30/20/15/15/10/10", W, "default")
assert [(h[0], h[3]) for h in hidden] == [(104, "G2"), (106, "G4"), (110, "G2")], hidden
assert need == []
p("Why-suggested sentences for Jordan (default weights):")
p()
p(row("Opportunity", "Sentence 1", "Sentence 2", "Sentence 3"))
p(row("---", "---", "---", "---"))
for s in shown:
    r = s["reasons"] + [""] * 3
    p(row(f"OP{s['o'].id}", *r[:3]))
p()
p("Hidden for Jordan:")
p()
p(row("Opportunity", "Organization", "Gate", "Reason shown"))
p(row("---", "---", "---", "---"))
for h in hidden:
    p(row(f"OP{h[0]} {h[1]}", h[2], h[3], h[4]))
p()

W2 = dict(skills=40, role_type=20, cause=10, schedule=10, commitment=10, distance=10)
jordan_table("J2. Jordan, weights 40/20/10/10/10/10", W2, "alt")
W3 = dict(skills=30, role_type=20, cause=15, schedule=15, commitment=10, distance=5)
sh3, _, _ = jordan_table("J3. Jordan, invalid weights 30/20/15/15/10/5 (total 95)", W3, None)
assert all(s["t"] is None for s in sh3)
order3 = [s["o"].id for s in sh3]
assert order3 == [101, 102, 109, 108, 103, 105, 111], order3
p(f"(order printed above: {order3})")
p()

# ------------------------------------------------------------------ 5. organization list for OP101
shown_o, absent = M.organization_list(OP[101], VOLS, ZIPS, W, answered={5}, today=TODAY)
p("### OL. Organization list for OP101 Saturday Pantry Sorting (all 16 PCC Connects; Ana has already answered it)")
p(row("Rank", "PCC Connect", "Signed up", "Skills", "Role", "Cause", "Schedule", "Commit.", "Distance", "Score", "Label"))
p(row(*(["---"] * 11)))
got = []
for i, s in enumerate(shown_o, 1):
    v = s["v"]
    p(row(i, v.first_name, v.created_at.replace("T", " ")[:16], *fit_cells(s["f"]), M.fmt_tenths(s["t"]), M.label(s["t"])))
    got.append((v.first_name, s["t"]))
assert got == [("Luis", 986), ("Jordan", 822), ("Maya", 813), ("Priya", 813), ("Sam", 700), ("Ben", 700),
               ("Zoe", 672), ("Dee", 350), ("Lou", 350)], got
p()
p(row("PCC Connect", "Not shown because"))
p(row("---", "---"))
for vid, why in sorted(absent.items()):
    p(row(VOLS[vid - 1].first_name, why))
assert {VOLS[k - 1].first_name: v for k, v in absent.items()} == {
    "Ana": "answered", "Tom": "undecided G1", "Nora": "fail G4", "Evan": "fail G4", "Rae": "fail G6",
    "Kim": "fail G6", "Zed": "undecided G6"}, absent
p()

# ------------------------------------------------------------------ 6. gate cases
# birthday boundary: the age is counted on the start date (Nov 21), not today
for nm, bd in (("Zoe (born Nov 21)", date(2005, 11, 21)), ("Zoe (born Nov 22)", date(2005, 11, 22))):
    VB[nm] = V(id=90 + len(VB), first_name=nm, created_at="2026-10-03T10:00:00", birth_date=bd, zip="00001",
               skills={"Valid driver's license"})

GATE_CASES = [
    ("G-1", "Sam", 110, "fail", "G1", "You must be at least 21 to join this one. It starts on November 21."),
    ("G-2", "Zoe", 110, "pass", "", ""),
    ("G-3", "Jordan", 104, "fail", "G2", "It needs “Comfortable with outdoor work”, which your profile doesn’t list."),
    ("G-4", "Dee", 111, "fail", "G3", "It asks for PCC Connects who are willing to do a background check, and your profile says you are not."),
    ("G-5", "Nora", 101, "fail", "G4", "It starts on November 14, but you are only free in the summer (June to August)."),
    ("G-6", "Jordan", 106, "fail", "G4", "It happens on Tuesday, and none of those are days you are free."),
    ("G-7", "Evan", 101, "fail", "G4", "It runs 9:00 am to 1:00 pm on Saturday, outside the times of day you chose."),
    ("G-8", "Rae", 101, "fail", "G6", "It is in person, and you chose remote only."),
    ("G-9", "Ben", 105, "fail", "G6", "It is remote, and you chose in person only."),
    ("G-10", "Kim", 101, "fail", "G6", "It is 27.6 miles away, farther than the 10 miles you chose."),
    ("G-11", "Tom", 101, "undecided", "G1", ""),
    ("G-12", "Lou", 111, "undecided", "G3", ""),
    ("G-13", "Zed", 101, "undecided", "G6", ""),
    ("G-14", "Tom", 104, "fail", "G2", "It needs “Comfortable with outdoor work”, which your profile doesn’t list."),
    ("G-15", "Jordan", 107, "closed", "G5", ""),
    ("G-16", "Jordan", 112, "closed", "G5", ""),
    ("G-17", "Jordan", 113, "closed", "G5", ""),
    ("G-18", "Jordan", 114, "closed", "G5", ""),
    ("G-19", "Zoe (born Nov 21)", 110, "pass", "", ""),
    ("G-20", "Zoe (born Nov 22)", 110, "fail", "G1", "You must be at least 21 to join this one. It starts on November 21."),
]
p("### G. Gate cases")
p(row("Case", "PCC Connect", "Opportunity", "Result", "Gate", "Reason shown"))
p(row(*(["---"] * 6)))
for code, name, oid, st, g, text in GATE_CASES:
    s2, g2, t2, _ = M.gates(VB[name], OP[oid], ZIPS, TODAY)
    assert (s2, g2, t2) == (st, g, text), (code, s2, g2, t2)
    p(row(code, name, f"OP{oid}", st, g, text or "—"))
p()

# G1 and G2 both fail: the first gate in order is shown
s2, g2, t2, _ = M.gates(VB["Sam"], OP[110], ZIPS, TODAY)
assert g2 == "G1" and t2.startswith("You must be at least 21")
p(f"Sam vs OP110 fails G1 and G2 (no driver's license); the first gate in order is shown: {t2}")

# multi-day wording
multi = O(id=120, title="Weekend Retreat Staffing", role="Event support", start=dt("2026-11-13 17:00"),
          end=dt("2026-11-15 12:00"), created_at="2026-10-31T11:00:00", **RIVER)
st, g, t, _ = M.gates(V(id=90, first_name="Fay", created_at="x", days={"fri"}, times={"morning"}), multi, ZIPS, TODAY)
assert (st, g) == ("fail", "G4") and t == "It runs from Friday 5:00 pm to Sunday 12:00 pm, outside the times of day you chose.", t
p(f"Multi-day wording: {t}")
p()

# three missing items wording
many = O(id=121, title="Many Needs", role="Hands-on labor", start=dt("2026-11-14 09:00"), end=dt("2026-11-14 13:00"),
         required={"CPA", "Accounting or bookkeeping", "Legal knowledge", "Licensed attorney"},
         created_at="2026-10-31T12:00:00", **RIVER)
st, g, t, _ = M.gates(VB["Sam"], many, ZIPS, TODAY)
p(f"Four missing items wording: {t}")
assert t == "It needs “Accounting or bookkeeping”, “CPA” and 2 more, which your profile doesn’t list.", t
p()

# ties on the PCC Connect's list
tie_order = [s["o"].id for s in M.PCC Connect_list(JORDAN, OPS, ZIPS, W, frozenset(), TODAY)[0]]
assert tie_order == [101, 111, 102, 109, 108, 103, 105], tie_order

# the hidden list follows the same order as the ranked list's ties: earlier posting time, then lower id
early = O(id=130, title="Early Tuesday Shift", role="Event support", start=dt("2026-11-17 18:00"),
          end=dt("2026-11-17 20:00"), created_at="2026-10-01T08:00:00", **RIVER)
hid2 = M.PCC Connect_list(JORDAN, OPS + [early], ZIPS, W, frozenset(), TODAY)[1]
assert [h[0] for h in hid2] == [130, 104, 106, 110], hid2

# two shared causes: plural sentence, first two alphabetically
two = O(id=131, title="Two Causes Day", role="Event support", start=dt("2026-11-14 09:00"), end=dt("2026-11-14 13:00"),
        created_at="2026-10-31T13:00:00", org="Double Cause Org", org_causes={HUNGER, YOUTH, "Arts and culture"}, zip="00001")
sh2, _, _ = M.PCC Connect_list(JORDAN, [two], ZIPS, W, frozenset(), TODAY)
assert len(sh2) == 1 and "It supports causes you chose: Hunger and food security, Youth and education." in sh2[0]["reasons"], sh2[0]["reasons"]

# pairs that already have a record: evaluated on their own, the 'new' half of G5 is not applied
p("### OLR. Pairs that already have a record (OP101)")
p(row("PCC Connect", "Result", "Gate", "Score", "Label", "What the organization sees"))
p(row(*(["---"] * 6)))
ana = M.evaluate_pair(VB["Ana"], OP[101], ZIPS, W, TODAY)
assert ana["status"] == "pass" and ana["t"] == 700 and M.label(ana["t"]) == "Good"
p(row("Ana (expressed interest)", "pass", "", M.fmt_tenths(ana["t"]), M.label(ana["t"]), "Shown, marked as interested"))
nora = M.evaluate_pair(VB["Nora"], OP[101], ZIPS, W, TODAY)
assert nora["status"] == "fail" and nora["gate"] == "G4" and nora["t"] is None
p(row("Nora (expressed interest, then changed her season)", "fail", "G4", "—", "—", "Not shown (Table D-5)"))
tom = M.evaluate_pair(VB["Tom"], OP[101], ZIPS, W, TODAY)
assert tom["status"] == "undecided" and tom["gate"] == "G1"
p(row("Tom (expressed interest, no date of birth)", "undecided", "G1", "—", "—", "Not shown, cannot be accepted"))
bad = M.evaluate_pair(VB["Ana"], OP[107], ZIPS, W, TODAY)
assert bad["status"] == "closed"
p(row("Ana at OP107 (no spot left)", "closed", "G5", "—", "—", "Not shown"))
p()
# the same pair gives the same score in every entry point
assert M.evaluate_pair(JORDAN, OP[101], ZIPS, W, TODAY)["t"] == 822
assert M.evaluate_pair(VB["Luis"], OP[101], ZIPS, W, TODAY)["t"] == 986

# ------------------------------------------------------------------ float traps
p("### Binary rounding traps (Python's round on a float)")
for x in (69.85, 81.25, 70.25, 84.85):
    p(f"round({x}, 1) = {round(x, 1)}")
p()

if len(sys.argv) > 1:
    open(sys.argv[1], "w").write("\n".join(OUT))
print("\n".join(OUT))
print("\nALL ASSERTIONS PASSED")
