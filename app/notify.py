"""In-app notices and plain-text email delivery."""
from flask import Blueprint, abort, current_app, g, redirect, render_template, url_for

from .db import get_db, iso, q, q1
from .hooks import role_required
from .mailer import send_email

bp = Blueprint("notify", __name__)

NOTICE_TYPES = {
    "N1": "interest_received", "N2": "organization_interested",
    "N3": "connection_confirmed", "N4": "new_match",
    "N5": "opportunity_changed", "N6": "volunteer_withdrew",
    "N7": "commitment_reminder", "N8": "approval_decision",
    "N9": "ending_soon", "N10": "admin_action",
}


def create_notice(user_id, kind, event, title, body, *, opportunity_id=None,
                  connection_id=None, email=None):
    """Persist deduplicated channels first, then attempt email without raising."""
    db = get_db()
    code = kind if kind in NOTICE_TYPES else next((k for k, v in NOTICE_TYPES.items() if v == kind), None)
    if code is None:
        raise ValueError("Unknown notice type")
    db.execute("BEGIN IMMEDIATE")
    try:
        now = iso()
        from .db import q1
        app_name_row = q1("SELECT value FROM site_settings WHERE key='product_name'")
        phone_row = q1("SELECT value FROM site_settings WHERE key='pcc_phone'")
        app_name = app_name_row["value"] if app_name_row else current_app.config["APP_NAME"]
        phone = phone_row["value"] if phone_row else "(252) 555-0100"
        db.execute("INSERT OR IGNORE INTO notifications(user_id,opportunity_id,connection_id,type,channel,"
                   "delivery_status,subject,body,dedupe_key,created_at) VALUES(?,?,?,?,?,'sent',?,?,?,?)",
                   (user_id, opportunity_id, connection_id, NOTICE_TYPES[code], "in_app", title, body,
                    f"in_app:{code}:{user_id}:{event}", now))
        email_row = None
        if email:
            subject, email_body = email
            email_body = f"{email_body.rstrip()}\n\n{app_name}, a service of Pitt County Cares. " \
                         f"Questions? Call {phone}."
            user = q1("SELECT email,email_verified_at,email_reminders FROM users WHERE id=?", (user_id,))
            reminders_off = code in {"N7", "N9"} and user and not user["email_reminders"]
            status = "skipped" if not user or not user["email_verified_at"] or reminders_off else "pending"
            cur = db.execute("INSERT OR IGNORE INTO notifications(user_id,opportunity_id,connection_id,type,channel,"
                             "delivery_status,subject,body,dedupe_key,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
                             (user_id, opportunity_id, connection_id, NOTICE_TYPES[code], "email", status,
                              subject, email_body, f"email:{code}:{user_id}:{event}", now))
            if cur.rowcount and status == "pending":
                email_row = (cur.lastrowid, user["email"], subject, email_body)
        db.commit()
    except Exception:
        db.rollback()
        raise
    if email_row:
        row_id, to, subject, body = email_row
        try:
            status = send_email(to, subject, body)
            db.execute("UPDATE notifications SET delivery_status=?,sent_at=?,attempts=attempts+1 WHERE id=?",
                       (status, iso() if status == "sent" else None, row_id))
            db.commit()
        except Exception:
            current_app.logger.exception("Email delivery failed for notice %s", row_id)
            db.execute("UPDATE notifications SET delivery_status='failed',attempts=attempts+1 WHERE id=?",
                       (row_id,))
            db.commit()


def unread_count(user_id):
    row = q1("SELECT COUNT(*) AS n FROM notifications WHERE user_id=? AND channel='in_app' AND read_at IS NULL",
             (user_id,))
    return row["n"] if row else 0


def opportunity_changed(opportunity_id, what_changed, event_key):
    row = q1("SELECT title,organization_id FROM opportunities WHERE id=?", (opportunity_id,))
    if not row:
        return
    recipients = q("SELECT DISTINCT i.volunteer_id,u.first_name FROM interests i JOIN users u ON u.id=i.volunteer_id "
                   "LEFT JOIN connections c ON c.interest_id=i.id WHERE i.opportunity_id=? AND "
                   "(i.decision_status='pending' OR c.status='confirmed')", (opportunity_id,))
    org = q1("SELECT name FROM organization_profiles WHERE user_id=?", (row["organization_id"],))
    for recipient in recipients:
        first = recipient["first_name"] or "there"
        title = "An opportunity changed"
        line = f"{row['title']}: {what_changed}."
        link = current_app.config.get("PUBLIC_BASE_URL", "").rstrip("/") + "/volunteer/discover"
        email_body = f"Hello {first}. {row['title']} from {org['name'] if org else 'an organization'} changed: {what_changed}. Sign in to see details: {link}"
        create_notice(recipient["volunteer_id"], "N5", f"opp{opportunity_id}:{event_key}", title, line,
                      opportunity_id=opportunity_id,
                      email=(f"Change to {row['title']}", email_body))


def new_opportunity_matches(opportunity_id):
    """Create one in-app N4 for each volunteer whose current match passes."""
    from . import matching
    from .match_data import load_world
    world = load_world()
    opportunity = next((o for o in world.opportunities if o.id == opportunity_id), None)
    if not opportunity:
        return 0
    org = q1("SELECT name FROM organization_profiles WHERE user_id=?", (opportunity.organization_id,))
    count = 0
    for volunteer in world.volunteers:
        result = matching.evaluate_pair(volunteer, opportunity, world.zips, world.weights, world.today)
        if result["status"] != "pass":
            continue
        create_notice(volunteer.id, "N4", f"opp{opportunity_id}", "A new opportunity fits you",
                      f"{opportunity.title} from {org['name'] if org else 'an organization'} meets your requirements.",
                      opportunity_id=opportunity_id)
        count += 1
    return count


@bp.get("/notifications")
@role_required("volunteer", "organization")
def index():
    if g.user["role"] == "organization":
        org = q1("SELECT status FROM organization_profiles WHERE user_id=?", (g.user["id"],))
        if not org or org["status"] != "approved":
            abort(403)
    page = max(1, int(__import__("flask").request.args.get("page", "1") or 1))
    items = q("SELECT * FROM notifications WHERE user_id=? AND channel='in_app' "
              "ORDER BY created_at DESC,id DESC LIMIT 20 OFFSET ?", (g.user["id"], (page - 1) * 20))
    return render_template("notify/list.html", items=items, page=page)


@bp.post("/notifications/read-all")
@role_required("volunteer", "organization")
def read_all():
    db = get_db()
    db.execute("UPDATE notifications SET read_at=? WHERE user_id=? AND channel='in_app' AND read_at IS NULL",
               (iso(), g.user["id"]))
    db.commit()
    return redirect(url_for("notify.index"))


@bp.get("/notifications/<int:notice_id>")
@role_required("volunteer", "organization")
def open_notice(notice_id):
    row = q1("SELECT * FROM notifications WHERE id=? AND channel='in_app'", (notice_id,))
    if row is None:
        abort(404)
    if row["user_id"] != g.user["id"]:
        abort(403)
    db = get_db()
    db.execute("UPDATE notifications SET read_at=COALESCE(read_at,?) WHERE id=?", (iso(), notice_id))
    db.commit()
    if row["opportunity_id"]:
        if g.user["role"] == "volunteer":
            return redirect(url_for("volunteer.discover"))
        return redirect(url_for("opportunities.index"))
    if g.user["role"] == "organization":
        return redirect(url_for("profiles.organization_home"))
    return redirect(url_for("volunteer.dashboard"))
