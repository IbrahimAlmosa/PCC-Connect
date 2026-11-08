"""The PCC administrator console: approve organizations, manage pick-lists, manage accounts."""
import secrets
import sqlite3

from flask import (Blueprint, abort, current_app, flash, g, redirect, render_template, request,
                   url_for)

from . import forms
from .db import audit, get_db, iso, q, q1, run
from .mailer import safe_send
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
    }
    pending = q("SELECT o.user_id, o.name, o.city, o.created_at FROM organization_profiles o "
                "WHERE o.status = 'pending' ORDER BY o.created_at LIMIT 5")
    recent = q("SELECT a.at, a.action, a.target, a.detail, u.email AS actor FROM audit_log a "
               "LEFT JOIN users u ON u.id = a.actor_id ORDER BY a.id DESC LIMIT 10")
    return render_template("admin/index.html", counts=counts, pending=pending, recent=recent)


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
    if decision == "rejected" and not note:
        flash("Please add a short note explaining what the organization should change.", "error")
        return redirect(url_for("admin_console.organization_detail", uid=uid))
    run("UPDATE organization_profiles SET status = ?, review_note = ?, reviewed_by = ?, reviewed_at = ?, "
        "updated_at = ? WHERE user_id = ?", (decision, note, g.user["id"], iso(), iso(), uid))
    audit(f"org_{decision}", g.user["id"], f"org:{uid}", org["name"])

    contact = q1("SELECT * FROM users WHERE id = ?", (uid,))
    sign_in = url_for("auth.login", _external=True)
    if decision == "approved":
        safe_send(contact["email"], f"{org['name']} is approved on {current_app.config['APP_NAME']}",
                  f"Hello {contact['first_name']},\n\nPitt County Cares has approved {org['name']}. "
                  f"Sign in to keep your profile up to date:\n\n{sign_in}\n\n"
                  + (f"Note from Pitt County Cares: {note}\n\n" if note else "") + "Pitt County Cares")
    elif decision == "rejected":
        safe_send(contact["email"], f"An update on {org['name']}'s registration",
                  f"Hello {contact['first_name']},\n\nPitt County Cares needs a change before it can approve "
                  f"{org['name']}:\n\n{note}\n\nSign in, update your profile, and ask for another review:\n\n"
                  f"{sign_in}\n\nPitt County Cares")
    flash({"approved": "Organization approved. We emailed the contact person.",
           "rejected": "Organization sent back with your note. We emailed the contact person.",
           "pending": "Organization moved back to pending."}[decision], "success")
    return redirect(url_for("admin_console.organization_detail", uid=uid))


# ------------------------------------------------------------------ pick-lists

KINDS = {"cause": "Cause areas", "role": "Role types", "skill": "Skills and credentials"}


@bp.route("/terms")
def terms():
    kind = request.args.get("kind", "cause")
    if kind not in KINDS:
        abort(404)
    rows = q("SELECT t.*, (SELECT COUNT(*) FROM profile_terms p WHERE p.term_id = t.id) AS uses "
             "FROM terms t WHERE t.kind = ? ORDER BY t.category, t.sort, t.name", (kind,))
    categories = sorted({r["category"] for r in rows if r["category"]})
    return render_template("admin/terms.html", kind=kind, kinds=KINDS, rows=rows, categories=categories,
                           groups=group_by_category(rows))


@bp.route("/terms/add", methods=["POST"])
def terms_add():
    kind = request.form.get("kind", "")
    if kind not in KINDS:
        abort(400)
    name = forms.text(request.form, "name", 80)
    category = forms.text(request.form, "category", 40) if kind == "skill" else ""
    if not name or (kind == "skill" and not category):
        flash("Enter a name" + (" and a group" if kind == "skill" else "") + ".", "error")
    else:
        top = q1("SELECT COALESCE(MAX(sort), -1) + 1 AS n FROM terms WHERE kind = ? AND category = ?",
                 (kind, category))["n"]
        try:
            run("INSERT INTO terms (kind, category, name, sort) VALUES (?, ?, ?, ?)", (kind, category, name, top))
            audit("term_added", g.user["id"], f"{kind}", name)
            flash(f"Added “{name}”.", "success")
        except sqlite3.IntegrityError:
            flash(f"“{name}” is already on the list.", "error")
    return redirect(url_for("admin_console.terms", kind=kind))


@bp.route("/terms/<int:term_id>", methods=["POST"])
def terms_update(term_id):
    term = q1("SELECT * FROM terms WHERE id = ?", (term_id,))
    if term is None:
        abort(404)
    name = forms.text(request.form, "name", 80) or term["name"]
    active = 1 if request.form.get("is_active") else 0
    try:
        run("UPDATE terms SET name = ?, is_active = ? WHERE id = ?", (name, active, term_id))
        audit("term_updated", g.user["id"], term["kind"], f"{term['name']} -> {name}, active={active}")
        flash("Saved.", "success")
    except sqlite3.IntegrityError:
        flash(f"“{name}” is already on the list.", "error")
    return redirect(url_for("admin_console.terms", kind=term["kind"]))


# ------------------------------------------------------------------ accounts

@bp.route("/users")
def users():
    search = request.args.get("q", "").strip()[:80]
    role = request.args.get("role", "")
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
    total = q1(f"SELECT COUNT(*) AS n {sql}", args)["n"]
    rows = q(f"SELECT * {sql} ORDER BY created_at DESC LIMIT ? OFFSET ?", args + [PAGE_SIZE, (page - 1) * PAGE_SIZE])
    return render_template("admin/users.html", rows=rows, search=search, role=role, page=page,
                           pages=max(1, -(-total // PAGE_SIZE)), total=total)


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
        audit("mfa_reset", g.user["id"], f"user:{uid}", user["email"])
        flash(f"Two-step sign-in was reset for {user['email']}. They set it up again at next sign-in.", "success")
    return redirect(request.referrer and _safe_back(request.referrer) or url_for("admin_console.users"))


@bp.route("/users/<int:uid>/active", methods=["POST"])
def user_active(uid):
    user = _other_user(uid)
    if user:
        active = 1 if request.form.get("active") == "1" else 0
        run("UPDATE users SET is_active = ?, session_version = session_version + 1 WHERE id = ?", (active, uid))
        audit("user_activated" if active else "user_deactivated", g.user["id"], f"user:{uid}", user["email"])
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
                audit("admin_invited", g.user["id"], f"user:{user['id']}", user["email"])
                flash(f"Invitation sent to {user['email']}.", "success")
                return redirect(url_for("admin_console.users", role="admin"))
    return render_template("admin/new_admin.html", errors=errors, values=values), (400 if errors else 200)
