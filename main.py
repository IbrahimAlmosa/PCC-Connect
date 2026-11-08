"""Public pages."""
import os

from flask import Blueprint, abort, current_app, redirect, render_template, url_for, g

from .hooks import home_for

bp = Blueprint("main", __name__)


@bp.route("/")
def home():
    return render_template("main/home.html")


@bp.route("/terms")
def terms():
    return render_template("main/terms.html")


@bp.route("/privacy")
def privacy():
    return render_template("main/privacy.html")


@bp.route("/healthz")
def healthz():
    return {"status": "ok"}


@bp.route("/dev/outbox")
def dev_outbox():
    """Development only: shows emails the app would have sent, so you can click the links."""
    app = current_app
    if app.config["APP_ENV"] == "production" or app.config["MAIL_MODE"] != "file":
        abort(404)
    folder = app.config["OUTBOX_DIR"]
    items = []
    if os.path.isdir(folder):
        from email import policy
        from email.parser import BytesParser
        for name in sorted(os.listdir(folder), reverse=True)[:25]:
            if name.endswith(".eml"):
                with open(os.path.join(folder, name), "rb") as fh:
                    msg = BytesParser(policy=policy.default).parse(fh)
                items.append({
                    "to": msg["To"], "subject": msg["Subject"],
                    "body": msg.get_body(preferencelist=("plain",)).get_content(),
                })
    return render_template("main/outbox.html", items=items)
