"""Mutual interest, withdrawals, and privacy-gated connection views."""
from datetime import datetime

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from . import matching
from .db import get_db, iso, q, q1
from .hooks import role_required
from .match_data import load_world
from .notify import create_notice

bp = Blueprint("connections", __name__)


class ActionError(Exception):
    def __init__(self, message, status=400):
        self.message = message
        self.status = status


def _notice_party(user_id, code, event, title, line, opp_id, conn_id=None, email=None):
    create_notice(user_id, code, event, title, line, opportunity_id=opp_id,
                  connection_id=conn_id, email=email)


def _connection_notices(interest_id, now):
    row = q1("SELECT i.id,i.opportunity_id,c.id AS connection_id,v.id AS volunteer_id,"
             "v.first_name,org.user_id AS organization_id,org.name AS org_name,o.title,"
             "vu.email AS volunteer_email,vu.email_verified_at AS volunteer_verified,"
             "ou.email AS org_email,ou.email_verified_at AS org_verified,"
             "ou.first_name AS org_first FROM interests i JOIN opportunities o ON o.id=i.opportunity_id "
             "JOIN organization_profiles org ON org.user_id=o.organization_id "
             "JOIN users v ON v.id=i.volunteer_id JOIN users vu ON vu.id=v.id "
             "JOIN users ou ON ou.id=org.user_id JOIN connections c ON c.interest_id=i.id WHERE i.id=?",
             (interest_id,))
    if not row:
        return
    conn, opp, title = row["connection_id"], row["opportunity_id"], row["title"]
    _notice_party(row["volunteer_id"], "N3", f"conn{conn}", "You are connected",
                  f"You and {row['org_name']} are connected for {title}.", opp, conn,
                  (f"You are connected: {title}", f"Hello {row['first_name']}. You and {row['org_name']} are connected for {title}. Sign in to see contact details and the next steps: {url_for_external('connections.volunteer_connections')}"))
    _notice_party(row["organization_id"], "N3", f"conn{conn}", "You are connected",
                  f"You and {row['first_name']} are connected for {title}.", opp, conn,
                  (f"You are connected: {title}", f"Hello {row['org_first']}. You and {row['first_name']} are connected for {title}. Sign in to see contact details and the next steps: {url_for_external('connections.organization_connections')}"))


def url_for_external(endpoint):
    from flask import current_app
    from flask import url_for
    base = current_app.config.get("PUBLIC_BASE_URL", "").rstrip("/")
    path = url_for(endpoint)
    return f"{base}{path}" if base else path


def _interest_notice(code, interest_id):
    row = q1("SELECT i.volunteer_id,i.opportunity_id,i.initiated_by,v.first_name,o.title,"
             "o.organization_id,op.name AS org_name,vu.email AS volunteer_email,"
             "ou.email AS org_email FROM interests i JOIN users v ON v.id=i.volunteer_id "
             "JOIN users vu ON vu.id=v.id JOIN opportunities o ON o.id=i.opportunity_id "
             "JOIN organization_profiles op ON op.user_id=o.organization_id "
             "JOIN users ou ON ou.id=op.user_id WHERE i.id=?", (interest_id,))
    if not row:
        return
    if code == "N1":
        _notice_party(row["organization_id"], code,
                      f"opp{row['opportunity_id']}:vol{row['volunteer_id']}",
                      "A volunteer is interested",
                      f"{row['first_name']} is interested in {row['title']}.", row["opportunity_id"],
                      email=(f"{row['first_name']} is interested in {row['title']}",
                             f"Hello {row['org_name']}. {row['first_name']} expressed interest in {row['title']}. Sign in to review volunteers: {url_for_external('connections.organization_connections')}"))
    else:
        _notice_party(row["volunteer_id"], code, f"opp{row['opportunity_id']}",
                      f"{row['org_name']} is interested in you",
                      f"{row['org_name']} invited you to {row['title']}.", row["opportunity_id"],
                      email=(f"{row['org_name']} is interested in you",
                             f"Hello {row['first_name']}. {row['org_name']} expressed interest in you for {row['title']}. Sign in to respond: {url_for_external('connections.volunteer_connections')}"))


def _eligible_pair(volunteer_id, opportunity_id):
    world = load_world()
    volunteer = next((v for v in world.volunteers if v.id == volunteer_id), None)
    opportunity = next((o for o in world.opportunities if o.id == opportunity_id), None)
    if volunteer is None or opportunity is None:
        return None
    result = matching.evaluate_pair(volunteer, opportunity, world.zips, world.weights, world.today)
    return result if result["status"] == "pass" else None


def _spots_left(db, opportunity_id):
    row = db.execute("SELECT o.status,o.spots-(SELECT COUNT(*) FROM interests i JOIN connections c "
                     "ON c.interest_id=i.id WHERE i.opportunity_id=o.id AND c.status='confirmed') AS remaining "
                     "FROM opportunities o WHERE o.id=? AND o.deleted_at IS NULL", (opportunity_id,)).fetchone()
    return row["remaining"] if row and row["status"] == "active" else None


def _create_connection(db, interest_id, now):
    db.execute("INSERT INTO connections(interest_id,confirmed_at,status) VALUES(?,?,'confirmed')",
               (interest_id, now))


def volunteer_response(volunteer_id, opportunity_id, response):
    """Record an interest/decline or complete a connection, atomically."""
    if response not in {"interested", "declined"}:
        raise ActionError("This opportunity is no longer available.")
    db = get_db()
    db.execute("BEGIN IMMEDIATE")
    try:
        user = db.execute("SELECT email_verified_at FROM users WHERE id=? AND is_active=1 AND deleted_at IS NULL",
                          (volunteer_id,)).fetchone()
        if not user or not user["email_verified_at"]:
            raise ActionError("Confirm your email first.")
        if _spots_left(db, opportunity_id) == 0:
            raise ActionError("All spots are taken.")
        result = _eligible_pair(volunteer_id, opportunity_id)
        if result is None:
            raise ActionError("This opportunity is no longer available.")
        row = db.execute("SELECT * FROM interests WHERE volunteer_id=? AND opportunity_id=?",
                         (volunteer_id, opportunity_id)).fetchone()
        now = iso()
        if row:
            if row["decision_status"] != "pending":
                db.commit()
                return "unchanged"
            if row["initiated_by"] == "organization":
                if response == "declined":
                    db.execute("UPDATE interests SET decision_status='declined',decision_at=? WHERE id=?",
                               (now, row["id"]))
                    db.commit()
                    return "declined"
                db.execute("UPDATE interests SET decision_status='accepted',decision_at=? WHERE id=?",
                            (now, row["id"]))
                _create_connection(db, row["id"], now)
                db.commit()
                _connection_notices(row["id"], now)
                return "connected"
            db.commit()
            return "unchanged"

        if response == "declined":
            db.execute("INSERT INTO interests(volunteer_id,opportunity_id,initiated_by,response,submitted_at,"
                        "decision_status,decision_at) VALUES(?,?,'volunteer','declined',?,'declined',?)",
                        (volunteer_id, opportunity_id, now, now))
            result_name = "declined"
        else:
            db.execute("INSERT INTO interests(volunteer_id,opportunity_id,initiated_by,response,match_score_tenths,"
                        "submitted_at) VALUES(?,?,'volunteer','interested',?,?)",
                        (volunteer_id, opportunity_id, result["t"], now))
            result_name = "pending"
        db.execute("DELETE FROM saved_opportunities WHERE volunteer_id=? AND opportunity_id=?",
                   (volunteer_id, opportunity_id))
        db.commit()
        if result_name == "pending":
            _interest_notice("N1", db.execute("SELECT id FROM interests WHERE volunteer_id=? AND opportunity_id=?",
                                               (volunteer_id, opportunity_id)).fetchone()["id"])
        return result_name
    except Exception:
        db.rollback()
        raise


def organization_response(organization_id, opportunity_id, volunteer_id, action):
    if action not in {"interest", "accept", "decline"}:
        raise ActionError("This volunteer is no longer available.")
    db = get_db()
    db.execute("BEGIN IMMEDIATE")
    try:
        org = db.execute("SELECT status FROM organization_profiles WHERE user_id=?", (organization_id,)).fetchone()
        opportunity = db.execute("SELECT id,organization_id,status,deleted_at FROM opportunities WHERE id=?",
                                 (opportunity_id,)).fetchone()
        if not org or org["status"] != "approved":
            raise ActionError("Your organization is waiting for PCC approval.", 403)
        if opportunity and opportunity["organization_id"] != organization_id:
            raise ActionError("This opportunity is not yours.", 403)
        if not opportunity or opportunity["deleted_at"]:
            raise ActionError("This opportunity is no longer available.")
        if opportunity["status"] != "active":
            raise ActionError("This opportunity is no longer available.")
        if _spots_left(db, opportunity_id) == 0:
            raise ActionError("All spots are taken.")
        result = _eligible_pair(volunteer_id, opportunity_id)
        if result is None:
            raise ActionError("This volunteer is no longer available.")
        row = db.execute("SELECT * FROM interests WHERE volunteer_id=? AND opportunity_id=?",
                         (volunteer_id, opportunity_id)).fetchone()
        now = iso()
        if action == "decline":
            if not row or row["decision_status"] != "pending" or row["initiated_by"] != "volunteer":
                raise ActionError("This volunteer is no longer available.")
            db.execute("UPDATE interests SET decision_status='declined',decision_at=?,decided_by=? WHERE id=?",
                       (now, organization_id, row["id"]))
            db.commit()
            return "declined"
        if action == "accept" and (not row or row["initiated_by"] != "volunteer"
                                    or row["decision_status"] != "pending"):
            raise ActionError("This volunteer is no longer available.")
        if row:
            if row["decision_status"] != "pending":
                db.commit()
                return "unchanged"
            if row["initiated_by"] == "volunteer":
                db.execute("UPDATE interests SET decision_status='accepted',decision_at=?,decided_by=? WHERE id=?",
                            (now, organization_id, row["id"]))
            else:
                # The organization already asked; its repeat is idempotent.
                db.commit()
                return "unchanged"
            _create_connection(db, row["id"], now)
            db.commit()
            _connection_notices(row["id"], now)
            return "connected"

        cur = db.execute("INSERT INTO interests(volunteer_id,opportunity_id,initiated_by,response,match_score_tenths,"
                    "submitted_at) VALUES(?,?,'organization','interested',?,?)",
                    (volunteer_id, opportunity_id, result["t"], now))
        db.commit()
        _interest_notice("N2", cur.lastrowid)
        return "pending"
    except Exception:
        db.rollback()
        raise


def withdraw(volunteer_id, interest_id):
    db = get_db()
    db.execute("BEGIN IMMEDIATE")
    try:
        row = db.execute("SELECT i.id,i.decision_status,i.initiated_by,i.response,c.status AS connection_status "
                         "FROM interests i LEFT JOIN connections c ON c.interest_id=i.id "
                         "WHERE i.id=? AND i.volunteer_id=?", (interest_id, volunteer_id)).fetchone()
        if row is None:
            abort(404)
        if row["decision_status"] == "withdrawn":
            db.commit()
            return "already_withdrawn"
        if row["initiated_by"] != "volunteer" or row["response"] != "interested":
            raise ActionError("You cannot withdraw from this interest.")
        now = iso()
        db.execute("UPDATE interests SET decision_status='withdrawn',decision_at=?,withdrawn_at=? WHERE id=?",
                   (now, now, interest_id))
        db.execute("UPDATE connections SET status='ended',ended_at=? WHERE interest_id=? AND status='confirmed'",
                   (now, interest_id))
        db.commit()
        org = q1("SELECT o.organization_id FROM opportunities o JOIN interests i ON i.opportunity_id=o.id WHERE i.id=?",
                 (interest_id,))
        if org:
            _notice_party(org["organization_id"], "N6", f"int{interest_id}", "A volunteer withdrew",
                          "A former volunteer is no longer connected to this opportunity.", None,
                          email=("A volunteer withdrew", "Hello organization. A volunteer withdrew from the opportunity. Sign in to see details: " + url_for_external("connections.organization_connections")))
        return "withdrawn"
    except Exception:
        db.rollback()
        raise


def _connection_row(interest_id):
    return q1("SELECT i.id AS interest_id,i.volunteer_id,i.opportunity_id,i.initiated_by,i.response,"
              "i.decision_status,i.submitted_at,i.withdrawn_at,c.id AS connection_id,c.status AS connection_status,"
              "c.confirmed_at,c.ended_at,o.title,o.start_at,o.end_at,o.city AS opportunity_city,"
              "o.street_address,o.share_address,o.deleted_at AS opportunity_deleted,org.name AS org_name,"
              "org.contact_name AS org_contact,org.contact_email AS org_email,org.contact_phone AS org_phone,"
              "org.website AS org_website,org_user.deleted_at AS org_deleted,"
              "v.first_name AS vol_first,v.last_name AS vol_last,v.email AS vol_email,"
              "vp.phone AS vol_phone,v.deleted_at AS vol_deleted,vp.city AS vol_city "
              "FROM interests i JOIN opportunities o ON o.id=i.opportunity_id "
              "JOIN organization_profiles org ON org.user_id=o.organization_id "
              "JOIN users org_user ON org_user.id=org.user_id "
              "JOIN users v ON v.id=i.volunteer_id JOIN volunteer_profiles vp ON vp.user_id=v.id "
              "LEFT JOIN connections c ON c.interest_id=i.id WHERE i.id=?", (interest_id,))


def _state(row):
    if row["opportunity_deleted"]:
        return "Opportunity removed"
    if row["decision_status"] == "withdrawn" or row["connection_status"] == "ended":
        return "Ended"
    if row["decision_status"] == "declined":
        return "Not selected this time" if row["initiated_by"] == "volunteer" and row["response"] == "interested" else "Ended"
    if row["decision_status"] == "accepted" and row["connection_status"] == "confirmed":
        return "Connected"
    return "Waiting for organization" if row["initiated_by"] == "volunteer" else "Waiting for volunteer"


def _volunteer_view(row):
    state = _state(row)
    result = {"id": row["interest_id"], "org": row["org_name"] if not row["org_deleted"] else "Former organization",
              "title": row["title"], "start": _display_start(row["start_at"]),
              "end": datetime.fromisoformat(row["end_at"]).strftime("%I:%M %p").lstrip("0"),
              "city": row["opportunity_city"], "state": state}
    if state == "Connected" and not row["org_deleted"]:
        result["contact"] = {"name": row["org_contact"], "email": row["org_email"],
                             "phone": row["org_phone"], "website": row["org_website"],
                             "address": row["street_address"] if row["share_address"] else ""}
        confirmed = datetime.fromisoformat(row["confirmed_at"])
        result["connected_date"] = f"{confirmed:%B} {confirmed.day}, {confirmed:%Y}"
        result["what_next"] = "Please contact the organization to coordinate your first day."
    else:
        result["contact"] = None
        result["what_next"] = "This opportunity was removed." if state == "Opportunity removed" else (
            "You withdrew from this opportunity." if state == "Ended" else (
                "Not selected this time." if state == "Not selected this time" else
                "Contact details appear here once the organization accepts."))
    return result


def _display_start(value):
    start = datetime.fromisoformat(value)
    return f"{start:%A, %B} {start.day}, {start:%I:%M %p}".replace(" 0", " ")


def _organization_view(row):
    state = _state(row)
    result = {"id": row["interest_id"], "volunteer": "Former volunteer" if row["vol_deleted"] else
              f"{row['vol_first']} {row['vol_last']}", "title": row["title"], "state": state}
    if state == "Connected" and not row["vol_deleted"]:
        result["contact"] = {"name": result["volunteer"], "email": row["vol_email"], "phone": row["vol_phone"]}
    else:
        result["contact"] = None
    return result


def _volunteer_interest_rows(uid):
    rows = q("SELECT i.id FROM interests i LEFT JOIN connections c ON c.interest_id=i.id "
             "WHERE i.volunteer_id=? AND (i.initiated_by='volunteer' OR i.decision_status='accepted') "
             "AND NOT (i.initiated_by='volunteer' AND i.response='declined') "
             "ORDER BY CASE WHEN c.status='confirmed' THEN 0 WHEN i.decision_status='pending' THEN 1 ELSE 2 END, "
             "i.submitted_at DESC,i.id DESC", (uid,))
    return [_volunteer_view(row) for item in rows if (row := _connection_row(item["id"]))]


def _organization_interest_rows(uid):
    rows = q("SELECT i.id FROM interests i JOIN opportunities o ON o.id=i.opportunity_id "
             "LEFT JOIN connections c ON c.interest_id=i.id WHERE o.organization_id=? "
             "AND i.decision_status='accepted' ORDER BY CASE WHEN c.status='confirmed' THEN 0 ELSE 1 END, "
             "i.submitted_at DESC,i.id DESC", (uid,))
    return [_organization_view(row) for item in rows if (row := _connection_row(item["id"]))]


@bp.get("/volunteer/connections")
@role_required("volunteer")
def volunteer_connections():
    return render_template("connections/volunteer_list.html", items=_volunteer_interest_rows(g.user["id"]))


@bp.get("/volunteer/connections/<int:interest_id>")
@role_required("volunteer")
def volunteer_detail(interest_id):
    row = _connection_row(interest_id)
    if row is None:
        abort(404)
    if row["volunteer_id"] != g.user["id"]:
        abort(403)
    return render_template("connections/volunteer_detail.html", item=_volunteer_view(row))


@bp.route("/volunteer/connections/<int:interest_id>/withdraw", methods=["GET", "POST"])
@role_required("volunteer")
def volunteer_withdraw(interest_id):
    row = _connection_row(interest_id)
    if row is None:
        abort(404)
    if row["volunteer_id"] != g.user["id"]:
        abort(403)
    if request.method == "GET":
        if row["decision_status"] == "withdrawn":
            flash("You already withdrew from this one.", "error")
            return redirect(url_for("connections.volunteer_detail", interest_id=interest_id))
        return render_template("connections/withdraw.html", item=_volunteer_view(row), title=row["title"])
    try:
        state = withdraw(g.user["id"], interest_id)
    except ActionError as exc:
        flash(exc.message, "error")
    else:
        flash(f"You have withdrawn from {row['title']}." if state == "withdrawn" else
              "You already withdrew from this one.", "success")
    return redirect(url_for("connections.volunteer_detail", interest_id=interest_id))


@bp.get("/organization/connections")
@role_required("organization")
def organization_connections():
    organization = q1("SELECT status FROM organization_profiles WHERE user_id=?", (g.user["id"],))
    if not organization or organization["status"] != "approved":
        abort(403)
    return render_template("connections/organization_list.html", items=_organization_interest_rows(g.user["id"]))


@bp.get("/organization/connections/<int:interest_id>")
@role_required("organization")
def organization_detail(interest_id):
    row = _connection_row(interest_id)
    if row is None:
        abort(404)
    if q1("SELECT organization_id FROM opportunities WHERE id=?", (row["opportunity_id"],))["organization_id"] != g.user["id"]:
        abort(403)
    organization = q1("SELECT status FROM organization_profiles WHERE user_id=?", (g.user["id"],))
    if not organization or organization["status"] != "approved":
        abort(403)
    return render_template("connections/organization_detail.html", item=_organization_view(row))


@bp.route("/organization/review/<int:opportunity_id>/<int:volunteer_id>/<action>", methods=["POST"])
@role_required("organization")
def organization_action(opportunity_id, volunteer_id, action):
    try:
        result = organization_response(g.user["id"], opportunity_id, volunteer_id, action)
    except ActionError as exc:
        if exc.status == 403:
            abort(403)
        flash(exc.message, "error")
    else:
        message = {"pending": "Your interest was recorded.", "connected": "You’re connected with this volunteer.",
                   "declined": "This volunteer was declined.", "unchanged": "This response was already recorded."}[result]
        flash(message, "success")
    return redirect(url_for("volunteer.review", opportunity=opportunity_id))
