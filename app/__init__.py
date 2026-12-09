"""Pitt County Cares PCC Connect Connect: application factory."""
import os
from datetime import timedelta

from flask import Flask, render_template
from werkzeug.middleware.proxy_fix import ProxyFix

from . import db


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    env = os.environ.get("APP_ENV", "development")

    app.config.update(
        APP_ENV=env,
        APP_NAME="PCC Connect Connect",
        ORG_NAME="Pitt County Cares",
        SECRET_KEY=os.environ.get("SECRET_KEY", ""),
        DATABASE=os.environ.get("DATABASE_PATH", os.path.join(app.instance_path, "pcc.sqlite3")),
        UPLOAD_DIR=os.environ.get("UPLOAD_DIR", os.path.join(app.instance_path, "uploads")),
        OUTBOX_DIR=os.environ.get("OUTBOX_DIR", os.path.join(app.instance_path, "outbox")),
        BACKUP_DIR=os.environ.get("BACKUP_DIR", os.path.join(app.instance_path, "backups")),
        MAIL_MODE=os.environ.get("MAIL_MODE", "outbox"),
        MAIL_FROM=os.environ.get("MAIL_FROM", "Pitt County Cares <no-reply@localhost>"),
        SMTP_HOST=os.environ.get("SMTP_HOST", ""),
        SMTP_PORT=int(os.environ.get("SMTP_PORT", "587")),
        SMTP_USER=os.environ.get("SMTP_USER", ""),
        SMTP_PASSWORD=os.environ.get("SMTP_PASSWORD", ""),
        BREVO_API_KEY=os.environ.get("BREVO_API_KEY", ""),
        PUBLIC_BASE_URL=os.environ.get("PUBLIC_BASE_URL", ""),
        SCHEDULED_JOBS_ENABLED=os.environ.get("SCHEDULED_JOBS_ENABLED", "0") == "1",
        SESSION_COOKIE_NAME="pcc_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=(env == "production"),
        PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
        MAX_CONTENT_LENGTH=3 * 1024 * 1024,
        PASSWORD_MIN_LENGTH=10,
        MIN_AGE=18,
    )
    if test_config:
        app.config.update(test_config)

    if not app.config["SECRET_KEY"]:
        if env == "production":
            raise RuntimeError("SECRET_KEY must be set when APP_ENV=production.")
        app.config["SECRET_KEY"] = "development-only-not-a-secret"
    if env == "production":
        if len(app.config["SECRET_KEY"]) < 32 or app.config["SECRET_KEY"] == "development-only-not-a-secret":
            raise RuntimeError("SECRET_KEY must be at least 32 characters and must not be the development default.")
        if not app.config["PUBLIC_BASE_URL"].startswith("https://"):
            raise RuntimeError("PUBLIC_BASE_URL must start with https:// in production.")

    if os.environ.get("TRUST_PROXY") == "1":
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)

    from . import hooks, auth, profiles, admin, main, cli, opportunities, PCC Connect, connections, notify, accounts, moderation, reports, exports

    hooks.init_app(app)
    cli.init_app(app)
    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(profiles.bp)
    app.register_blueprint(opportunities.bp)
    app.register_blueprint(PCC Connect.bp)
    app.register_blueprint(connections.bp)
    app.register_blueprint(notify.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(accounts.bp)
    app.register_blueprint(moderation.bp)
    app.register_blueprint(reports.bp)
    app.register_blueprint(exports.bp)

    @app.errorhandler(403)
    def forbidden(_e):
        return render_template("main/error.html", code=403, title="You don't have access to that page",
                               message="If you think this is a mistake, please contact Pitt County Cares."), 403

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("main/error.html", code=404, title="We couldn't find that page",
                               message="The link may be old or mistyped."), 404

    @app.errorhandler(413)
    def too_big(_e):
        return render_template("main/error.html", code=413, title="That file is too large",
                               message="Please choose a smaller file and try again."), 413

    @app.errorhandler(500)
    def server_error(_e):
        return render_template("main/error.html", code=500, title="Something went wrong on our side",
                               message="Please try again in a few minutes."), 500

    return app
