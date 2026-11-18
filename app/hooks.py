"""Things that run on every request: who is signed in, CSRF checks, the two-step gate,
security headers, and helpers the page templates use."""
from datetime import datetime
from functools import wraps

from flask import abort, g, redirect, render_template, request, session, url_for

from .db import iso, q, q1, run
from .security import csrf_ok, csrf_token

# Pages a person may open before finishing two-step sign-in.
MFA_EXEMPT = {
    "static", "main.home", "main.terms", "main.privacy", "main.healthz",
    "auth.mfa_verify", "auth.mfa_setup", "auth.logout",
}


def needs_mfa(user):
    """Required for administrators; optional for organizations once they turn it on."""
    return user["role"] == "admin" or user["totp_confirmed_at"] is not None


def safe_next(target):
    """Only follow 'next' links that stay on this site."""
    if target and target.startswith("/") and not target.startswith("//") and "\\" not in target:
        return target
    return None


def home_for(user):
    if user["role"] == "admin":
        return url_for("admin_console.index")
    if user["role"] == "organization":
        return url_for("profiles.organization_home")
    return url_for("profiles.volunteer_home")


def login_user(user):
    session.clear()
    session["uid"] = user["id"]
    session["sv"] = user["session_version"]
    session["mfa_ok"] = False
    session.permanent = True
    run("UPDATE users SET last_login_at = ? WHERE id = ?", (iso(), user["id"]))


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            target = request.full_path.rstrip("?") if request.method == "GET" else None
            return redirect(url_for("auth.login", next=target))
        return view(*args, **kwargs)
    return wrapped


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if g.user["role"] not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def init_app(app):
    @app.before_request
    def load_user():
        g.user = None
        if request.endpoint == "static":
            return
        uid = session.get("uid")
        if uid:
            row = q1("SELECT * FROM users WHERE id = ?", (uid,))
            if row and row["is_active"] and row["session_version"] == session.get("sv"):
                g.user = row
            else:
                session.clear()

    @app.before_request
    def csrf_protect():
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            if not csrf_ok(request.form.get("csrf_token", "")):
                return render_template(
                    "main/error.html", code=400, title="That page expired",
                    message="Please go back, reload the page, and try again.",
                ), 400

    @app.before_request
    def mfa_gate():
        user = g.user
        if user is None or request.endpoint in MFA_EXEMPT or request.endpoint is None:
            return None
        if needs_mfa(user) and not session.get("mfa_ok"):
            if user["totp_confirmed_at"]:
                return redirect(url_for("auth.mfa_verify", next=request.full_path.rstrip("?")
                                        if request.method == "GET" else None))
            return redirect(url_for("auth.mfa_setup"))
        return None

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        if request.endpoint not in {"main.home", "main.terms", "main.privacy", "main.healthz"}:
            response.headers.setdefault("X-Robots-Tag", "noindex, nofollow")
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
            "form-action 'self'; frame-ancestors 'none'; base-uri 'self'",
        )
        if request.endpoint not in (None, "static"):
            response.headers.setdefault("Cache-Control", "no-store")
        return response

    app.jinja_env.globals["csrf_token"] = csrf_token  # also visible inside imported macros

    @app.context_processor
    def inject_globals():
        user = g.get("user")
        notif_count = 0
        show_notifications = bool(user and user["role"] == "volunteer")
        if user and user["role"] == "organization":
            org = q1("SELECT status FROM organization_profiles WHERE user_id=?", (user["id"],))
            show_notifications = bool(org and org["status"] == "approved")
        if show_notifications:
            from .notify import unread_count
            notif_count = unread_count(user["id"])
        site = {r["key"]: r["value"] for r in q("SELECT key,value FROM site_settings WHERE key IN ('product_name','pcc_phone','pcc_email')")}
        return {
            "current_user": user,
            "home_url": home_for(user) if user else url_for("main.home"),
            "app_name": site.get("product_name", app.config["APP_NAME"]),
            "pcc_phone": site.get("pcc_phone", "(252) 555-0100"),
            "pcc_email": site.get("pcc_email", ""),
            "org_name": app.config["ORG_NAME"],
            "dev_outbox": app.config["APP_ENV"] != "production" and app.config["MAIL_MODE"] in ("file", "outbox"),
            "show_notifications": show_notifications,
            "notification_count": notif_count,
        }

    @app.template_filter("date")
    def format_date(value):
        if not value:
            return ""
        try:
            return datetime.fromisoformat(value).strftime("%b %-d, %Y")
        except ValueError:
            return value

    @app.template_filter("fromjson")
    def from_json(value):
        import json
        try:
            return json.loads(value or "[]")
        except ValueError:
            return []
