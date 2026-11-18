"""Idempotent scheduled maintenance jobs and backups."""
import os
import shutil
import sqlite3
import tempfile
import zipfile
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from flask import current_app

from .db import get_db, iso, q, q1, utcnow
from .notify import create_notice

EASTERN = ZoneInfo("America/New_York")


def now_utc():
    configured = current_app.config.get("CLOCK_NOW")
    if configured:
        return configured.astimezone(timezone.utc)
    return utcnow()


def run_job(name, worker, now=None):
    db = get_db()
    now = now or now_utc()
    now_text = now.isoformat(timespec="seconds")
    db.execute("BEGIN IMMEDIATE")
    active = db.execute("SELECT id,started_at FROM job_runs WHERE job=? AND status='running' ORDER BY id DESC LIMIT 1", (name,)).fetchone()
    if active:
        age = now - datetime.fromisoformat(active["started_at"])
        if age > timedelta(minutes=60):
            db.execute("UPDATE job_runs SET status='failed',finished_at=?,detail='Did not finish' WHERE id=?",
                       (now_text, active["id"]))
        else:
            db.commit()
            return "Another run is in progress.", False
    if name == "send-reminders":
        local_day = now.astimezone(EASTERN).date().isoformat()
        # started_at is UTC; compare its Eastern day in Python for the boundary.
        ran = any(datetime.fromisoformat(r["started_at"]).astimezone(EASTERN).date().isoformat() == local_day
                  and r["detail"] != "Nothing due." for r in db.execute(
                      "SELECT started_at,detail FROM job_runs WHERE job=? AND status='ok' ORDER BY id DESC LIMIT 10", (name,)).fetchall())
        if ran:
            cur = db.execute("INSERT INTO job_runs(job,started_at,finished_at,status,detail) VALUES(?,?,?,'ok','Nothing due.')",
                             (name, now_text, now_text))
            db.commit()
            return "Nothing due.", True
    cur = db.execute("INSERT INTO job_runs(job,started_at,status,detail) VALUES(?,?,'running','')", (name, now_text))
    run_id = cur.lastrowid
    db.commit()
    try:
        detail = worker(now)
        db.execute("UPDATE job_runs SET finished_at=?,status='ok',detail=? WHERE id=?",
                   (now_utc().isoformat(timespec="seconds"), (detail or "Completed")[:200], run_id))
        db.commit()
        return detail or "Completed", True
    except Exception as exc:
        message = str(exc)[:200] or "Job failed."
        db.execute("UPDATE job_runs SET finished_at=?,status='failed',detail=? WHERE id=?",
                   (now_utc().isoformat(timespec="seconds"), message, run_id))
        db.commit()
        raise RuntimeError(message) from exc


def send_reminders(now=None):
    def work(clock):
        local = clock.astimezone(EASTERN)
        settings = {r["key"]: r["value"] for r in q("SELECT key,value FROM site_settings")}
        if local.hour < int(settings.get("reminder_hour", 8)):
            return "Nothing due."
        tomorrow = local.date() + timedelta(days=1)
        local_now = local.replace(tzinfo=None).isoformat(timespec="minutes")
        db = get_db()
        db.execute("BEGIN IMMEDIATE")
        db.execute("UPDATE opportunities SET status='expired',updated_at=? WHERE deleted_at IS NULL "
                   "AND status IN ('active','paused','filled') AND ((recurrence='none' AND end_at<?) OR "
                   "(recurrence='weekly' AND expires_on<?))", (iso(clock), local_now, local.date().isoformat()))
        db.commit()
        matches = q("SELECT c.id AS connection_id,c.interest_id,i.volunteer_id,o.organization_id,o.id AS opportunity_id,"
                    "o.title,o.start_at,o.end_at,o.recurrence,o.expires_on,v.first_name AS vol_first,"
                    "org.name AS org_name,org_user.first_name AS org_first FROM connections c "
                    "JOIN interests i ON i.id=c.interest_id JOIN opportunities o ON o.id=i.opportunity_id "
                    "JOIN users v ON v.id=i.volunteer_id JOIN users org_user ON org_user.id=o.organization_id "
                    "JOIN organization_profiles org ON org.user_id=o.organization_id WHERE c.status='confirmed' "
                    "AND o.deleted_at IS NULL AND o.status='active' AND "
                    "((substr(o.start_at,1,10)=? AND o.end_at>=?) OR "
                    "(o.recurrence='weekly' AND o.expires_on>=? AND strftime('%w',substr(o.start_at,1,10))=strftime('%w',?)))",
                    (tomorrow.isoformat(), local_now, tomorrow.isoformat(), tomorrow.isoformat()))
        for row in matches:
            start = datetime.fromisoformat(row["start_at"])
            date_label = tomorrow.strftime("%B ") + str(tomorrow.day)
            time_label = start.strftime("%I:%M %p").lstrip("0")
            event = f"conn{row['connection_id']}:{tomorrow.isoformat()}"
            for uid, first, other in ((row["volunteer_id"], row["vol_first"], row["org_name"]),
                                      (row["organization_id"], row["org_first"], row["vol_first"])):
                link = current_app.config.get("PUBLIC_BASE_URL", "").rstrip("/") + "/notifications"
                create_notice(uid, "N7", event, "Reminder",
                              f"{row['title']} starts tomorrow at {time_label}.",
                              opportunity_id=row["opportunity_id"], connection_id=row["connection_id"],
                              email=(f"Reminder: {row['title']} on {date_label}",
                                     f"Hello {first}. This is a reminder that {row['title']} is on {date_label} at {time_label}. {link}\nYou can turn reminder emails off in Account settings."))
        ending = q("SELECT o.id,o.organization_id,o.title,o.expires_on,ou.first_name,ou.email_reminders "
                   "FROM opportunities o JOIN users ou ON ou.id=o.organization_id WHERE o.status='active' "
                   "AND o.deleted_at IS NULL AND COALESCE(o.expires_on,substr(o.end_at,1,10))=?", ((local.date()+timedelta(days=3)).isoformat(),))
        for row in ending:
            link = current_app.config.get("PUBLIC_BASE_URL", "").rstrip("/") + "/organization/opportunities"
            end_date = row["expires_on"] or (q1("SELECT end_at FROM opportunities WHERE id=?", (row["id"],))["end_at"][:10])
            create_notice(row["organization_id"], "N9", f"opp{row['id']}:{end_date}",
                          "Opportunity ending soon", f"{row['title']} ends on {end_date}.",
                          opportunity_id=row["id"], email=(f"{row['title']} ends on {end_date}",
                          f"Hello {row['first_name']}. {row['title']} ends on {end_date}. Sign in to extend or mark filled: {link}"))
        return f"Expired opportunities and sent {len(matches)*2} reminders and {len(ending)} ending notices."
    return run_job("send-reminders", work, now)


def retry_emails(now=None):
    def work(clock):
        cutoff = (clock - timedelta(minutes=10)).isoformat(timespec="seconds")
        rows = q("SELECT n.id,n.subject,n.body,n.attempts,u.email FROM notifications n JOIN users u ON u.id=n.user_id "
                 "WHERE n.channel='email' AND n.attempts<3 AND ((n.delivery_status='failed') OR "
                 "(n.delivery_status='pending' AND n.created_at<=?)) ORDER BY n.id", (cutoff,))
        from .mailer import send_email
        db = get_db()
        sent = 0
        for row in rows:
            status = send_email(row["email"], row["subject"], row["body"])
            db.execute("UPDATE notifications SET delivery_status=?,attempts=attempts+1,sent_at=? WHERE id=?",
                       (status, iso() if status == "sent" else None, row["id"]))
            sent += status == "sent"
        db.commit()
        return f"Retried {len(rows)} emails; sent {sent}."
    return run_job("retry-emails", work, now)


def _backup_files(folder):
    names = [n for n in os.listdir(folder) if n.lower().endswith(".zip") and os.path.isfile(os.path.join(folder,n))]
    names.sort(key=lambda n: os.path.getmtime(os.path.join(folder,n)), reverse=True)
    keep = set(names[:14])
    monthly = {}
    for name in sorted(names, key=lambda n: os.path.getmtime(os.path.join(folder,n))):
        dt = datetime.fromtimestamp(os.path.getmtime(os.path.join(folder,name)), timezone.utc)
        monthly.setdefault((dt.year,dt.month), name)
    for month in sorted(monthly, reverse=True)[:3]:
        keep.add(monthly[month])
    for name in names:
        if name not in keep:
            os.remove(os.path.join(folder,name))


def backup(now=None):
    def work(clock):
        folder = current_app.config["BACKUP_DIR"]
        os.makedirs(folder, exist_ok=True)
        stamp = clock.strftime("%Y%m%d-%H%M%S")
        destination = os.path.join(folder, f"pcc-{stamp}.zip")
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            db_copy = os.path.join(temp, "pcc.sqlite3")
            source = sqlite3.connect(current_app.config["DATABASE"])
            target = sqlite3.connect(db_copy)
            try:
                source.backup(target)
            finally:
                target.close(); source.close()
            with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
                archive.write(db_copy, "pcc.sqlite3")
                logo_dir = current_app.config["UPLOAD_DIR"]
                if os.path.isdir(logo_dir):
                    for root, _dirs, files in os.walk(logo_dir):
                        for name in files:
                            path = os.path.join(root, name)
                            archive.write(path, os.path.join("uploads", os.path.relpath(path, logo_dir)))
        _backup_files(folder)
        return f"Created {os.path.basename(destination)}."
    return run_job("backup", work, now)


def purge_old(now=None):
    def work(clock):
        db = get_db()
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM notifications WHERE created_at<?", ((clock-timedelta(days=365)).isoformat(),))
        db.execute("DELETE FROM audit_log WHERE at<?", ((clock-timedelta(days=365*3)).isoformat(),))
        db.execute("DELETE FROM attempts WHERE at<?", ((clock-timedelta(hours=24)).isoformat(),))
        db.execute("DELETE FROM invitations WHERE expires_at<?", ((clock-timedelta(hours=24)).isoformat(),))
        db.commit()
        return "Removed expired notices, old log entries, sign-in attempts and invitations."
    return run_job("purge-old", work, now)


def restore_backup(filename, replace=False):
    path = os.path.abspath(filename)
    if not os.path.isfile(path):
        raise ValueError("Backup file was not found.")
    database = os.path.abspath(current_app.config["DATABASE"])
    if os.path.exists(database) and not replace:
        raise ValueError("Database already exists. Add --replace after stopping the web app.")
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if any(n.startswith("/") or ".." in n.split("/") for n in names) or "pcc.sqlite3" not in names:
            raise ValueError("Backup archive is not valid.")
        upload_dir = os.path.abspath(current_app.config["UPLOAD_DIR"])
        for name in names:
            if name.startswith("uploads/"):
                target = os.path.abspath(os.path.join(upload_dir, name[len("uploads/"):]))
                if os.path.commonpath([upload_dir,target]) != upload_dir:
                    raise ValueError("Backup archive contains an invalid file path.")
        with tempfile.TemporaryDirectory() as temp:
            archive.extract("pcc.sqlite3", temp)
            integrity = sqlite3.connect(os.path.join(temp,"pcc.sqlite3")).execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok":
                raise ValueError("Backup database failed its integrity check.")
            if replace and os.path.exists(database):
                shutil.copy2(database, database + ".before-restore")
            os.makedirs(os.path.dirname(database), exist_ok=True)
            shutil.copy2(os.path.join(temp,"pcc.sqlite3"), database)
            for name in names:
                if name.startswith("uploads/"):
                    relative = name[len("uploads/"):]
                    target = os.path.abspath(os.path.join(upload_dir, relative))
                    if os.path.commonpath([os.path.abspath(upload_dir),target]) != os.path.abspath(upload_dir):
                        raise ValueError("Backup archive contains an invalid file path.")
                    os.makedirs(os.path.dirname(target),exist_ok=True)
                    with archive.open(name) as source, open(target,"wb") as dest:
                        shutil.copyfileobj(source,dest)
