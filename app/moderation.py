"""PCC moderation tools for organization, volunteer, and opportunity content."""
from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for

from .db import audit, get_db, iso, q, q1
from .notify import create_notice
from .textcheck import find_contact

bp = Blueprint("moderation", __name__, url_prefix="/admin/moderation")
KINDS = {"organization", "volunteer", "opportunity"}


@bp.before_request
def admin_only():
    if g.get("user") is None or g.user["role"] != "admin":
        abort(403)


@bp.get("")
def index():
    term = request.args.get("q", "").strip()[:80]
    results = []
    if term:
        like = f"%{term}%"
        results += [dict(kind="organization", id=r["user_id"], label=r["name"], status="removed" if r["is_hidden"] else "visible")
                    for r in q("SELECT user_id,name,is_hidden FROM organization_profiles WHERE name LIKE ? LIMIT 25", (like,))]
        results += [dict(kind="volunteer", id=r["id"], label=f"{r['first_name']} {r['last_name']} ({r['email']})", status="removed" if r["is_hidden"] else "visible")
                    for r in q("SELECT u.id,u.first_name,u.last_name,u.email,vp.is_hidden FROM users u JOIN volunteer_profiles vp ON vp.user_id=u.id WHERE u.first_name LIKE ? OR u.last_name LIKE ? OR u.email LIKE ? LIMIT 25", (like, like, like))]
        results += [dict(kind="opportunity", id=r["id"], label=r["title"], status="removed" if r["is_hidden"] else "visible")
                    for r in q("SELECT id,title,is_hidden FROM opportunities WHERE title LIKE ? LIMIT 25", (like,))]
    return render_template("admin/moderation.html", results=results, search=term)


def _target(kind, ident):
    queries = {
        "organization": "SELECT p.user_id AS owner_id,p.name AS label,p.is_hidden,p.mission,p.website FROM organization_profiles p WHERE p.user_id=?",
        "volunteer": "SELECT u.id AS owner_id,u.first_name||' '||u.last_name AS label,p.is_hidden,p.availability_note AS note FROM users u JOIN volunteer_profiles p ON p.user_id=u.id WHERE u.id=?",
        "opportunity": "SELECT o.organization_id AS owner_id,o.title AS label,o.is_hidden,o.description FROM opportunities o WHERE o.id=?",
    }
    return q1(queries[kind], (ident,))


@bp.post("/<kind>/<int:ident>/<action>")
def act(kind, ident, action):
    if kind not in KINDS or action not in {"remove", "restore", "correct"}:
        abort(404)
    row = _target(kind, ident)
    if not row:
        abort(404)
    reason = request.form.get("reason", "").strip()[:500]
    if not reason:
        flash("Enter a reason before saving this moderation action.", "error")
        return redirect(url_for("moderation.index"))
    if find_contact(reason, kinds=("email", "phone")):
        flash("Remove email addresses or phone numbers from the reason.", "error")
        return redirect(url_for("moderation.index", q=row["label"]))
    if action == "remove" and row["is_hidden"]:
        flash("This item is already removed.", "error")
        return redirect(url_for("moderation.index", q=row["label"]))
    db = get_db()
    now = iso()
    fields = ""
    try:
        db.execute("BEGIN IMMEDIATE")
        if action in ("remove", "restore"):
            hidden = int(action == "remove")
            table, key = {"organization": ("organization_profiles", "user_id"),
                          "volunteer": ("volunteer_profiles", "user_id"),
                          "opportunity": ("opportunities", "id")}[kind]
            db.execute(f"UPDATE {table} SET is_hidden=? WHERE {key}=?", (hidden, ident))
        else:
            field = request.form.get("field", "")
            value = request.form.get("value", "").strip()
            allowed = {"organization": {"name", "mission", "website"},
                       "volunteer": {"availability_note"},
                       "opportunity": {"title", "description"}}[kind]
            if field not in allowed or find_contact(value, kinds=("email", "phone")):
                raise ValueError("Choose an allowed field and remove any contact information.")
            table, key = {"organization": ("organization_profiles", "user_id"),
                          "volunteer": ("volunteer_profiles", "user_id"),
                          "opportunity": ("opportunities", "id")}[kind]
            db.execute(f"UPDATE {table} SET {field}=? WHERE {key}=?", (value, ident))
            fields = field
        cur = db.execute("INSERT INTO moderation_actions(at,admin_id,target_type,target_id,action,fields,reason) VALUES(?,?,?,?,?,?,?)",
                         (now, g.user["id"], kind, ident, action, fields, reason))
        db.execute("INSERT INTO audit_log(at,actor_id,action,target,detail) VALUES(?,?,?,?,?)",
                   (now, g.user["id"], f"moderation_{action}", f"{kind}:{ident}", fields))
        db.commit()
    except ValueError as exc:
        db.rollback()
        flash(str(exc), "error")
        return redirect(url_for("moderation.index", q=row["label"]))
    except Exception:
        db.rollback()
        flash("The change could not be saved.", "error")
        return redirect(url_for("moderation.index", q=row["label"]))
    _notify_owner(kind, ident, row["owner_id"], action, reason, cur.lastrowid, row["label"])
    flash("Moderation action saved.", "success")
    return redirect(url_for("moderation.index", q=row["label"]))


def _notify_owner(kind, ident, owner_id, action, reason, mod_id, label):
    user = q1("SELECT role,first_name FROM users WHERE id=?", (owner_id,))
    if not user:
        return
    what = {"organization": "your organization", "volunteer": "your profile", "opportunity": label}[kind]
    title = "PCC changed your content"
    line = f"{what}: {action} by PCC."
    email = (f"PCC changed {what}",
             f"Hello {user['first_name']}. PCC {action} {what}. Reason: {reason}. Questions? Call {current_app.config.get('PCC_PHONE','(252) 555-0100')}. Sign in: {current_app.config.get('PUBLIC_BASE_URL','')}/")
    create_notice(owner_id, "N10", f"mod{mod_id}", title, f"{line} Reason: {reason}", email=email)
