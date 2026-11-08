"""Volunteer profiles (four parts) and organization profiles."""
import io
import json
import os
import re
import secrets

from flask import (Blueprint, abort, current_app, flash, g, redirect, render_template, request,
                   send_from_directory, url_for)

from . import forms
from .db import get_db, iso, q, q1, run
from .hooks import home_for, login_required, role_required

bp = Blueprint("profiles", __name__)

DAYS = [("mon", "Monday"), ("tue", "Tuesday"), ("wed", "Wednesday"), ("thu", "Thursday"),
        ("fri", "Friday"), ("sat", "Saturday"), ("sun", "Sunday")]
TIMES = [("morning", "Mornings (6 am to noon)"), ("afternoon", "Afternoons (noon to 5 pm)"),
         ("evening", "Evenings (5 pm to 9 pm)")]
COMMITMENTS = [("one_time", "One-time events"), ("short_term", "Short-term projects"),
               ("ongoing", "Ongoing or recurring")]
SEASONS = [("year_round", "Year-round"), ("school_year", "During the school year"),
           ("summer", "Summer only"), ("specific", "Specific dates only")]
FORMATS = [("in_person", "In person"), ("remote", "Remote or online"), ("either", "Either is fine")]
TRAVEL = [5, 10, 25, 50]

STEPS = [
    ("like", "What you like to do", "Choose the causes you care about."),
    ("willing", "What you are willing to do", "Choose the kinds of help you would accept."),
    ("can", "What you can do", "Skills, credentials, and languages. This part is optional."),
    ("when", "When and where", "Your schedule and how far you can travel."),
]
STEP_KEYS = [s[0] for s in STEPS]


# ------------------------------------------------------------------ shared helpers

def active_terms(kind):
    return q("SELECT * FROM terms WHERE kind = ? AND is_active = 1 ORDER BY category, sort, name", (kind,))


def picked_ids(uid, kind):
    rows = q("SELECT t.id FROM profile_terms p JOIN terms t ON t.id = p.term_id "
             "WHERE p.user_id = ? AND t.kind = ? AND t.is_active = 1", (uid, kind))
    return {r["id"] for r in rows}


def picked_terms(uid, kind):
    return q("SELECT t.* FROM profile_terms p JOIN terms t ON t.id = p.term_id "
             "WHERE p.user_id = ? AND t.kind = ? AND t.is_active = 1 ORDER BY t.category, t.sort, t.name",
             (uid, kind))


def set_picks(db, uid, kind, ids):
    db.execute("DELETE FROM profile_terms WHERE user_id = ? AND term_id IN "
               "(SELECT id FROM terms WHERE kind = ?)", (uid, kind))
    db.executemany("INSERT INTO profile_terms (user_id, term_id) VALUES (?, ?)", [(uid, i) for i in ids])


def group_by_category(rows):
    groups = {}
    for r in rows:
        groups.setdefault(r["category"], []).append(r)
    return groups


def labels(pairs, codes):
    lookup = dict(pairs)
    return [lookup[c] for c in codes if c in lookup]


# ------------------------------------------------------------------ volunteer

def volunteer_progress(uid):
    p = q1("SELECT * FROM volunteer_profiles WHERE user_id = ?", (uid,))
    done = {
        "like": bool(picked_ids(uid, "cause")),
        "willing": bool(picked_ids(uid, "role")),
        "can": bool(picked_ids(uid, "skill") or p["credentials_note"]),
        "when": bool(json.loads(p["days"]) and p["city"]),
    }
    ready = done["like"] and done["willing"] and done["when"]
    return p, done, ready


@bp.route("/volunteer")
@role_required("volunteer")
def volunteer_home():
    uid = g.user["id"]
    p, done, ready = volunteer_progress(uid)
    summary = {
        "causes": picked_terms(uid, "cause"),
        "roles": picked_terms(uid, "role"),
        "skills": group_by_category(picked_terms(uid, "skill")),
        "days": labels(DAYS, json.loads(p["days"])),
        "times": labels(TIMES, json.loads(p["times"])),
        "commitments": labels(COMMITMENTS, json.loads(p["commitments"])),
        "season": dict(SEASONS).get(p["seasonality"], ""),
        "format": dict(FORMATS).get(p["format"], ""),
    }
    return render_template("profiles/volunteer_home.html", steps=STEPS, done=done, ready=ready,
                           p=p, summary=summary)


@bp.route("/volunteer/profile/<step>", methods=["GET", "POST"])
@role_required("volunteer")
def volunteer_step(step):
    if step not in STEP_KEYS:
        abort(404)
    uid = g.user["id"]
    p = q1("SELECT * FROM volunteer_profiles WHERE user_id = ?", (uid,))
    errors = {}
    meta = next(x for x in STEPS if x[0] == step)
    ctx = {"step": step, "steps": STEPS, "errors": errors, "step_title": meta[1], "step_hint": meta[2],
           "step_no": STEP_KEYS.index(step) + 1, "days": DAYS, "times": TIMES,
           "commitments": COMMITMENTS, "seasons": SEASONS, "formats": FORMATS, "travel": TRAVEL}

    if step == "like":
        terms = active_terms("cause")
        ctx.update(terms=terms, chosen=picked_ids(uid, "cause"))
    elif step == "willing":
        terms = active_terms("role")
        ctx.update(terms=terms, chosen=picked_ids(uid, "role"))
    elif step == "can":
        terms = active_terms("skill")
        ctx.update(groups=group_by_category(terms), chosen=picked_ids(uid, "skill"),
                   note=p["credentials_note"])
    else:
        ctx.update(v={
            "days": json.loads(p["days"]), "times": json.loads(p["times"]),
            "commitments": json.loads(p["commitments"]), "seasonality": p["seasonality"],
            "format": p["format"], "travel_miles": p["travel_miles"], "city": p["city"],
            "zip_code": p["zip_code"], "availability_note": p["availability_note"],
        })

    if request.method == "POST":
        f = request.form
        db = get_db()
        if step in ("like", "willing"):
            kind = "cause" if step == "like" else "role"
            ids = forms.pick_ids(f, "pick", {t["id"] for t in terms})
            ctx["chosen"] = set(ids)
            if not ids:
                errors["pick"] = ("Choose at least one cause so we can show you relevant opportunities."
                                  if step == "like" else
                                  "Choose at least one kind of help you would be willing to do.")
            else:
                with db:
                    set_picks(db, uid, kind, ids)
        elif step == "can":
            ids = forms.pick_ids(f, "pick", {t["id"] for t in terms})
            note = forms.text(f, "credentials_note", 300)
            ctx.update(chosen=set(ids), note=note)
            with db:
                set_picks(db, uid, "skill", ids)
                db.execute("UPDATE volunteer_profiles SET credentials_note = ?, updated_at = ? WHERE user_id = ?",
                           (note, iso(), uid))
        else:
            v = {
                "days": forms.pick_codes(f, "days", {c for c, _ in DAYS}),
                "times": forms.pick_codes(f, "times", {c for c, _ in TIMES}),
                "commitments": forms.pick_codes(f, "commitments", {c for c, _ in COMMITMENTS}),
                "seasonality": f.get("seasonality", ""),
                "format": f.get("format", ""),
                "travel_miles": f.get("travel_miles", ""),
                "city": forms.text(f, "city", 80),
                "zip_code": forms.text(f, "zip_code", 5),
                "availability_note": forms.text(f, "availability_note", 300),
            }
            ctx["v"] = v
            if not v["days"]:
                errors["days"] = "Choose at least one day you could help."
            if not v["commitments"]:
                errors["commitments"] = "Choose at least one kind of commitment."
            if v["seasonality"] not in dict(SEASONS):
                errors["seasonality"] = "Choose when during the year you are available."
            if v["format"] not in dict(FORMATS):
                errors["format"] = "Choose whether you prefer in-person or remote help."
            miles = int(v["travel_miles"]) if str(v["travel_miles"]).isdigit() else None
            if miles not in TRAVEL:
                if v["format"] == "remote":
                    miles = 25
                else:
                    errors["travel_miles"] = "Choose how far you can travel."
            forms.check_required(errors, "city", v["city"], "Enter the city or town where you live.")
            forms.check_zip(errors, "zip_code", v["zip_code"])
            if not errors:
                run("UPDATE volunteer_profiles SET days = ?, times = ?, commitments = ?, seasonality = ?, "
                    "format = ?, travel_miles = ?, city = ?, zip_code = ?, availability_note = ?, "
                    "updated_at = ? WHERE user_id = ?",
                    (json.dumps(v["days"]), json.dumps(v["times"]), json.dumps(v["commitments"]),
                     v["seasonality"], v["format"], miles, v["city"], v["zip_code"],
                     v["availability_note"], iso(), uid))
        if not errors:
            idx = STEP_KEYS.index(step)
            if idx + 1 < len(STEP_KEYS):
                flash("Saved.", "success")
                return redirect(url_for("profiles.volunteer_step", step=STEP_KEYS[idx + 1]))
            flash("Your profile is saved.", "success")
            return redirect(url_for("profiles.volunteer_home"))
    ctx["errors"] = errors
    return render_template("profiles/volunteer_step.html", **ctx), (400 if errors else 200)


# ------------------------------------------------------------------ organization

def org_missing(org, cause_count):
    """Return what is still needed before PCC can review the profile."""
    missing = []
    if not org["mission"]:
        missing.append("a short mission statement")
    if not cause_count:
        missing.append("at least one cause area")
    if not org["city"]:
        missing.append("your city or town")
    if not org["contact_name"] or not org["contact_email"]:
        missing.append("a contact person and email")
    return missing


@bp.route("/organization")
@role_required("organization")
def organization_home():
    uid = g.user["id"]
    org = q1("SELECT * FROM organization_profiles WHERE user_id = ?", (uid,))
    causes = picked_terms(uid, "cause")
    return render_template("profiles/organization_home.html", org=org, causes=causes,
                           missing=org_missing(org, len(causes)))


@bp.route("/organization/profile", methods=["GET", "POST"])
@role_required("organization")
def organization_edit():
    uid = g.user["id"]
    org = q1("SELECT * FROM organization_profiles WHERE user_id = ?", (uid,))
    terms = active_terms("cause")
    errors = {}
    values = {k: org[k] for k in ("name", "mission", "city", "zip_code", "contact_name",
                                  "contact_email", "contact_phone", "website")}
    chosen = picked_ids(uid, "cause")

    if request.method == "POST":
        f = request.form
        values = {
            "name": forms.text(f, "name", 120), "mission": forms.text(f, "mission", 1000),
            "city": forms.text(f, "city", 80), "zip_code": forms.text(f, "zip_code", 5),
            "contact_name": forms.text(f, "contact_name", 120),
            "contact_email": forms.text(f, "contact_email", 254).lower(),
            "contact_phone": forms.text(f, "contact_phone", 25),
            "website": forms.text(f, "website", 200),
        }
        ids = forms.pick_ids(f, "pick", {t["id"] for t in terms})
        chosen = set(ids)
        forms.check_required(errors, "name", values["name"], "Enter your organization's name.")
        forms.check_required(errors, "mission", values["mission"], "Add a short mission statement.")
        if not ids:
            errors["pick"] = "Choose at least one cause area."
        forms.check_required(errors, "city", values["city"], "Enter your city or town.")
        forms.check_zip(errors, "zip_code", values["zip_code"])
        forms.check_required(errors, "contact_name", values["contact_name"], "Enter a contact person.")
        forms.check_email(errors, "contact_email", values["contact_email"])
        forms.check_phone(errors, "contact_phone", values["contact_phone"])
        values["website"] = forms.check_website(errors, "website", values["website"])

        logo_name = org["logo_filename"]
        new_logo = None
        upload = request.files.get("logo")
        if upload and upload.filename:
            try:
                new_logo = save_logo(upload)
            except ValueError as exc:
                errors["logo"] = str(exc)
        elif f.get("remove_logo"):
            logo_name = ""

        if not errors:
            if new_logo:
                logo_name = new_logo
            db = get_db()
            with db:
                db.execute(
                    "UPDATE organization_profiles SET name = ?, mission = ?, city = ?, zip_code = ?, "
                    "contact_name = ?, contact_email = ?, contact_phone = ?, website = ?, "
                    "logo_filename = ?, updated_at = ? WHERE user_id = ?",
                    (values["name"], values["mission"], values["city"], values["zip_code"],
                     values["contact_name"], values["contact_email"], values["contact_phone"],
                     values["website"], logo_name, iso(), uid),
                )
                set_picks(db, uid, "cause", ids)
            if logo_name != org["logo_filename"]:
                delete_logo(org["logo_filename"])
            flash("Your organization profile is saved.", "success")
            return redirect(url_for("profiles.organization_home"))
        if new_logo:
            delete_logo(new_logo)

    return render_template("profiles/organization_edit.html", org=org, terms=terms, chosen=chosen,
                           values=values, errors=errors), (400 if errors else 200)


@bp.route("/organization/resubmit", methods=["POST"])
@role_required("organization")
def organization_resubmit():
    uid = g.user["id"]
    org = q1("SELECT * FROM organization_profiles WHERE user_id = ?", (uid,))
    if org["status"] == "rejected":
        run("UPDATE organization_profiles SET status = 'pending', updated_at = ? WHERE user_id = ?",
            (iso(), uid))
        flash("Thank you. Pitt County Cares will take another look.", "success")
    return redirect(url_for("profiles.organization_home"))


# ------------------------------------------------------------------ logos

LOGO_NAME = re.compile(r"^[a-f0-9]{16}\.(png|jpg)$")
MAX_LOGO_BYTES = 1_000_000


def _logo_dir():
    path = os.path.join(current_app.config["UPLOAD_DIR"], "logos")
    os.makedirs(path, exist_ok=True)
    return path


def save_logo(upload):
    """Check the image, shrink it, strip its hidden data, and save it under a random name."""
    from PIL import Image, UnidentifiedImageError

    data = upload.read(MAX_LOGO_BYTES + 1)
    if len(data) > MAX_LOGO_BYTES:
        raise ValueError("That image is larger than 1 MB. Please choose a smaller one.")
    try:
        img = Image.open(io.BytesIO(data))
        if img.format not in ("PNG", "JPEG", "WEBP"):
            raise ValueError("Please upload a PNG or JPG image.")
        if img.width * img.height > 25_000_000:
            raise ValueError("That image is too large. Please choose one under 5000 pixels wide.")
        img.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise ValueError("We couldn't read that file. Please upload a PNG or JPG image.")
    has_alpha = img.mode in ("RGBA", "LA", "P") and "transparency" in img.info or img.mode in ("RGBA", "LA")
    img = img.convert("RGBA" if has_alpha else "RGB")
    img.thumbnail((400, 400))
    name = f"{secrets.token_hex(8)}.{'png' if has_alpha else 'jpg'}"
    img.save(os.path.join(_logo_dir(), name), "PNG" if has_alpha else "JPEG", **({} if has_alpha else {"quality": 88}))
    return name


def delete_logo(name):
    if name and LOGO_NAME.match(name):
        try:
            os.remove(os.path.join(_logo_dir(), name))
        except FileNotFoundError:
            pass


@bp.route("/media/logos/<name>")
def logo(name):
    if not LOGO_NAME.match(name):
        abort(404)
    response = send_from_directory(_logo_dir(), name)
    response.headers["Cache-Control"] = "public, max-age=3600"
    return response
