"""Sending email. One function, four modes chosen by the MAIL_MODE setting.

console  print the message in the server log (default)
file     save each message as a .eml file; in development they are listed at /dev/outbox
smtp     send for real through an SMTP server (settings in .env)
memory   keep messages in a list; used by the automated tests
"""
import os
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

from flask import current_app

from .db import utcnow


def send_email(to, subject, body):
    app = current_app
    mode = app.config["MAIL_MODE"]

    msg = EmailMessage()
    msg["From"] = app.config["MAIL_FROM"]
    msg["To"] = to
    msg["Subject"] = subject
    msg["Date"] = formatdate(localtime=False)
    msg["Message-ID"] = make_msgid(domain="pcc-connect.local")
    msg.set_content(body)

    if mode == "memory":
        app.extensions.setdefault("outbox", []).append(
            {"to": to, "subject": subject, "body": body}
        )
    elif mode == "file":
        folder = app.config["OUTBOX_DIR"]
        os.makedirs(folder, exist_ok=True)
        stamp = utcnow().strftime("%Y%m%dT%H%M%S")
        safe_to = "".join(c if c.isalnum() else "_" for c in to)[:40]
        path = os.path.join(folder, f"{stamp}-{safe_to}-{abs(hash(subject)) % 10000}.eml")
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
    else:  # console
        app.logger.info("EMAIL to=%s subject=%s\n%s", to, subject, body)


def safe_send(to, subject, body):
    """Send, but never let an email problem break the page the person is on."""
    try:
        send_email(to, subject, body)
        return True
    except Exception:  # noqa: BLE001 - deliberately broad; the failure is logged
        current_app.logger.exception("Could not send email to %s", to)
        return False
