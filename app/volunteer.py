"""Volunteer discovery, saved items, match review, and private profile screens."""
import json
from datetime import datetime
from zoneinfo import ZoneInfo

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from . import matching
from .connections import ActionError, volunteer_response
from .db import get_db, iso, q, q1, run
from .hooks import role_required
from .match_data import (answered_for_opportunity, answered_for_volunteer, eastern_today,
                         load_world)

bp = Blueprint("volunteer", __name__)

DAY_NAMES = {"mon": "Monday", "tue": "Tuesday", "wed": "Wednesday", "thu": "Thursday",
             "fri": "Friday", "sat": "Saturday", "sun": "Sunday"}
TIME_NAMES = {"morning": "morning", "afternoon": "afternoon", "evening": "evening"}
SEASON_NAMES = {"year_round": "all year", "school_year": "during the school year",
                "summer": "during the summer", "specific": "on specific dates"}
COMMIT_NAMES = {"one_time": "One-time event", "short_term": "Short-term project", "ongoing": "Ongoing role"}
ROLE_TAGS = {"on_site": "On-site", "hybrid": "Hybrid", "remote": "Remote"}


def _volunteer_snapshot(uid):
    world = load_world()
    volunteer = next((v for v in world.volunteers if v.id == uid), None)
    return world, volunteer


def _stamp(dt):
    day = f"{dt.day}"
    return f"{dt:%A, %B} {day}, {matching.hm(dt)}"


def _reason_card(card):
    opportunity = card["o"]
    detail = card["detail"]
    result = {
        "id": opportunity.id, "title": opportunity.title, "org": opportunity.org,
        "mission": detail.get("org_mission", ""), "logo": detail.get("org_logo", ""),
        "description": detail.get("description", ""), "start": _stamp(opportunity.start),
        "end": matching.hm(opportunity.end), "repeat": opportunity.recurrence == "weekly",
        "expires_on": detail.get("expires_on"), "city": detail.get("city", ""),
        "work_mode": ROLE_TAGS.get(opportunity.work_mode, opportunity.work_mode),
        "spots_left": opportunity.spots_left, "spots": detail.get("spots", opportunity.spots_left),
        "status": opportunity.status, "required": sorted(opportunity.required, key=str.casefold),
        "preferred": sorted(opportunity.preferred, key=str.casefold),
        "commitment": COMMIT_NAMES.get(opportunity.commitment, opportunity.commitment),
        "background_check": bool(opportunity.background_check), "t": card["t"],
        "score": matching.fmt_tenths(card["t"]) if card["t"] is not None else None,
        "label": matching.label(card["t"]) if card["t"] is not None else None,
        "reasons": card.get("reasons", []), "fits": card.get("f", {}),
        "miles": card.get("miles"), "role": opportunity.role,
    }
    return result


def _volunteer_results(uid):
    world, volunteer = _volunteer_snapshot(uid)
    if volunteer is None:
        return world, None, [], [], []
    shown, hidden, need_profile = matching.volunteer_list(
        volunteer, world.opportunities, world.zips, world.weights,
        answered=answered_for_volunteer(uid), today=world.today)
    cards = []
    for result in shown:
        detail = world.opportunity_details.get(result["o"].id, {})
        cards.append(_reason_card({**result, "detail": detail}))
    return world, volunteer, cards, hidden, need_profile


def volunteer_dashboard_data(uid):
    world, volunteer, cards, _hidden, need_profile = _volunteer_results(uid)
    saved = q1("SELECT COUNT(*) AS n FROM saved_opportunities WHERE volunteer_id=?", (uid,))["n"]
    waiting = q1("SELECT COUNT(*) AS n FROM interests WHERE volunteer_id=? AND decision_status='pending'",
                 (uid,))["n"]
    connected = q1("SELECT COUNT(*) AS n FROM connections c JOIN interests i ON i.id=c.interest_id "
                   "WHERE i.volunteer_id=? AND c.status='confirmed'", (uid,))["n"]
    return {"matches": len(cards), "saved": saved, "waiting": waiting, "connected": connected,
            "need_profile": bool(need_profile), "greeting": _greeting()}


def _greeting():
    hour = datetime.now(ZoneInfo("America/New_York")).hour
    return "morning" if hour < 12 else "afternoon" if hour < 17 else "evening"


@bp.route("/volunteer/discover")
@role_required("volunteer")
def discover():
    world, volunteer, cards, hidden, need_profile = _volunteer_results(g.user["id"])
    n = request.args.get("n", "1")
    try:
        position = int(n)
    except (TypeError, ValueError):
        position = 1
    position = min(max(position, 1), max(1, len(cards)))
    current = cards[position - 1] if cards else None
    saved = {row["opportunity_id"] for row in q("SELECT opportunity_id FROM saved_opportunities WHERE volunteer_id=?",
                                                  (g.user["id"],))}
    if current:
        current["saved"] = current["id"] in saved
        current["fits"] = {key: matching.fmt_fit(value) for key, value in current["fits"].items()} if current["t"] is not None else {}
    return render_template("volunteer/discover.html", current=current, position=position, total=len(cards),
                           hidden=hidden, needs_profile=need_profile, weights=world.weights,
                           weights_valid=matching.weights_valid(world.weights),
                           weight_names={"skills": "Skill overlap", "role_type": "Role-type willingness",
                                         "cause": "Cause interest", "schedule": "Schedule availability",
                                         "commitment": "Commitment level", "distance": "Distance"})


def _pair_for_response(opp_id):
    world, volunteer = _volunteer_snapshot(g.user["id"])
    opportunity = next((o for o in world.opportunities if o.id == opp_id), None)
    if volunteer is None or opportunity is None:
        return world, None
    return world, matching.evaluate_pair(volunteer, opportunity, world.zips, world.weights, world.today)


def _response_failure(result):
    if not g.user["email_verified_at"]:
        return "Confirm your email first."
    if result is None:
        return "This opportunity is no longer available."
    if result["status"] == "closed":
        if result["gate"] == "G5":
            return "This opportunity is no longer available."
    if result["status"] != "pass":
        return "This opportunity is no longer available."
    if result["miles"] is None and result["f"] is None:
        return "This opportunity is no longer available."
    return None


@bp.route("/volunteer/opportunities/<int:opp_id>/interest", methods=["POST"])
@role_required("volunteer")
def express_interest(opp_id):
    try:
        state = volunteer_response(g.user["id"], opp_id, "interested")
    except ActionError as exc:
        flash(exc.message, "error")
        return redirect(url_for("volunteer.discover"))
    if state == "connected":
        interest = q1("SELECT id FROM interests WHERE volunteer_id=? AND opportunity_id=?", (g.user["id"], opp_id))
        return redirect(url_for("connections.volunteer_detail", interest_id=interest["id"]))
    flash("Thanks. We’ll tell the organization." if state == "pending" else
          "This response was already recorded.", "success")
    return redirect(url_for("volunteer.discover", n=request.form.get("n", "1")))


@bp.route("/volunteer/opportunities/<int:opp_id>/not-for-me", methods=["POST"])
@role_required("volunteer")
def decline(opp_id):
    try:
        state = volunteer_response(g.user["id"], opp_id, "declined")
    except ActionError as exc:
        flash(exc.message, "error")
        return redirect(url_for("volunteer.discover"))
    flash("Okay, we won’t show this one again." if state == "declined" else
          "This response was already recorded.", "success")
    return redirect(url_for("volunteer.discover", n=request.form.get("n", "1")))


@bp.route("/volunteer/opportunities/<int:opp_id>/save", methods=["POST"])
@role_required("volunteer")
def save(opp_id):
    _world, result = _pair_for_response(opp_id)
    failure = _response_failure(result)
    if failure:
        flash(failure, "error")
        return redirect(url_for("volunteer.discover"))
    db = get_db()
    with db:
        db.execute("INSERT OR IGNORE INTO saved_opportunities(volunteer_id,opportunity_id,saved_at) VALUES(?,?,?)",
                   (g.user["id"], opp_id, iso()))
    flash("Saved.", "success")
    return redirect(url_for("volunteer.discover", n=request.form.get("n", "1")))


@bp.route("/volunteer/opportunities/<int:opp_id>/unsave", methods=["POST"])
@role_required("volunteer")
def unsave(opp_id):
    run("DELETE FROM saved_opportunities WHERE volunteer_id=? AND opportunity_id=?", (g.user["id"], opp_id))
    flash("Removed from saved.", "success")
    return redirect(request.referrer if request.referrer and request.referrer.startswith("/") else url_for("volunteer.saved"))


def _saved_items(uid):
    world = load_world()
    all_opportunities = {o.id: o for o in world.opportunities}
    saved_rows = q("SELECT s.opportunity_id,o.title,o.status,o.deleted_at FROM saved_opportunities s "
                   "LEFT JOIN opportunities o ON o.id=s.opportunity_id WHERE s.volunteer_id=? ORDER BY s.saved_at DESC",
                   (uid,))
    items = []
    volunteer = next((v for v in world.volunteers if v.id == uid), None)
    for row in saved_rows:
        o = all_opportunities.get(row["opportunity_id"])
        if not o or row["deleted_at"]:
            items.append({"id": row["opportunity_id"], "title": row["title"] or "Removed opportunity",
                          "status": "Removed", "open": False, "score": None})
            continue
        status = o.status.title()
        result = matching.evaluate_pair(volunteer, o, world.zips, world.weights, world.today) if volunteer else None
        open_item = bool(status == "Active" and result and result["status"] == "pass")
        if status == "Active" and not open_item:
            status = "No longer a match"
        detail = world.opportunity_details[o.id]
        items.append({"id": o.id, "title": o.title, "org": o.org, "status": "Open" if open_item else status,
                      "open": open_item, "score": matching.fmt_tenths(result["t"]) if open_item and result["t"] is not None else None,
                      "label": matching.label(result["t"]) if open_item and result["t"] is not None else None,
                      "when": _stamp(o.start), "city": detail.get("city", ""),
                      "score_unavailable": bool(open_item and result["t"] is None)})
    return items


@bp.route("/volunteer/saved")
@role_required("volunteer")
def saved():
    return render_template("volunteer/saved.html", items=_saved_items(g.user["id"]))


@bp.route("/volunteer/profile")
@role_required("volunteer")
def profile():
    from .profiles import picked_terms, volunteer_progress

    uid = g.user["id"]
    p, done, _ready = volunteer_progress(uid)
    sections = {
        "causes": picked_terms(uid, "cause"), "roles": picked_terms(uid, "role"),
        "skills": picked_terms(uid, "skill"),
    }
    skills_by_category = {}
    for term in sections["skills"]:
        skills_by_category.setdefault(term["category"], []).append(term["name"])
    points = 20 * sum((bool(p["birth_date"] and p["city"] and p["zip_code"]), bool(sections["causes"]),
                       bool(sections["roles"]), bool(sections["skills"] or p["credentials_note"]),
                       bool(json.loads(p["days"]) and json.loads(p["commitments"]))))
    return render_template("volunteer/profile.html", p=p, done=done, sections=sections,
                           skills_by_category=skills_by_category, percent=points,
                           days=json.loads(p["days"]), times=json.loads(p["times"]),
                           commitments=json.loads(p["commitments"]), season=SEASON_NAMES.get(p["seasonality"], ""),
                           format=ROLE_TAGS.get(p["format"], p["format"]))


@bp.route("/volunteer/hidden")
@role_required("volunteer")
def hidden():
    _world, _volunteer, _cards, hidden_rows, _need_profile = _volunteer_results(g.user["id"])
    entries = [{"title": row[1], "org": row[2], "gate": row[3], "reason": row[4],
                "edit": {"G2": "can", "G3": "willing", "G4": "when", "G6": "when"}.get(row[3])}
               for row in hidden_rows]
    return render_template("volunteer/hidden.html", entries=entries)


def _organization_cards(opportunity_id):
    world = load_world()
    opportunity = next((o for o in world.opportunities if o.id == opportunity_id), None)
    if opportunity is None:
        return world, None, [], 0, 0, ""
    answered = answered_for_opportunity(opportunity_id)
    suggested, _absent = matching.organization_list(opportunity, world.volunteers, world.zips, world.weights,
                                                     answered=answered, today=world.today)
    pending_rows = q("SELECT volunteer_id,decision_status,initiated_by FROM interests WHERE opportunity_id=? "
                     "AND decision_status='pending' AND initiated_by='volunteer'", (opportunity_id,))
    pending = []
    for row in pending_rows:
        v = next((person for person in world.volunteers if person.id == row["volunteer_id"]), None)
        if v is None:
            continue
        result = matching.evaluate_pair(v, opportunity, world.zips, world.weights, world.today)
        if result["status"] == "pass":
            pending.append(dict(v=v, t=result["t"], f=result["f"], miles=result["miles"], interested=True))
    suggestions = [dict(**item, interested=False) for item in suggested]
    merged = pending + suggestions
    merged.sort(key=lambda item: (item["t"] is None, -(item["t"] or 0), item["v"].created_at, item["v"].id))
    cards = []
    for item in merged:
        v = item["v"]
        detail = world.volunteer_details[v.id]
        skills = sorted(v.skills, key=str.casefold)
        days = [DAY_NAMES[d] for d in ("mon", "tue", "wed", "thu", "fri", "sat", "sun") if d in v.days]
        times = [TIME_NAMES[d] for d in ("morning", "afternoon", "evening") if d in v.times]
        cards.append({"id": v.id, "first_name": v.first_name, "city": detail.get("city", ""),
                      "t": item["t"], "score": matching.fmt_tenths(item["t"]) if item["t"] is not None else None,
                      "label": matching.label(item["t"]) if item["t"] is not None else None,
                      "skills": skills[:8], "all_skills": skills, "more_skills": max(0, len(skills)-8),
                      "causes": sorted(v.causes, key=str.casefold), "roles": sorted(v.roles, key=str.casefold),
                      "days": days, "times": times, "season": SEASON_NAMES.get(v.season, ""),
                      "commitments": [COMMIT_NAMES[c] for c in ("one_time", "short_term", "ongoing") if c in v.commitments],
                      "credentials_note": detail.get("credentials_note", ""),
                      "availability_note": detail.get("availability_note", ""), "interested": item["interested"]})
    asked = sum(card["interested"] for card in cards)
    suggested_count = len(cards) - asked
    return world, opportunity, cards, asked, suggested_count, ""


@bp.route("/organization/review")
@role_required("organization")
def review():
    org = q1("SELECT status FROM organization_profiles WHERE user_id=?", (g.user["id"],))
    if not org or org["status"] != "approved":
        flash("Your organization is waiting for PCC approval.", "error")
        return redirect(url_for("profiles.organization_home"))
    options = q("SELECT o.id,o.title,o.status,COUNT(CASE WHEN i.decision_status='pending' THEN 1 END) AS waiting "
                 "FROM opportunities o LEFT JOIN interests i ON i.opportunity_id=o.id "
                 "WHERE o.organization_id=? AND o.deleted_at IS NULL AND o.status='active' GROUP BY o.id "
                 "ORDER BY waiting DESC,o.created_at DESC", (g.user["id"],))
    selected = request.args.get("opportunity", type=int)
    if selected is None and options:
        selected = options[0]["id"]
    if selected is None:
        return render_template("volunteer/review.html", options=options, opportunity=None, cards=[],
                               asked=0, suggested=0, status_message="No volunteers match yet. We will tell you when one does.")
    row = q1("SELECT id,organization_id,status,title FROM opportunities WHERE id=? AND deleted_at IS NULL", (selected,))
    if row is None:
        abort(404)
    if row["organization_id"] != g.user["id"]:
        abort(403)
    if row["status"] != "active":
        return render_template("volunteer/review.html", options=options, opportunity=row, cards=[],
                               asked=0, suggested=0,
                               status_message=f"This opportunity is {row['status']}, so volunteers can’t be reviewed for it.")
    world, opportunity, cards, asked, suggested, _ = _organization_cards(selected)
    status_message = "" if cards else "No volunteers match yet. We will tell you when one does."
    return render_template("volunteer/review.html", options=options, opportunity=row, cards=cards,
                           asked=asked, suggested=suggested, status_message=status_message)

