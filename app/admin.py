"""The PCC administrator console: approve organizations, manage pick-lists, manage accounts."""
import secrets
import sqlite3
from datetime import datetime, timedelta
import os

from flask import (Blueprint, abort, current_app, flash, g, redirect, render_template, request,
                   url_for)

from . import forms
from .db import audit, get_db, iso, q, q1, run, utcnow
from .mailer import safe_send
from .notify import create_notice
from .profiles import group_by_category, picked_terms
from .security import hash_password, make_token, password_fingerprint

bp = Blueprint("admin_console", __name__, url_prefix="/admin")

PAGE_SIZE = 25


@bp.before_request
def admin_only():
    if g.user is None:
        return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
    if g.user["role"] != "admin":
        abort(403)


def like(term):
    escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


@bp.route("/")
def index():
    counts = {
        "volunteers": q1("SELECT COUNT(*) AS n FROM users WHERE role = 'volunteer'")["n"],
        "pending": q1("SELECT COUNT(*) AS n FROM organization_profiles WHERE status = 'pending'")["n"],
        "approved": q1("SELECT COUNT(*) AS n FROM organization_profiles WHERE status = 'approved'")["n"],
        "rejected": q1("SELECT COUNT(*) AS n FROM organization_profiles WHERE status = 'rejected'")["n"],
        "admins": q1("SELECT COUNT(*) AS n FROM users WHERE role = 'admin' AND is_active = 1")["n"],
        "failed_emails": q1("SELECT COUNT(*) AS n FROM notifications WHERE channel='email' AND delivery_status='failed'")["n"],
    }
    pending = q("SELECT o.user_id, o.name, o.city, o.created_at FROM organization_profiles o "
                "WHERE o.status = 'pending' ORDER BY o.created_at LIMIT 5")
    recent = q("SELECT a.at, a.action, a.target, a.detail, u.email AS actor FROM audit_log a "
               "LEFT JOIN users u ON u.id = a.actor_id ORDER BY a.id DESC LIMIT 10")
    zip_count = q1("SELECT COUNT(*) AS n FROM zip_centroids")["n"]
    job_status = []
    thresholds = {"send-reminders": 26, "backup": 26, "retry-emails": 3, "purge-old": 24*8}
    for job, hours in thresholds.items():
        row = q1("SELECT started_at,finished_at,status,detail FROM job_runs WHERE job=? AND status!='running' ORDER BY id DESC LIMIT 1", (job,))
        late = False
        if current_app.config.get("SCHEDULED_JOBS_ENABLED"):
            late = not row or row["status"] != "ok" or (utcnow() - datetime.fromisoformat(row["finished_at"])).total_seconds() > hours*3600
        job_status.append({"job": job, "row": row, "late": late})
    def folder_size(path):
        total = 0
        if os.path.isfile(path):
            return os.path.getsize(path)
        if os.path.isdir(path):
            for root, _dirs, files in os.walk(path):
                total += sum(os.path.getsize(os.path.join(root, name)) for name in files)
        return total
    disk_bytes = sum(folder_size(p) for p in (current_app.config["DATABASE"], current_app.config["UPLOAD_DIR"], current_app.config["BACKUP_DIR"]))
    single_admin = counts["admins"] == 1
    status = {"jobs": job_status, "disk_bytes": disk_bytes, "single_admin": single_admin,
              "zip_empty": zip_count == 0, "scheduled": current_app.config.get("SCHEDULED_JOBS_ENABLED", False),
              "last_backup": q1("SELECT finished_at,status FROM job_runs WHERE job='backup' ORDER BY id DESC LIMIT 1")}
    return render_template("admin/index.html", counts=counts, pending=pending, recent=recent, zip_count=zip_count, status=status)


# ------------------------------------------------------------------ organizations

@bp.route("/organizations")
def organizations():
    status = request.args.get("status", "")
    search = request.args.get("q", "").strip()[:80]
    sql = ("SELECT o.*, u.email, u.email_verified_at FROM organization_profiles o "
           "JOIN users u ON u.id = o.user_id WHERE 1 = 1")
    args = []
    if status in ("pending", "approved", "rejected"):
        sql += " AND o.status = ?"
        args.append(status)
    else:
        status = ""
    if search:
        sql += " AND (o.name LIKE ? ESCAPE '\\' OR u.email LIKE ? ESCAPE '\\')"
        args += [like(search), like(search)]
    sql += " ORDER BY CASE o.status WHEN 'pending' THEN 0 ELSE 1 END, o.created_at DESC LIMIT 200"
    return render_template("admin/organizations.html", orgs=q(sql, args), status=status, search=search)


@bp.route("/organizations/<int:uid>")
def organization_detail(uid):
    org = q1("SELECT o.*, u.email, u.email_verified_at, r.email AS reviewer FROM organization_profiles o "
             "JOIN users u ON u.id = o.user_id LEFT JOIN users r ON r.id = o.reviewed_by "
             "WHERE o.user_id = ?", (uid,))
    if org is None:
        abort(404)
    return render_template("admin/organization_detail.html", org=org, causes=picked_terms(uid, "cause"))


@bp.route("/organizations/<int:uid>/review", methods=["POST"])
def organization_review(uid):
    org = q1("SELECT * FROM organization_profiles WHERE user_id = ?", (uid,))
    if org is None:
        abort(404)
    decision = request.form.get("decision", "")
    note = forms.text(request.form, "note", 500)
    if decision not in ("approved", "rejected", "pending"):
        abort(400)
    if decision in ("rejected", "pending") and not note:
        flash("Please add a short note explaining what the organization should change.", "error")
        return redirect(url_for("admin_console.organization_detail", uid=uid))
    run("UPDATE organization_profiles SET status = ?, review_note = ?, reviewed_by = ?, reviewed_at = ?, "
        "updated_at = ? WHERE user_id = ?", (decision, note, g.user["id"], iso(), iso(), uid))
    audit(f"org_{decision}", g.user["id"], f"org:{uid}")

    contact = q1("SELECT * FROM users WHERE id = ?", (uid,))
    sign_in = current_app.config.get("PUBLIC_BASE_URL", "").rstrip("/") + url_for("auth.login")
    decision_text = {"approved": "approved", "rejected": "not approved", "pending": "sent a question"}[decision]
    title = f"Your organization was {decision_text}"
    note_line = note or "Sign in to view the decision."
    subject = f"Your organization on {current_app.config['APP_NAME']}"
    body = (f"Hello {contact['first_name']}. PCC {decision_text}. {note_line}. Sign in: {sign_in}"
            + (f"\n\nPitt County Cares has approved {org['name']}." if decision == "approved" else ""))
    create_notice(uid, "N8", f"org{uid}:{iso()}", title, note_line,
                  email=(subject, body))
    flash({"approved": "Organization approved. We emailed the contact person.",
           "rejected": "Organization sent back with your note. We emailed the contact person.",
           "pending": "Organization moved back to pending."}[decision], "success")
    return redirect(url_for("admin_console.organization_detail", uid=uid))


@bp.route("/matching", methods=["GET", "POST"])
def matching_weights():
    from .matching import FACTORS
    rows = q("SELECT criterion,weight FROM matching_rules ORDER BY CASE criterion "
             "WHEN 'skills' THEN 0 WHEN 'role_type' THEN 1 WHEN 'cause' THEN 2 "
             "WHEN 'schedule' THEN 3 WHEN 'commitment' THEN 4 ELSE 5 END")
    errors = []
    values = {row["criterion"]: row["weight"] for row in rows}
    if request.method == "POST":
        try:
            new = {key: int(request.form.get(key, "")) for key in FACTORS}
            if any(value < 0 or value > 100 for value in new.values()):
                raise ValueError
        except (ValueError, TypeError):
            errors.append("Enter whole-number weights from 0 to 100.")
            new = values
        if not errors and sum(new.values()) != 100:
            errors.append(f"The six weights must add up to 100. They add up to {sum(new.values())}.")
        if not errors:
            now = iso()
            old_values = values.copy()
            db = get_db()
            with db:
                db.executemany("UPDATE matching_rules SET weight=?,updated_by=?,updated_at=? WHERE criterion=?",
                               [(new[key], g.user["id"], now, key) for key in FACTORS])
                detail = "; ".join(f"{key}:{old_values[key]}->{new[key]}" for key in FACTORS)
                audit("matching_weights_changed", g.user["id"], "matching_rules", detail)
            flash("Matching weights saved.", "success")
            return redirect(url_for("admin_console.matching_weights"))
        values = new
    return render_template("admin/matching.html", values=values, criteria=FACTORS, errors=errors,
                           total=sum(int(v) for v in values.values()))


@bp.get("/attention")
def attention():
    from .settings import get_setting
    db = get_db()
    days = int(get_setting(db, "no_interest_days", "10"))
    cutoff = iso(utcnow() - timedelta(days=days))
    rows = q("SELECT o.id,o.title,o.created_at,o.organization_id,p.name AS org_name,p.contact_name,"
             "p.contact_email,p.contact_phone,t.name AS role_name FROM opportunities o "
             "JOIN organization_profiles p ON p.user_id=o.organization_id "
             "JOIN terms t ON t.id=o.role_term_id WHERE o.status='active' AND o.deleted_at IS NULL "
             "AND o.created_at<=? AND NOT EXISTS (SELECT 1 FROM interests i WHERE i.opportunity_id=o.id "
             "AND i.initiated_by='volunteer' AND i.response='interested' AND i.decision_status!='withdrawn') "
             "ORDER BY o.created_at", (cutoff,))
    return render_template("admin/attention.html", rows=rows, days=days)


# ------------------------------------------------------------------ pick-lists

KINDS = {"cause": "Causes", "role": "Role types", "skill": "Skills"}
SKILL_CATEGORIES = ("Professional", "Credentials", "Languages", "Physical", "Hands-on")


@bp.route("/terms")
def terms():
    kind = request.args.get("kind", "cause")
    if kind not in KINDS:
        abort(404)
    rows = q("SELECT t.*, (SELECT COUNT(*) FROM profile_terms p WHERE p.term_id = t.id) AS uses "
             "FROM terms t WHERE t.kind = ? ORDER BY "
             "CASE t.category WHEN 'Professional' THEN 0 WHEN 'Credentials' THEN 1 "
             "WHEN 'Languages' THEN 2 WHEN 'Physical' THEN 3 WHEN 'Hands-on' THEN 4 ELSE 5 END, "
             "t.sort, t.id", (kind,))
    return render_template("admin/terms.html", kind=kind, kinds=KINDS, rows=rows,
                           categories=SKILL_CATEGORIES, groups=group_by_category(rows))


@bp.route("/terms/add", methods=["POST"])
def terms_add():
    kind = request.form.get("kind", "")
    if kind not in KINDS:
        abort(400)
    name = forms.text(request.form, "name", 60)
    description = forms.text(request.form, "description", 200)
    category = forms.text(request.form, "category", 40) if kind == "skill" else ""
    if not name or (kind == "skill" and not category):
        flash("Enter a name." if not name else "Choose a skill category.", "error")
    elif kind == "skill" and category not in SKILL_CATEGORIES:
        flash("Choose a skill category.", "error")
    else:
        top = q1("SELECT COALESCE(MAX(sort), -1) + 1 AS n FROM terms WHERE kind = ? AND category = ?",
                 (kind, category))["n"]
        try:
            cur = run("INSERT INTO terms (kind, category, name, description, sort) VALUES (?, ?, ?, ?, ?)",
                      (kind, category, name, description, top))
            fields = "name, description, category" if kind == "skill" else "name, description"
            audit("term_added", g.user["id"], f"{kind}:{cur.lastrowid}", fields)
            flash(f"{name} was added.", "success")
        except sqlite3.IntegrityError:
            flash("That name is already in this list.", "error")
    return redirect(url_for("admin_console.terms", kind=kind))


@bp.route("/terms/<int:term_id>", methods=["POST"])
def terms_update(term_id):
    term = q1("SELECT * FROM terms WHERE id = ?", (term_id,))
    if term is None:
        abort(404)
    name = forms.text(request.form, "name", 60)
    description = (forms.text(request.form, "description", 200)
                   if "description" in request.form else term["description"])
    active = 1 if request.form.get("is_active") == "1" else 0
    if not name:
        flash("Enter a name.", "error")
        return redirect(url_for("admin_console.terms", kind=term["kind"]))
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        current = db.execute("SELECT * FROM terms WHERE id = ?", (term_id,)).fetchone()
        if current is None:
            db.rollback()
            abort(404)
        if current["is_active"] and not active:
            active_count = db.execute("SELECT COUNT(*) FROM terms WHERE kind = ? AND is_active = 1",
                                      (current["kind"],)).fetchone()[0]
            if active_count <= 1:
                db.rollback()
                flash("At least one item must stay on.", "error")
                return redirect(url_for("admin_console.terms", kind=current["kind"]))
        changed = []
        if current["name"] != name:
            changed.append("name")
        if current["description"] != description:
            changed.append("description")
        if current["is_active"] != active:
            changed.append("is_active")
        db.execute("UPDATE terms SET name = ?, description = ?, is_active = ? WHERE id = ?",
                   (name, description, active, term_id))
        if changed:
            audit("term_updated", g.user["id"], f"{current['kind']}:{term_id}", ", ".join(changed))
        else:
            db.commit()
        flash("Saved.", "success")
    except ValueError:
        db.rollback()
        raise
    except sqlite3.IntegrityError:
        db.rollback()
        flash("That name is already in this list.", "error")
    return redirect(url_for("admin_console.terms", kind=term["kind"]))


@bp.route("/terms/<int:term_id>/<direction>", methods=["POST"])
def terms_move(term_id, direction):
    if direction not in ("up", "down"):
        abort(404)
    term = q1("SELECT * FROM terms WHERE id = ?", (term_id,))
    if term is None:
        abort(404)
    db = get_db()
    db.execute("BEGIN IMMEDIATE")
    rows = db.execute("SELECT id FROM terms WHERE kind = ? AND category = ? ORDER BY sort, id",
                      (term["kind"], term["category"])).fetchall()
    ids = [row["id"] for row in rows]
    index = ids.index(term_id)
    destination = index - 1 if direction == "up" else index + 1
    if 0 <= destination < len(ids):
        ids[index], ids[destination] = ids[destination], ids[index]
        for order, item_id in enumerate(ids):
            db.execute("UPDATE terms SET sort = ? WHERE id = ?", (order, item_id))
        audit("term_updated", g.user["id"], f"{term['kind']}:{term_id}", "sort")
    else:
        db.rollback()
    return redirect(url_for("admin_console.terms", kind=term["kind"]))


# ------------------------------------------------------------------ accounts

@bp.route("/users")
def users():
    search = request.args.get("q", "").strip()[:80]
    role = request.args.get("role", "")
    status = request.args.get("status", "")
    page = max(1, int(request.args.get("page", "1"))) if request.args.get("page", "1").isdigit() else 1
    sql, args = "FROM users WHERE 1 = 1", []
    if role in ("volunteer", "organization", "admin"):
        sql += " AND role = ?"
        args.append(role)
    else:
        role = ""
    if search:
        sql += " AND (email LIKE ? ESCAPE '\\' OR first_name LIKE ? ESCAPE '\\' OR last_name LIKE ? ESCAPE '\\')"
        args += [like(search)] * 3
    if status == "active":
        sql += " AND is_active=1 AND NOT EXISTS (SELECT 1 FROM organization_profiles op WHERE op.user_id=users.id AND op.deletion_requested_at IS NOT NULL)"
    elif status == "deactivated":
        sql += " AND is_active=0"
    elif status == "deletion requested":
        sql += " AND EXISTS (SELECT 1 FROM organization_profiles op WHERE op.user_id=users.id AND op.deletion_requested_at IS NOT NULL)"
    elif status == "no sign-in for 24 months":
        cutoff = iso(utcnow() - timedelta(days=730))
        sql += " AND (last_login_at IS NULL OR last_login_at<?)"; args.append(cutoff)
    else:
        status = ""
    total = q1(f"SELECT COUNT(*) AS n {sql}", args)["n"]
    rows = q(f"SELECT users.id,role,first_name,last_name,email,is_active,email_verified_at,totp_confirmed_at,created_at,last_login_at,(SELECT deletion_requested_at FROM organization_profiles op WHERE op.user_id=users.id) AS deletion_requested_at {sql} ORDER BY created_at DESC LIMIT ? OFFSET ?", args + [PAGE_SIZE, (page - 1) * PAGE_SIZE])
    return render_template("admin/users.html", rows=rows, search=search, role=role, page=page,
                           status=status, pages=max(1, -(-total // PAGE_SIZE)), total=total)


def _other_user(uid):
    if uid == g.user["id"]:
        flash("Use another administrator's account for that, so you can't lock yourself out.", "error")
        return None
    user = q1("SELECT * FROM users WHERE id = ?", (uid,))
    if user is None:
        abort(404)
    return user


@bp.route("/users/<int:uid>/reset-mfa", methods=["POST"])
def user_reset_mfa(uid):
    user = _other_user(uid)
    if user:
        db = get_db()
        with db:
            db.execute("UPDATE users SET totp_secret = NULL, totp_confirmed_at = NULL, totp_last_step = 0, "
                       "session_version = session_version + 1 WHERE id = ?", (uid,))
            db.execute("DELETE FROM backup_codes WHERE user_id = ?", (uid,))
        audit("mfa_reset", g.user["id"], f"user:{uid}")
        flash(f"Two-step sign-in was reset for {user['email']}. They set it up again at next sign-in.", "success")
    return redirect(request.referrer and _safe_back(request.referrer) or url_for("admin_console.users"))


@bp.route("/users/<int:uid>/active", methods=["POST"])
def user_active(uid):
    user = _other_user(uid)
    if user:
        active = 1 if request.form.get("active") == "1" else 0
        run("UPDATE users SET is_active = ?, session_version = session_version + 1 WHERE id = ?", (active, uid))
        audit("user_activated" if active else "user_deactivated", g.user["id"], f"user:{uid}")
        flash(f"{user['email']} is now {'active' if active else 'deactivated'}.", "success")
    return redirect(request.referrer and _safe_back(request.referrer) or url_for("admin_console.users"))


def _safe_back(url):
    from urllib.parse import urlparse
    parsed = urlparse(url)
    return (parsed.path + ("?" + parsed.query if parsed.query else "")) if parsed.path.startswith("/admin") else None


@bp.route("/users/new-admin", methods=["GET", "POST"])
def new_admin():
    errors, values = {}, {}
    if request.method == "POST":
        f = request.form
        values = {"first_name": forms.text(f, "first_name", 60), "last_name": forms.text(f, "last_name", 60),
                  "email": forms.text(f, "email", 254).lower()}
        forms.check_required(errors, "first_name", values["first_name"], "Enter a first name.")
        forms.check_required(errors, "last_name", values["last_name"], "Enter a last name.")
        forms.check_email(errors, "email", values["email"])
        if not errors:
            try:
                now = iso()
                cur = run("INSERT INTO users (email, password_hash, role, first_name, last_name, "
                          "email_verified_at, created_at) VALUES (?, ?, 'admin', ?, ?, ?, ?)",
                          (values["email"], hash_password(secrets.token_urlsafe(32)),
                           values["first_name"], values["last_name"], now, now))
            except sqlite3.IntegrityError:
                errors["email"] = "An account with that email already exists."
            else:
                user = q1("SELECT * FROM users WHERE id = ?", (cur.lastrowid,))
                token = make_token("reset-password", {"uid": user["id"], "fp": password_fingerprint(user)})
                link = url_for("auth.reset_password", token=token, _external=True)
                safe_send(user["email"], f"You're invited to administer {current_app.config['APP_NAME']}",
                          f"Hello {user['first_name']},\n\n{g.user['first_name']} {g.user['last_name']} added you as an "
                          f"administrator. Use this link within one hour to choose your password:\n\n{link}\n\n"
                          f"After you sign in you will set up two-step sign-in with an authenticator app.\n\n"
                          f"Pitt County Cares")
                audit("admin_invited", g.user["id"], f"user:{user['id']}")
                flash(f"Invitation sent to {user['email']}.", "success")
                return redirect(url_for("admin_console.users", role="admin"))
    return render_template("admin/new_admin.html", errors=errors, values=values), (400 if errors else 200)
