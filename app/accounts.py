"""Administrator account actions beyond the slice-1 account screens."""
from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for
import re
import os
from flask import send_file

from .db import audit, get_db, iso, q, q1
from .security import check_password

bp = Blueprint("accounts_admin", __name__, url_prefix="/admin")


@bp.before_request
def admin_only():
    if g.get("user") is None or g.user["role"] != "admin":
        abort(403)


@bp.get("/users/<int:uid>/detail")
def detail(uid):
    user = q1("SELECT id,role,first_name,last_name,email,is_active,created_at,last_login_at,deleted_at,totp_confirmed_at "
              "FROM users WHERE id=?", (uid,))
    if not user:
        abort(404)
    return render_template("admin/account_detail.html", user=user)


@bp.get("/users/<int:uid>")
def detail_alias(uid):
    return detail(uid)


@bp.post("/users/<int:uid>/deactivate")
def deactivate(uid):
    return _active(uid, False)


@bp.post("/users/<int:uid>/reactivate")
def reactivate(uid):
    return _active(uid, True)


@bp.post("/users/<int:uid>/reset-two-step")
def reset_two_step(uid):
    if uid == g.user["id"]:
        flash("You can't do that to your own account.", "error")
        return redirect(url_for("accounts_admin.detail", uid=uid))
    user = q1("SELECT id FROM users WHERE id=?", (uid,))
    if not user:
        abort(404)
    db = get_db()
    with db:
        db.execute("UPDATE users SET totp_secret=NULL,totp_confirmed_at=NULL,totp_last_step=0,session_version=session_version+1 WHERE id=?", (uid,))
        db.execute("DELETE FROM backup_codes WHERE user_id=?", (uid,))
    audit("mfa_reset", g.user["id"], f"user:{uid}")
    flash("Two-step sign-in was reset.", "success")
    return redirect(url_for("accounts_admin.detail", uid=uid))


@bp.route("/users/<int:uid>/delete", methods=["GET", "POST"])
def delete_user(uid):
    if uid == g.user["id"]:
        flash("You can't do that to your own account.", "error")
        return redirect(url_for("accounts_admin.detail", uid=uid))
    user = q1("SELECT id,role,deleted_at,first_name,last_name FROM users WHERE id=?", (uid,))
    if not user:
        abort(404)
    if user["role"] == "admin":
        abort(403)
    errors = []
    if request.method == "POST":
        note = request.form.get("note", "").strip()
        if user["deleted_at"]:
            errors.append("This account has already been deleted.")
        if not note:
            errors.append("Tell us how the person asked.")
        if not request.form.get("confirm"):
            errors.append("Tick the box to confirm that this cannot be undone.")
        if not errors:
            try:
                from .deletion import delete_account
                delete_account(uid, actor_id=g.user["id"], note=note)
            except ValueError as exc:
                errors.append(str(exc))
            except Exception:
                current_app.logger.exception("Account deletion failed")
                errors.append("We couldn't complete the deletion. Nothing was changed.")
            else:
                flash("Account deleted. The person's details have been erased.", "success")
                return redirect(url_for("admin_console.users"))
    return render_template("admin/account_delete.html", user=user, errors=errors), (400 if errors else 200)


def _active(uid, active):
    if uid == g.user["id"]:
        flash("You can't do that to your own account.", "error")
        return redirect(url_for("accounts_admin.detail", uid=uid))
    user = q1("SELECT role FROM users WHERE id=?", (uid,))
    if not user:
        abort(404)
    db = get_db()
    with db:
        db.execute("UPDATE users SET is_active=?,session_version=session_version+1 WHERE id=?",
                   (int(active), uid))
        if user["role"] == "volunteer":
            db.execute("UPDATE volunteer_profiles SET is_hidden=? WHERE user_id=?", (int(not active), uid))
        if user["role"] == "organization":
            db.execute("UPDATE organization_profiles SET is_hidden=? WHERE user_id=?", (int(not active), uid))
    audit("user_activated" if active else "user_deactivated", g.user["id"], f"user:{uid}")
    flash("Account reactivated." if active else "Account deactivated.", "success")
    return redirect(url_for("accounts_admin.detail", uid=uid))


@bp.get("/activity")
def activity():
    sql = ("SELECT a.at,a.action,a.target,a.detail,u.first_name,u.last_name,u.role FROM audit_log a "
           "LEFT JOIN users u ON u.id=a.actor_id WHERE 1=1")
    args = []
    action = request.args.get("action", "")[:60]
    actor = request.args.get("actor", "")[:80]
    start = request.args.get("start", "")
    end = request.args.get("end", "")
    if action:
        sql += " AND a.action=?"; args.append(action)
    if actor:
        sql += " AND (u.first_name LIKE ? OR u.last_name LIKE ?)"; args += [f"%{actor}%"] * 2
    if start:
        sql += " AND substr(a.at,1,10)>=?"; args.append(start)
    if end:
        sql += " AND substr(a.at,1,10)<=?"; args.append(end)
    rows = q(sql + " ORDER BY a.id DESC LIMIT 200", args)
    return render_template("admin/activity.html", rows=rows)


@bp.get("/failed-emails")
def failed_emails():
    rows = q("SELECT n.type,n.attempts,n.created_at,u.role AS recipient_role FROM notifications n "
             "JOIN users u ON u.id=n.user_id WHERE n.channel='email' AND n.delivery_status='failed' "
             "ORDER BY n.created_at DESC LIMIT 200")
    return render_template("admin/failed_emails.html", rows=rows)


@bp.route("/site", methods=["GET", "POST"])
def site_details():
    db = get_db()
    errors = []
    if request.method == "POST":
        phone = request.form.get("pcc_phone", "").strip()
        email = request.form.get("pcc_email", "").strip().lower()
        name = request.form.get("product_name", "").strip()
        if not re.fullmatch(r"[+0-9() .-]{7,24}", phone) or sum(c.isdigit() for c in phone) < 7:
            errors.append("Enter a valid PCC phone number.")
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            errors.append("Enter a valid PCC email address.")
        if not name or len(name) > 60:
            errors.append("Enter a product name up to 60 characters.")
        if not errors:
            now = iso()
            old = {r["key"]: r["value"] for r in q("SELECT key,value FROM site_settings WHERE key IN ('pcc_phone','pcc_email','product_name')")}
            with db:
                for key, value in (("pcc_phone", phone), ("pcc_email", email), ("product_name", name)):
                    if old.get(key) != value:
                        db.execute("UPDATE site_settings SET value=?,updated_at=?,updated_by=? WHERE key=?",
                                   (value, now, g.user["id"], key))
                        audit("site_setting_changed", g.user["id"], f"setting:{key}", "changed")
            flash("Site details saved.", "success")
            return redirect(url_for("accounts_admin.site_details"))
    values = {r["key"]: r["value"] for r in q("SELECT key,value FROM site_settings WHERE key IN ('pcc_phone','pcc_email','product_name')")}
    return render_template("admin/site.html", values=values, errors=errors), (400 if errors else 200)


@bp.route("/backups", methods=["GET", "POST"])
def backups():
    folder = os.path.abspath(current_app.config["BACKUP_DIR"])
    if request.method == "POST":
        name = os.path.basename(request.form.get("file", ""))
        path = os.path.abspath(os.path.join(folder, name))
        if not name or os.path.commonpath([folder, path]) != folder or not os.path.isfile(path):
            abort(404)
        user = q1("SELECT password_hash FROM users WHERE id=?", (g.user["id"],))
        if not check_password(user, request.form.get("password", "")):
            flash("That password did not match.", "error")
            return redirect(url_for("accounts_admin.backups"))
        audit("backup_downloaded", g.user["id"], "backup:file", "downloaded")
        return send_file(path, as_attachment=True, download_name=name)
    files = []
    if os.path.isdir(folder):
        for name in os.listdir(folder):
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                files.append({"name": name, "size": os.path.getsize(path), "date": iso(__import__("datetime").datetime.fromtimestamp(os.path.getmtime(path)))})
    return render_template("admin/backups.html", files=sorted(files, key=lambda x: x["date"], reverse=True))
