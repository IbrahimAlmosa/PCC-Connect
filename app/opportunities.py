"""Organization opportunity forms, ownership checks, and state changes."""
import secrets
import sqlite3
from datetime import date, datetime

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from . import forms
from .db import get_db, iso, q, q1, run
from .hooks import role_required
from .profiles import group_by_category
from .textcheck import find_contact

bp = Blueprint("opportunities", __name__, url_prefix="/organization/opportunities")

COMMITMENTS = {"one_time", "short_term", "ongoing"}
WORK_MODES = {"on_site", "hybrid", "remote"}


def _org():
    org = q1("SELECT * FROM organization_profiles WHERE user_id = ?", (g.user["id"],))
    if org is None or org["status"] != "approved":
        flash("Your organization is waiting for PCC approval.", "error")
        return None
    return org


def _owned(opp_id):
    opportunity = q1("SELECT * FROM opportunities WHERE id = ?", (opp_id,))
    if opportunity is None:
        abort(404)
    if opportunity["organization_id"] != g.user["id"]:
        abort(403)
    if opportunity["deleted_at"]:
        abort(404)
    return opportunity


def _is_expired(opportunity):
    if opportunity["status"] == "expired":
        return True
    if opportunity["expires_on"] and opportunity["expires_on"] < date.today().isoformat():
        return True
    return (opportunity["recurrence"] == "none"
            and opportunity["end_at"] < datetime.now().isoformat(timespec="seconds"))


def _active_terms(kind):
    return q("SELECT * FROM terms WHERE kind = 'skill' AND is_active = 1 "
             "ORDER BY CASE category WHEN 'Professional' THEN 0 WHEN 'Credentials' THEN 1 "
             "WHEN 'Languages' THEN 2 WHEN 'Physical' THEN 3 ELSE 4 END, sort, name")


def _form_values(row=None):
    row = row or {}
    return {
        "title": row.get("title", ""), "description": row.get("description", ""),
        "role_term_id": str(row.get("role_term_id", "")),
        "commitment": row.get("commitment", "one_time"),
        "start_at": row.get("start_at", ""), "end_at": row.get("end_at", ""),
        "recurrence": row.get("recurrence", "none"), "city": row.get("city", ""),
        "zip_code": row.get("zip_code", ""), "street_address": row.get("street_address", ""),
        "share_address": bool(row.get("share_address", 0)),
        "work_mode": row.get("work_mode", "on_site"), "spots": str(row.get("spots", 1)),
        "min_age": str(row.get("min_age", 18)), "background_check": bool(row.get("background_check", 0)),
        "expires_on": row.get("expires_on", ""),
    }


def _term_choices():
    roles = q("SELECT id, name FROM terms WHERE kind = 'role' AND is_active = 1 ORDER BY sort, name")
    skills = _active_terms("skill")
    return roles, skills, group_by_category(skills)


def _render_form(mode, values, errors=None, opportunity=None, selected=None):
    roles, skills, categories = _term_choices()
    causes = ", ".join(row["name"] for row in q(
        "SELECT t.name FROM profile_terms p JOIN terms t ON t.id=p.term_id "
        "WHERE p.user_id=? AND t.kind='cause' AND t.is_active=1 ORDER BY t.sort,t.name", (g.user["id"],)))
    if selected is None:
        selected = {}
    errors = errors or {}
    return render_template("opportunities/form.html", mode=mode, values=values, errors=errors,
                           roles=roles, skills=skills, categories=categories, selected=selected,
                           opportunity=opportunity, causes=causes), (400 if errors else 200)


def _validate(form, existing=None):
    errors = {}
    values = {
        "title": forms.text(form, "title", 120),
        "description": forms.text(form, "description", 1000),
        "role_term_id": form.get("role_term_id", ""),
        "commitment": form.get("commitment", ""),
        "start_at": form.get("start_at", ""), "end_at": form.get("end_at", ""),
        "recurrence": form.get("recurrence", "none"), "city": forms.text(form, "city", 80),
        "zip_code": forms.text(form, "zip_code", 5),
        "street_address": forms.text(form, "street_address", 250),
        "share_address": form.get("share_address") == "1",
        "work_mode": form.get("work_mode", ""), "spots": form.get("spots", ""),
        "min_age": form.get("min_age", "18"), "background_check": form.get("background_check") == "1",
        "expires_on": form.get("expires_on", ""),
    }
    if not values["title"]:
        errors["title"] = "Enter a title."
    if len(form.get("title", "")) > 120:
        errors["title"] = "Title must be 120 characters or fewer."
    if not values["description"]:
        errors["description"] = "Describe what volunteers will do."
    if len(form.get("description", "")) > 1000:
        errors["description"] = "Description must be 1,000 characters or fewer."
    for name in ("title", "description"):
        if find_contact(values[name]):
            errors[name] = ("Take out the email address, phone number or link. Volunteers get your contact "
                            "details after you connect.")

    valid_roles = {str(row["id"]) for row in q("SELECT id FROM terms WHERE kind = 'role' AND is_active = 1")}
    if values["role_term_id"] not in valid_roles:
        errors["role_term_id"] = "Choose a kind of help."
    if values["commitment"] not in COMMITMENTS:
        errors["commitment"] = "Choose a time commitment."
    if values["recurrence"] not in ("none", "weekly"):
        errors["recurrence"] = "Choose whether this opportunity repeats."
    if values["work_mode"] not in WORK_MODES:
        errors["work_mode"] = "Choose where the opportunity takes place."
    if not values["city"]:
        errors["city"] = "Enter a city or town."
    if len(form.get("city", "")) > 80:
        errors["city"] = "City or town must be 80 characters or fewer."
    if values["work_mode"] != "remote" and not values["zip_code"]:
        errors["zip_code"] = "Enter a ZIP code for an on-site or hybrid opportunity."
    elif values["zip_code"]:
        forms.check_zip(errors, "zip_code", values["zip_code"])
        if not errors.get("zip_code") and not q1("SELECT 1 FROM zip_centroids WHERE zip_code = ?", (values["zip_code"],)):
            errors["zip_code"] = "We couldn’t find that ZIP code. Check it or call PCC."

    start_at = end_at = None
    for name, value in (("start_at", values["start_at"]), ("end_at", values["end_at"])):
        try:
            parsed = datetime.strptime(value, "%Y-%m-%dT%H:%M")
            if name == "start_at":
                start_at = parsed
            else:
                end_at = parsed
        except (TypeError, ValueError):
            errors[name] = "Enter a valid date and time."
    if start_at and end_at and end_at <= start_at:
        errors["end_at"] = "End time must be after start time."
    if end_at and end_at.date() < date.today():
        errors["end_at"] = "The end date cannot be in the past."
    if not values["expires_on"]:
        errors["expires_on"] = "Choose when to remove this opportunity."
    else:
        try:
            expiry = date.fromisoformat(values["expires_on"])
            if expiry < date.today():
                errors["expires_on"] = "The end date cannot be in the past."
            if start_at and values["recurrence"] == "weekly" and expiry < start_at.date():
                errors["expires_on"] = "The repeat end date cannot be before the first date."
        except ValueError:
            errors["expires_on"] = "Choose a valid end date."

    try:
        spots = int(values["spots"])
        if not 1 <= spots <= 999:
            raise ValueError
    except (TypeError, ValueError):
        errors["spots"] = "Enter between 1 and 999 volunteers."
        spots = 1
    try:
        min_age = int(values["min_age"])
        if not 18 <= min_age <= 99:
            raise ValueError
    except (TypeError, ValueError):
        errors["min_age"] = "Minimum age must be from 18 to 99."
        min_age = 18

    skills = _active_terms("skill")
    selections = {}
    for term in skills:
        selections[str(term["id"])] = form.get(f"skill_{term['id']}", "none")
        if selections[str(term["id"])] not in ("none", "preferred", "required"):
            errors["skills"] = "Choose Not needed, Nice to have, or Required for each skill."
    marked = [key for key, value in selections.items() if value in ("preferred", "required")]
    if len(marked) > 20:
        errors["skills"] = "Choose no more than 20 skills or credentials."
    values.update(start_at=values["start_at"], end_at=values["end_at"], spots=spots,
                  min_age=min_age, selections=selections)
    return values, errors, start_at, end_at


@bp.route("")
@role_required("organization")
def index():
    if _org() is None:
        return redirect(url_for("profiles.organization_home"))
    status_filter = request.args.get("status", "all")
    if status_filter not in ("all", "active", "paused", "filled", "expired"):
        status_filter = "all"
    rows = q("SELECT o.*, COALESCE(x.interested,0) AS interested, COALESCE(x.filled_count,0) AS filled_count "
             "FROM opportunities o LEFT JOIN (SELECT i.opportunity_id, "
             "SUM(CASE WHEN i.decision_status='pending' THEN 1 ELSE 0 END) AS interested, "
             "SUM(CASE WHEN c.status='confirmed' THEN 1 ELSE 0 END) AS filled_count "
             "FROM interests i LEFT JOIN connections c ON c.interest_id=i.id GROUP BY i.opportunity_id) x "
             "ON x.opportunity_id=o.id WHERE o.organization_id=? AND o.deleted_at IS NULL "
             "ORDER BY o.created_at DESC", (g.user["id"],))
    today = date.today().isoformat()
    opportunities = []
    for row in rows:
        item = dict(row)
        past_end = _is_expired(item)
        if past_end:
            item["display_status"] = "expired"
        else:
            item["display_status"] = item["status"]
        if status_filter == "all" or status_filter == item["display_status"]:
            opportunities.append(item)
    return render_template("opportunities/index.html", opportunities=opportunities,
                           status_filter=status_filter, now_date=today)


@bp.route("/new", methods=["GET", "POST"])
@role_required("organization")
def new():
    org = _org()
    if org is None:
        return redirect(url_for("profiles.organization_home"))
    errors = {}
    values = _form_values()
    values["submit_key"] = secrets.token_urlsafe(24)
    if request.method == "POST":
        values, errors, start_at, end_at = _validate(request.form)
        submit_key = request.form.get("submit_key", "")
        values["submit_key"] = submit_key
        existing = q1("SELECT id FROM opportunities WHERE submit_key = ?", (submit_key,)) if submit_key else None
        if existing:
            flash("Your opportunity is published.", "success")
            return redirect(url_for("opportunities.index"))
        if not submit_key:
            submit_key = secrets.token_urlsafe(24)
        if not errors:
            now = iso()
            db = get_db()
            try:
                with db:
                    cur = db.execute(
                        "INSERT INTO opportunities (organization_id,created_by,role_term_id,title,description,commitment,"
                        "start_at,end_at,recurrence,city,zip_code,street_address,share_address,work_mode,spots,min_age,"
                        "background_check,expires_on,status,submit_key,created_at,updated_at) "
                        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'active',?,?,?)",
                        (g.user["id"], g.user["id"], int(values["role_term_id"]), values["title"],
                         values["description"], values["commitment"], start_at.isoformat(timespec="minutes"),
                         end_at.isoformat(timespec="minutes"), values["recurrence"], values["city"],
                         values["zip_code"], values["street_address"], int(values["share_address"]),
                         values["work_mode"], values["spots"], values["min_age"],
                         int(request.form.get("background_check") == "1"), values["expires_on"],
                         submit_key, now, now),
                    )
                    for term_id, kind in ((int(term_id), kind) for term_id, kind in values["selections"].items()
                                          if kind in ("preferred", "required")):
                        db.execute("INSERT INTO opportunity_terms (opportunity_id,term_id,is_required) VALUES (?,?,?)",
                                   (cur.lastrowid, term_id, int(kind == "required")))
            except sqlite3.IntegrityError:
                errors["form"] = "We couldn’t save your opportunity. Please check the form and try again."
            else:
                flash("Your opportunity is published.", "success")
                from .notify import new_opportunity_matches
                new_opportunity_matches(cur.lastrowid)
                return redirect(url_for("opportunities.index"))
    return _render_form("new", values, errors)


@bp.route("/<int:opp_id>/edit", methods=["GET", "POST"])
@role_required("organization")
def edit(opp_id):
    if _org() is None:
        return redirect(url_for("profiles.organization_home"))
    opportunity = _owned(opp_id)
    if _is_expired(opportunity) or opportunity["status"] not in ("active", "paused"):
        status = "expired" if _is_expired(opportunity) else opportunity["status"]
        flash(f"This opportunity is {status}, so that action isn’t available.", "error")
        return redirect(url_for("opportunities.index"))
    existing_terms = {row["term_id"]: row["is_required"] for row in q(
        "SELECT term_id,is_required FROM opportunity_terms WHERE opportunity_id=?", (opp_id,))}
    values = _form_values(dict(opportunity))
    values["start_at"] = opportunity["start_at"][:16]
    values["end_at"] = opportunity["end_at"][:16]
    values["background_check"] = bool(opportunity["background_check"])
    selected = {str(row["term_id"]): "required" if row["is_required"] else "preferred"
                for row in q("SELECT term_id,is_required FROM opportunity_terms WHERE opportunity_id=?", (opp_id,))}
    errors = {}
    if request.method == "POST":
        values, errors, start_at, end_at = _validate(request.form, opportunity)
        if not errors:
            changed_schedule = any((opportunity[key] != values[value]) for key, value in (
                ("start_at", "start_at"), ("end_at", "end_at"), ("city", "city"),
                ("zip_code", "zip_code"), ("work_mode", "work_mode")))
            db = get_db()
            try:
                with db:
                    db.execute("UPDATE opportunities SET role_term_id=?,title=?,description=?,commitment=?,start_at=?,"
                               "end_at=?,recurrence=?,city=?,zip_code=?,street_address=?,share_address=?,work_mode=?,"
                               "spots=?,min_age=?,background_check=?,expires_on=?,updated_at=? WHERE id=?",
                               (int(values["role_term_id"]), values["title"], values["description"],
                                values["commitment"], start_at.isoformat(timespec="minutes"),
                                end_at.isoformat(timespec="minutes"), values["recurrence"], values["city"],
                                values["zip_code"], values["street_address"], int(values["share_address"]),
                                values["work_mode"], values["spots"], values["min_age"],
                                int(request.form.get("background_check") == "1"), values["expires_on"], iso(), opp_id))
                    db.execute("DELETE FROM opportunity_terms WHERE opportunity_id=?", (opp_id,))
                    db.executemany("INSERT INTO opportunity_terms(opportunity_id,term_id,is_required) VALUES (?,?,?)",
                                   [(opp_id, int(term_id), int(kind == "required"))
                                    for term_id, kind in values["selections"].items()
                                    if kind in ("preferred", "required")])
            except sqlite3.IntegrityError:
                errors["form"] = "We couldn’t save your changes. Please check the form and try again."
            else:
                flash("Your changes are saved.", "success")
                if changed_schedule:
                    from .notify import opportunity_changed
                    changed = "start time changed" if opportunity["start_at"] != start_at.isoformat(timespec="minutes") else "schedule or location changed"
                    opportunity_changed(opp_id, changed, iso())
                return redirect(url_for("opportunities.index"))
        selected = values.get("selections", selected)
    return _render_form("edit", values, errors, opportunity, selected)


@bp.route("/<int:opp_id>/copy", methods=["GET", "POST"])
@role_required("organization")
def copy(opp_id):
    if _org() is None:
        return redirect(url_for("profiles.organization_home"))
    original = _owned(opp_id)
    values = _form_values(dict(original))
    values["start_at"] = ""
    values["end_at"] = ""
    values["submit_key"] = secrets.token_urlsafe(24)
    selected = {str(row["term_id"]): "required" if row["is_required"] else "preferred"
                for row in q("SELECT term_id,is_required FROM opportunity_terms WHERE opportunity_id=?", (opp_id,))}
    errors = {}
    if request.method == "POST":
        values, errors, start_at, end_at = _validate(request.form)
        values["submit_key"] = request.form.get("submit_key", "")
        if not errors:
            # Copy uses the same one-time submit key semantics as a new opportunity.
            form = request.form
            submit_key = form.get("submit_key", "") or secrets.token_urlsafe(24)
            found = q1("SELECT id FROM opportunities WHERE submit_key=?", (submit_key,))
            if found:
                flash("Your opportunity is published.", "success")
                return redirect(url_for("opportunities.index"))
            now = iso()
            db = get_db()
            try:
                with db:
                    cur = db.execute(
                        "INSERT INTO opportunities (organization_id,created_by,role_term_id,title,description,commitment,"
                        "start_at,end_at,recurrence,city,zip_code,street_address,share_address,work_mode,spots,min_age,"
                        "background_check,expires_on,status,submit_key,created_at,updated_at) "
                        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'active',?,?,?)",
                        (g.user["id"], g.user["id"], int(values["role_term_id"]), values["title"], values["description"],
                         values["commitment"], start_at.isoformat(timespec="minutes"), end_at.isoformat(timespec="minutes"),
                         values["recurrence"], values["city"], values["zip_code"], values["street_address"],
                         int(values["share_address"]), values["work_mode"], values["spots"], values["min_age"],
                         int(form.get("background_check") == "1"), values["expires_on"], submit_key, now, now),
                    )
                    db.executemany("INSERT INTO opportunity_terms(opportunity_id,term_id,is_required) VALUES (?,?,?)",
                                   [(cur.lastrowid, int(term_id), int(kind == "required"))
                                    for term_id, kind in values["selections"].items()
                                    if kind in ("preferred", "required")])
            except sqlite3.IntegrityError:
                errors["form"] = "We couldn’t save your opportunity. Please check the form and try again."
            else:
                flash("Your opportunity is published.", "success")
                from .notify import new_opportunity_matches
                new_opportunity_matches(cur.lastrowid)
                return redirect(url_for("opportunities.index"))
        selected = values.get("selections", selected)
    return _render_form("copy", values, errors, original, selected)


@bp.route("/<int:opp_id>/<any(pause,resume,filled,reopen):action>", methods=["POST"])
@role_required("organization")
def change_status(opp_id, action):
    if _org() is None:
        return redirect(url_for("profiles.organization_home"))
    opportunity = _owned(opp_id)
    status = opportunity["status"]
    confirmed = q1("SELECT COUNT(*) AS n FROM connections c JOIN interests i ON i.id=c.interest_id "
                   "WHERE i.opportunity_id=? AND c.status='confirmed'", (opp_id,))["n"]
    end_passed = _is_expired(opportunity)
    allowed = {"pause": status == "active" and not end_passed, "resume": status == "paused" and not end_passed,
               "filled": status in ("active", "paused") and not end_passed,
               "reopen": status == "filled" and opportunity["spots"] > confirmed and not end_passed}
    target = {"pause": "paused", "resume": "active", "filled": "filled", "reopen": "active"}.get(action)
    if target is None:
        abort(404)
    if not allowed[action]:
        display_status = "expired" if end_passed else status
        flash(f"This opportunity is {display_status}, so that action isn’t available.", "error")
    else:
        run("UPDATE opportunities SET status=?,updated_at=? WHERE id=?", (target, iso(), opp_id))
        flash({"pause": f"{opportunity['title']} is paused.", "resume": f"{opportunity['title']} is active again.",
               "filled": f"{opportunity['title']} is marked filled.", "reopen": f"{opportunity['title']} is active again."}[action],
              "success")
    return redirect(url_for("opportunities.index"))


@bp.route("/<int:opp_id>/delete", methods=["GET", "POST"])
@role_required("organization")
def delete(opp_id):
    if _org() is None:
        return redirect(url_for("profiles.organization_home"))
    opportunity = _owned(opp_id)
    if request.method == "POST" and request.form.get("confirm") == "1":
        now = iso()
        db = get_db()
        with db:
            db.execute("UPDATE opportunities SET deleted_at=?,updated_at=? WHERE id=?", (now, now, opp_id))
            db.execute("UPDATE connections SET status='ended',ended_at=? WHERE status='confirmed' AND interest_id IN "
                       "(SELECT id FROM interests WHERE opportunity_id=?)", (now, opp_id))
        flash(f"{opportunity['title']} is deleted.", "success")
        return redirect(url_for("opportunities.index"))
    return render_template("opportunities/delete.html", opportunity=opportunity)
