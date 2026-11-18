"""Load a bounded, privacy-limited snapshot for the pure matching engine."""
from dataclasses import dataclass
from datetime import date, datetime
import json
from zoneinfo import ZoneInfo

from . import matching
from .db import get_db


EASTERN = ZoneInfo("America/New_York")


@dataclass
class MatchWorld:
    volunteers: list
    opportunities: list
    zips: dict
    weights: dict
    volunteer_details: dict
    opportunity_details: dict
    today: date


def eastern_today():
    return datetime.now(EASTERN).date()


def _created(value):
    return (value or "")[:19]


def load_world(today=None):
    """Build all match inputs with a fixed number of queries, independent of pair count."""
    db = get_db()
    today = today or eastern_today()

    vol_rows = db.execute(
        "SELECT v.*,u.email_verified_at,u.first_name AS account_first_name "
        "FROM v_match_volunteers v JOIN users u ON u.id=v.volunteer_id "
        "WHERE u.email_verified_at IS NOT NULL ORDER BY v.volunteer_id"
    ).fetchall()
    vol_ids = [row["volunteer_id"] for row in vol_rows]
    vol_terms = {}
    if vol_ids:
        placeholders = ",".join("?" for _ in vol_ids)
        rows = db.execute(
            f"SELECT p.user_id,t.kind,t.name FROM profile_terms p JOIN terms t ON t.id=p.term_id "
            f"WHERE p.user_id IN ({placeholders}) AND t.is_active=1",
            vol_ids,
        ).fetchall()
        for row in rows:
            vol_terms.setdefault(row["user_id"], {"skill": set(), "cause": set(), "role": set()})
            vol_terms[row["user_id"]][row["kind"]].add(row["name"])
        note_rows = db.execute(
            f"SELECT volunteer_id,credentials_note,availability_note FROM v_volunteer_cards "
            f"WHERE volunteer_id IN ({placeholders})", vol_ids).fetchall()
        notes = {row["volunteer_id"]: {"credentials_note": row["credentials_note"],
                                       "availability_note": row["availability_note"]} for row in note_rows}
    else:
        rows = []
        notes = {}

    volunteers = []
    volunteer_details = {}
    for row in vol_rows:
        terms = vol_terms.get(row["volunteer_id"], {"skill": set(), "cause": set(), "role": set()})
        birth = date.fromisoformat(row["birth_date"]) if row["birth_date"] else None
        volunteers.append(matching.Volunteer(
            id=row["volunteer_id"], first_name=row["first_name"], created_at=_created(row["created_at"]),
            birth_date=birth, zip=row["zip_code"], days=set(json.loads(row["days"] or "[]")),
            times=set(json.loads(row["times"] or "[]")),
            commitments=set(json.loads(row["commitments"] or "[]")),
            season=row["seasonality"], fmt=row["format"], travel=row["travel_miles"],
            consent=row["background_check_consent"], skills=terms["skill"], causes=terms["cause"], roles=terms["role"],
        ))
        volunteer_details[row["volunteer_id"]] = {**dict(row), **notes.get(row["volunteer_id"], {})}

    opp_rows = db.execute(
        "SELECT o.* FROM v_match_opportunities o JOIN users u ON u.id=o.organization_id "
        "WHERE u.email_verified_at IS NOT NULL ORDER BY o.opportunity_id"
    ).fetchall()
    opp_ids = [row["opportunity_id"] for row in opp_rows]
    opp_terms = {}
    if opp_ids:
        placeholders = ",".join("?" for _ in opp_ids)
        rows = db.execute(
            f"SELECT ot.opportunity_id,ot.is_required,t.name FROM opportunity_terms ot "
            f"JOIN terms t ON t.id=ot.term_id WHERE ot.opportunity_id IN ({placeholders}) AND t.is_active=1",
            opp_ids,
        ).fetchall()
        for row in rows:
            item = opp_terms.setdefault(row["opportunity_id"], {"required": set(), "preferred": set()})
            item["required" if row["is_required"] else "preferred"].add(row["name"])
    else:
        rows = []

    org_ids = sorted({row["organization_id"] for row in opp_rows})
    org_causes_by_org = {}
    if org_ids:
        placeholders = ",".join("?" for _ in org_ids)
        rows = db.execute(
            f"SELECT p.user_id,t.name FROM profile_terms p JOIN terms t ON t.id=p.term_id "
            f"WHERE p.user_id IN ({placeholders}) AND t.kind='cause' AND t.is_active=1", org_ids).fetchall()
        for row in rows:
            org_causes_by_org.setdefault(row["user_id"], set()).add(row["name"])

    opportunities = []
    opportunity_details = {}
    for row in opp_rows:
        term_data = opp_terms.get(row["opportunity_id"], {"required": set(), "preferred": set()})
        start = datetime.fromisoformat(row["start_at"])
        end = datetime.fromisoformat(row["end_at"])
        expires = date.fromisoformat(row["expires_on"]) if row["expires_on"] else None
        opportunities.append(matching.Opportunity(
            id=row["opportunity_id"], title=row["title"], org=row["org_name"],
            org_causes=org_causes_by_org.get(row["organization_id"], set()),
            role=row["role_name"], commitment=row["commitment"], start=start, end=end,
            zip=row["zip_code"], work_mode=row["work_mode"], min_age=row["min_age"],
            background_check=row["background_check"], required=term_data["required"],
            preferred=term_data["preferred"], created_at=_created(row["created_at"]),
            spots_left=row["spots_left"], status=row["status"], org_approved=bool(row["org_approved"]),
            expires_on=expires, recurrence=row["recurrence"],
        ))
        opportunity_details[row["opportunity_id"]] = dict(row)

    zip_rows = db.execute("SELECT zip_code,latitude,longitude FROM zip_centroids").fetchall()
    zips = {row["zip_code"]: (row["latitude"], row["longitude"]) for row in zip_rows}
    weights = {row["criterion"]: row["weight"] for row in db.execute(
        "SELECT criterion,weight FROM matching_rules WHERE is_active=1").fetchall()}
    return MatchWorld(volunteers, opportunities, zips, weights, volunteer_details,
                      opportunity_details, today)


def answered_for_volunteer(user_id):
    rows = get_db().execute("SELECT opportunity_id FROM interests WHERE volunteer_id=?", (user_id,)).fetchall()
    return {row["opportunity_id"] for row in rows}


def answered_for_opportunity(opportunity_id):
    rows = get_db().execute("SELECT volunteer_id FROM interests WHERE opportunity_id=?", (opportunity_id,)).fetchall()
    return {row["volunteer_id"] for row in rows}

