"""Accounts: sign-up, sign-in, email confirmation, password reset, settings, and two-step sign-in."""
import sqlite3

from flask import (Blueprint, abort, current_app, flash, g, redirect, render_template,
                   request, session, url_for)

from . import forms
from .db import (attempt_count, audit, clear_attempts, get_db, iso, note_attempt, q, q1, run,
                 utcnow)
from .hooks import home_for, login_required, login_user, needs_mfa, safe_next
from .mailer import safe_send
from .security import (backup_code_hash, check_password, group_secret, hash_password,
                       make_token, new_backup_codes, new_totp_secret, password_fingerprint,
                       password_problems, read_token, totp_uri, verify_totp)

bp = Blueprint("auth", __name__, url_prefix="/account")

VERIFY_SECONDS = 3 * 24 * 3600
RESET_SECONDS = 3600


def _ip():
    return request.remote_addr or "unknown"


def _send_verification(user):
    token = make_token("verify-email", {"uid": user["id"], "email": user["email"]})
    link = url_for("auth.verify_email", token=token, _external=True)
    name = current_app.config["APP_NAME"]
    safe_send(
        user["email"],
        f"Confirm your email for {name}",
        f"Hello {user['first_name'] or 'there'},\n\n"
        f"Please confirm your email address so Pitt County Cares can reach you about your "
        f"account and about volunteer opportunities:\n\n{link}\n\n"
        f"This link works for 3 days. If you did not create an account, you can ignore this message.\n\n"
        f"Pitt County Cares",
    )


# ------------------------------------------------------------------ sign-up

@bp.route("/signup/volunteer", methods=["GET", "POST"])
def signup_volunteer():
    if g.user:
        return redirect(home_for(g.user))
    errors, values = {}, {}
    if request.method == "POST":
        f = request.form
        values = {
            "first_name": forms.text(f, "first_name", 60),
            "last_name": forms.text(f, "last_name", 60),
            "email": forms.text(f, "email", 254).lower(),
            "birth_date": forms.text(f, "birth_date", 10),
        }
        password = f.get("password", "")
        forms.check_required(errors, "first_name", values["first_name"], "Enter your first name.")
        forms.check_required(errors, "last_name", values["last_name"], "Enter your last name.")
        forms.check_email(errors, "email", values["email"])

        birth = forms.parse_birth_date(values["birth_date"])
        if birth is None or birth.year < 1900 or birth > utcnow().date():
            errors["birth_date"] = "Enter your date of birth as month, day, and year."
        elif forms.age_on(birth) < current_app.config["MIN_AGE"]:
            errors["birth_date"] = (
                "Volunteer Connect is open to people 18 and older right now. "
                "Please come back when you turn 18."
            )
        problems = password_problems(password, values["email"], values["first_name"], values["last_name"])
        if problems:
            errors["password"] = " ".join(problems)
        if not f.get("agree"):
            errors["agree"] = "Please confirm that you are 18 or older and agree to the terms."
        if not errors and attempt_count(f"signup:{_ip()}", 60) >= 10:
            errors["form"] = "Too many sign-ups from this connection. Please try again later."
        note_attempt(f"signup:{_ip()}")

        if not errors:
            db = get_db()
            now = iso()
            try:
                with db:
                    cur = db.execute(
                        "INSERT INTO users (email, password_hash, role, first_name, last_name, "
                        "age_confirmed_at, created_at) VALUES (?, ?, 'volunteer', ?, ?, ?, ?)",
                        (values["email"], hash_password(password), values["first_name"],
                         values["last_name"], now, now),
                    )
                    db.execute("INSERT INTO volunteer_profiles (user_id, updated_at) VALUES (?, ?)",
                               (cur.lastrowid, now))
            except sqlite3.IntegrityError:
                errors["email"] = "An account with that email already exists. Try signing in, or reset your password."
            else:
                user = q1("SELECT * FROM users WHERE id = ?", (cur.lastrowid,))
                login_user(user)
                _send_verification(user)
                flash("Welcome. Your account is ready. We sent a confirmation link to your email.", "success")
                return redirect(url_for("profiles.volunteer_home"))
    return render_template("auth/signup_volunteer.html", errors=errors, values=values), (400 if errors else 200)


@bp.route("/signup/organization", methods=["GET", "POST"])
def signup_organization():
    if g.user:
        return redirect(home_for(g.user))
    errors, values = {}, {}
    if request.method == "POST":
        f = request.form
        values = {
            "org_name": forms.text(f, "org_name", 120),
            "first_name": forms.text(f, "first_name", 60),
            "last_name": forms.text(f, "last_name", 60),
            "email": forms.text(f, "email", 254).lower(),
        }
        password = f.get("password", "")
        forms.check_required(errors, "org_name", values["org_name"], "Enter your organization's name.")
        forms.check_required(errors, "first_name", values["first_name"], "Enter the contact person's first name.")
        forms.check_required(errors, "last_name", values["last_name"], "Enter the contact person's last name.")
        forms.check_email(errors, "email", values["email"])
        problems = password_problems(password, values["email"], values["first_name"], values["last_name"])
        if problems:
            errors["password"] = " ".join(problems)
        if not f.get("agree"):
            errors["agree"] = "Please confirm that you agree to the terms."
        if not errors and attempt_count(f"signup:{_ip()}", 60) >= 10:
            errors["form"] = "Too many sign-ups from this connection. Please try again later."
        note_attempt(f"signup:{_ip()}")

        if not errors:
            db = get_db()
            now = iso()
            try:
                with db:
                    cur = db.execute(
                        "INSERT INTO users (email, password_hash, role, first_name, last_name, created_at) "
                        "VALUES (?, ?, 'organization', ?, ?, ?)",
                        (values["email"], hash_password(password), values["first_name"],
                         values["last_name"], now),
                    )
                    db.execute(
                        "INSERT INTO organization_profiles (user_id, name, contact_name, contact_email, "
                        "created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                        (cur.lastrowid, values["org_name"],
                         f"{values['first_name']} {values['last_name']}", values["email"], now, now),
                    )
            except sqlite3.IntegrityError:
                errors["email"] = "An account with that email already exists. Try signing in, or reset your password."
            else:
                user = q1("SELECT * FROM users WHERE id = ?", (cur.lastrowid,))
                login_user(user)
                _send_verification(user)
                flash("Your organization account is created. Pitt County Cares will review it before "
                      "your postings can go live.", "success")
                return redirect(url_for("profiles.organization_home"))
    return render_template("auth/signup_organization.html", errors=errors, values=values), (400 if errors else 200)


# ------------------------------------------------------------------ sign-in and out

@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(home_for(g.user))
    error = None
    nxt = safe_next(request.values.get("next"))
    email = ""
    if request.method == "POST":
        email = forms.text(request.form, "email", 254).lower()
        password = request.form.get("password", "")
        key, ip_key = f"login:{email}", f"loginip:{_ip()}"
        if attempt_count(key, 15) >= 5 or attempt_count(ip_key, 15) >= 40:
            error = "Too many sign-in attempts. Please wait 15 minutes, or reset your password."
        else:
            user = q1("SELECT * FROM users WHERE email = ?", (email,))
            if check_password(user, password) and user["is_active"]:
                clear_attempts(key)
                login_user(user)
                return redirect(nxt or home_for(user))
            note_attempt(key)
            note_attempt(ip_key)
            error = "That email and password don't match. Check them and try again."
    return render_template("auth/login.html", error=error, email=email, next=nxt), (400 if error else 200)


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You are signed out.", "info")
    return redirect(url_for("main.home"))


# ------------------------------------------------------------------ email confirmation

@bp.route("/verify/<token>")
def verify_email(token):
    data = read_token("verify-email", token, VERIFY_SECONDS)
    user = None
    if isinstance(data, dict) and isinstance(data.get("uid"), int):
        user = q1("SELECT * FROM users WHERE id = ?", (data["uid"],))
    ok = bool(user and user["email"].lower() == str(data.get("email", "")).lower())
    if ok and not user["email_verified_at"]:
        run("UPDATE users SET email_verified_at = ? WHERE id = ?", (iso(), user["id"]))
    return render_template("auth/verified.html", ok=ok), (200 if ok else 400)


@bp.route("/verify/resend", methods=["POST"])
@login_required
def resend_verification():
    user = g.user
    if user["email_verified_at"]:
        flash("Your email is already confirmed.", "info")
    elif attempt_count(f"resend:{user['id']}", 1) >= 1:
        flash("We just sent a link. Please wait a minute before asking for another.", "info")
    else:
        note_attempt(f"resend:{user['id']}")
        _send_verification(user)
        flash("We sent a new confirmation link to your email.", "success")
    return redirect(request.referrer and safe_next(_path_only(request.referrer)) or home_for(user))


def _path_only(url):
    from urllib.parse import urlparse
    return urlparse(url).path or "/"


# ------------------------------------------------------------------ password reset

@bp.route("/forgot", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = forms.text(request.form, "email", 254).lower()
        key, ip_key = f"reset:{email}", f"resetip:{_ip()}"
        allowed = attempt_count(key, 60) < 3 and attempt_count(ip_key, 60) < 20
        note_attempt(key)
        note_attempt(ip_key)
        user = q1("SELECT * FROM users WHERE email = ?", (email,)) if allowed else None
        if user and user["is_active"]:
            token = make_token("reset-password", {"uid": user["id"], "fp": password_fingerprint(user)})
            link = url_for("auth.reset_password", token=token, _external=True)
            safe_send(
                user["email"],
                f"Reset your {current_app.config['APP_NAME']} password",
                f"Hello {user['first_name'] or 'there'},\n\n"
                f"Use this link to choose a new password:\n\n{link}\n\n"
                f"The link works for one hour and only once. If you did not ask for this, "
                f"you can ignore this message; your password has not changed.\n\nPitt County Cares",
            )
        # Same answer whether or not the account exists.
        return render_template("auth/forgot_sent.html")
    return render_template("auth/forgot.html")


@bp.route("/reset/<token>", methods=["GET", "POST"])
def reset_password(token):
    data = read_token("reset-password", token, RESET_SECONDS)
    user = None
    if isinstance(data, dict) and isinstance(data.get("uid"), int):
        user = q1("SELECT * FROM users WHERE id = ?", (data["uid"],))
    if not user or not user["is_active"] or data.get("fp") != password_fingerprint(user):
        return render_template("auth/reset_invalid.html"), 400
    error = None
    if request.method == "POST":
        password = request.form.get("password", "")
        problems = password_problems(password, user["email"], user["first_name"], user["last_name"])
        if problems:
            error = " ".join(problems)
        else:
            run(
                "UPDATE users SET password_hash = ?, session_version = session_version + 1, "
                "email_verified_at = COALESCE(email_verified_at, ?) WHERE id = ?",
                (hash_password(password), iso(), user["id"]),
            )
            audit("password_reset", user["id"], user["id"])
            clear_attempts(f"login:{user['email']}")
            flash("Your password is changed. Please sign in.", "success")
            return redirect(url_for("auth.login"))
    return render_template("auth/reset.html", error=error, token=token), (400 if error else 200)


# ------------------------------------------------------------------ settings

@bp.route("/settings")
@login_required
def settings():
    return render_template("auth/settings.html")


@bp.route("/settings/details", methods=["GET", "POST"])
@login_required
def settings_details():
    user = g.user
    errors = {}
    profile = q1("SELECT * FROM volunteer_profiles WHERE user_id = ?", (user["id"],)) \
        if user["role"] == "volunteer" else None
    values = {"first_name": user["first_name"], "last_name": user["last_name"],
              "phone": profile["phone"] if profile else ""}
    if request.method == "POST":
        f = request.form
        values = {"first_name": forms.text(f, "first_name", 60), "last_name": forms.text(f, "last_name", 60),
                  "phone": forms.text(f, "phone", 25)}
        forms.check_required(errors, "first_name", values["first_name"], "Enter your first name.")
        forms.check_required(errors, "last_name", values["last_name"], "Enter your last name.")
        forms.check_phone(errors, "phone", values["phone"])
        if not errors:
            db = get_db()
            with db:
                db.execute("UPDATE users SET first_name = ?, last_name = ? WHERE id = ?",
                           (values["first_name"], values["last_name"], user["id"]))
                if profile is not None:
                    db.execute("UPDATE volunteer_profiles SET phone = ?, updated_at = ? WHERE user_id = ?",
                               (values["phone"], iso(), user["id"]))
            flash("Your details are saved.", "success")
            return redirect(url_for("auth.settings"))
    return render_template("auth/settings_details.html", errors=errors, values=values), (400 if errors else 200)


@bp.route("/settings/password", methods=["GET", "POST"])
@login_required
def settings_password():
    user = g.user
    errors = {}
    if request.method == "POST":
        current = request.form.get("current_password", "")
        new = request.form.get("password", "")
        key = f"pw:{user['id']}"
        if attempt_count(key, 15) >= 5:
            errors["form"] = "Too many tries. Please wait 15 minutes."
        elif not check_password(user, current):
            note_attempt(key)
            errors["current_password"] = "That is not your current password."
        else:
            problems = password_problems(new, user["email"], user["first_name"], user["last_name"])
            if problems:
                errors["password"] = " ".join(problems)
        if not errors:
            run("UPDATE users SET password_hash = ?, session_version = session_version + 1 WHERE id = ?",
                (hash_password(new), user["id"]))
            session["sv"] = user["session_version"] + 1
            audit("password_changed", user["id"], user["id"])
            flash("Your password is changed.", "success")
            return redirect(url_for("auth.settings"))
    return render_template("auth/settings_password.html", errors=errors), (400 if errors else 200)


@bp.route("/delete", methods=["GET", "POST"])
@login_required
def delete_account():
    """Volunteers can delete their own account. Organizations ask PCC (see the settings page)."""
    user = g.user
    if user["role"] != "volunteer":
        abort(403)
    errors = {}
    if request.method == "POST":
        key = f"pw:{user['id']}"
        if attempt_count(key, 15) >= 5:
            errors["form"] = "Too many tries. Please wait 15 minutes."
        elif not check_password(user, request.form.get("password", "")):
            note_attempt(key)
            errors["password"] = "That is not your password."
        elif not request.form.get("confirm"):
            errors["confirm"] = "Please tick the box to confirm."
        else:
            uid = user["id"]
            run("DELETE FROM users WHERE id = ?", (uid,))  # profile, picks, and backup codes cascade
            audit("account_deleted", None, f"volunteer:{uid}")
            session.clear()
            flash("Your account and profile have been deleted.", "info")
            return redirect(url_for("main.home"))
    return render_template("auth/delete.html", errors=errors), (400 if errors else 200)


# ------------------------------------------------------------------ two-step sign-in

@bp.route("/mfa")
@login_required
def mfa_manage():
    if g.user["role"] == "volunteer":
        abort(404)
    return render_template("auth/mfa_manage.html")


@bp.route("/mfa/setup", methods=["GET", "POST"])
@login_required
def mfa_setup():
    user = g.user
    if user["role"] == "volunteer":
        abort(404)
    if user["totp_confirmed_at"]:
        return redirect(url_for("auth.mfa_manage"))
    secret = user["totp_secret"]
    if not secret:
        secret = new_totp_secret()
        run("UPDATE users SET totp_secret = ? WHERE id = ?", (secret, user["id"]))
    error = None
    if request.method == "POST":
        key = f"mfa:{user['id']}"
        if attempt_count(key, 15) >= 6:
            error = "Too many tries. Please wait 15 minutes."
        else:
            step = verify_totp(secret, request.form.get("code", ""), 0)
            if step is None:
                note_attempt(key)
                error = "That code didn't match. Wait for a new code in your app and try again."
            else:
                codes = new_backup_codes()
                db = get_db()
                with db:
                    db.execute("UPDATE users SET totp_confirmed_at = ?, totp_last_step = ? WHERE id = ?",
                               (iso(), step, user["id"]))
                    db.execute("DELETE FROM backup_codes WHERE user_id = ?", (user["id"],))
                    db.executemany("INSERT INTO backup_codes (user_id, code_hash) VALUES (?, ?)",
                                   [(user["id"], backup_code_hash(c)) for c in codes])
                audit("mfa_enabled", user["id"], user["id"])
                session["mfa_ok"] = True
                return render_template("auth/mfa_codes.html", codes=codes, first_time=True)
    uri = totp_uri(secret, user["email"], current_app.config["ORG_NAME"])
    return render_template("auth/mfa_setup.html", secret=group_secret(secret), uri=uri, error=error), \
        (400 if error else 200)


@bp.route("/mfa/verify", methods=["GET", "POST"])
@login_required
def mfa_verify():
    user = g.user
    if not needs_mfa(user):
        return redirect(home_for(user))
    if not user["totp_confirmed_at"]:
        return redirect(url_for("auth.mfa_setup"))
    nxt = safe_next(request.values.get("next"))
    if session.get("mfa_ok"):
        return redirect(nxt or home_for(user))
    error = None
    if request.method == "POST":
        key = f"mfa:{user['id']}"
        if attempt_count(key, 15) >= 6:
            error = "Too many tries. Please wait 15 minutes, then try again."
        else:
            code = request.form.get("code", "")
            ok = False
            step = verify_totp(user["totp_secret"], code, user["totp_last_step"])
            if step is not None:
                # The "< ?" check makes sure a code cannot be used twice, even by two requests at once.
                ok = run("UPDATE users SET totp_last_step = ? WHERE id = ? AND totp_last_step < ?",
                         (step, user["id"], step)).rowcount == 1
            else:
                row = q1("SELECT id FROM backup_codes WHERE user_id = ? AND code_hash = ? AND used_at IS NULL",
                         (user["id"], backup_code_hash(code)))
                if row:
                    ok = run("UPDATE backup_codes SET used_at = ? WHERE id = ? AND used_at IS NULL",
                             (iso(), row["id"])).rowcount == 1
            if ok:
                clear_attempts(key)
                session["mfa_ok"] = True
                return redirect(nxt or home_for(user))
            note_attempt(key)
            error = "That code didn't work. Enter the 6-digit code from your app, or one of your backup codes."
    left = q1("SELECT COUNT(*) AS n FROM backup_codes WHERE user_id = ? AND used_at IS NULL", (user["id"],))["n"]
    return render_template("auth/mfa_verify.html", error=error, next=nxt, codes_left=left), (400 if error else 200)


@bp.route("/mfa/codes", methods=["POST"])
@login_required
def mfa_new_codes():
    user = g.user
    if user["role"] == "volunteer" or not user["totp_confirmed_at"]:
        abort(404)
    key = f"pw:{user['id']}"
    if attempt_count(key, 15) >= 5 or not check_password(user, request.form.get("password", "")):
        note_attempt(key)
        flash("That password didn't match, so no new codes were made.", "error")
        return redirect(url_for("auth.mfa_manage"))
    codes = new_backup_codes()
    db = get_db()
    with db:
        db.execute("DELETE FROM backup_codes WHERE user_id = ?", (user["id"],))
        db.executemany("INSERT INTO backup_codes (user_id, code_hash) VALUES (?, ?)",
                       [(user["id"], backup_code_hash(c)) for c in codes])
    audit("mfa_codes_regenerated", user["id"], user["id"])
    return render_template("auth/mfa_codes.html", codes=codes, first_time=False)


@bp.route("/mfa/disable", methods=["POST"])
@login_required
def mfa_disable():
    user = g.user
    if user["role"] != "organization":
        abort(403)  # required for administrators, not offered to volunteers
    key = f"pw:{user['id']}"
    if attempt_count(key, 15) >= 5 or not check_password(user, request.form.get("password", "")):
        note_attempt(key)
        flash("That password didn't match, so two-step sign-in is still on.", "error")
        return redirect(url_for("auth.mfa_manage"))
    db = get_db()
    with db:
        db.execute("UPDATE users SET totp_secret = NULL, totp_confirmed_at = NULL, totp_last_step = 0 "
                   "WHERE id = ?", (user["id"],))
        db.execute("DELETE FROM backup_codes WHERE user_id = ?", (user["id"],))
    audit("mfa_disabled", user["id"], user["id"])
    flash("Two-step sign-in is turned off.", "info")
    return redirect(url_for("auth.settings"))
