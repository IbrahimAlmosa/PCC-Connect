"""Plain-text email delivery for outbox, SMTP, Brevo API and test modes."""
import os
import smtplib
import ssl
import json
import urllib.request
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

from flask import current_app

from .db import utcnow


def _deliver_email(to, subject, body):
    app = current_app
    mode = app.config["MAIL_MODE"]

    msg = EmailMessage()
    msg["From"] = app.config["MAIL_FROM"]
    msg["To"] = to
    msg["Subject"] = subject
    msg["Date"] = formatdate(localtime=False)
    msg["Message-ID"] = make_msgid(domain="pcc-connect.local")
    msg.set_content(body)

    if mode in ("memory", "fake"):
        if app.extensions.get("mail_fail"):
            raise RuntimeError("Fake email service is unavailable.")
        app.extensions.setdefault("outbox", []).append(
            {"to": to, "subject": subject, "body": body}
        )
    elif mode in ("file", "outbox"):
        folder = app.config["OUTBOX_DIR"]
        os.makedirs(folder, exist_ok=True)
        stamp = utcnow().strftime("%Y%m%dT%H%M%S")
        path = os.path.join(folder, f"{stamp}-{make_msgid().strip('<>')}.eml")
        with open(path, "wb") as fh:
            fh.write(bytes(msg))
    elif mode == "smtp":
        host = app.config["SMTP_HOST"]
        if not host:
            raise RuntimeError("MAIL_MODE is smtp but SMTP_HOST is not set.")
        with smtplib.SMTP(host, app.config["SMTP_PORT"], timeout=20) as server:
            server.starttls(context=ssl.create_default_context())
            if app.config["SMTP_USER"]:
                server.login(app.config["SMTP_USER"], app.config["SMTP_PASSWORD"])
            server.send_message(msg)
    elif mode == "api":
        key = app.config.get("BREVO_API_KEY", "")
        if not key:
            raise RuntimeError("MAIL_MODE is api but BREVO_API_KEY is not set.")
        sender = app.config["MAIL_FROM"]
        sender_name, sender_email = (sender.rsplit("<", 1) if "<" in sender else ("Pitt County Cares", sender))
        sender_email = sender_email.rstrip("> ")
        payload = json.dumps({"sender": {"name": sender_name.strip(), "email": sender_email},
                              "to": [{"email": to}], "subject": subject, "textContent": body}).encode()
        request = urllib.request.Request("https://api.brevo.com/v3/smtp/email", data=payload,
             headers={"api-key": key, "accept": "application/json", "content-type": "application/json"})
        with urllib.request.urlopen(request, timeout=20) as response:
            if response.status >= 300:
                raise RuntimeError("Email API rejected the message.")
    elif mode == "console":
        # Compatibility mode for earlier slice installations; do not log message PII.
        app.logger.info("Email prepared (console compatibility mode).")
    else:
        raise RuntimeError("Unsupported MAIL_MODE.")
    return "sent"


def send_email(to, subject, body):
    """Return sent/failed and never propagate a provider failure into a request."""
    try:
        return _deliver_email(to, subject, body)
    except Exception:  # noqa: BLE001 - delivery is deliberately isolated
        current_app.logger.exception("Could not deliver email")
        return "failed"


def safe_send(to, subject, body):
    """Send, but never let an email problem break the page the person is on."""
    try:
        return send_email(to, subject, body) == "sent"
    except Exception:  # noqa: BLE001 - deliberately broad; the failure is logged
        current_app.logger.exception("Could not deliver email")
        return False
