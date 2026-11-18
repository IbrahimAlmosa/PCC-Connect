"""Summary reports for PCC administrators."""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from flask import Blueprint, abort, g, render_template, request

from .db import q, q1

bp = Blueprint("reports", __name__, url_prefix="/admin/reports")
REPORTS = ("organizations", "volunteers", "opportunities", "connections", "filled-roles")


@bp.before_request
def admin_only():
    if g.get("user") is None or g.user["role"] != "admin":
        abort(403)


def _metrics(kind, start, end):
    s, e = start.isoformat(), end.isoformat()
    if kind == "organizations":
        return dict(registered_by_end=_n("SELECT COUNT(*) FROM organization_profiles WHERE substr(created_at,1,10)<=?", (e,)),
                    approved=_n("SELECT COUNT(*) FROM organization_profiles WHERE status='approved' AND substr(reviewed_at,1,10)<=?", (e,)),
                    pending=_n("SELECT COUNT(*) FROM organization_profiles WHERE status='pending' AND substr(created_at,1,10)<=?", (e,)),
                    rejected=_n("SELECT COUNT(*) FROM organization_profiles WHERE status='rejected' AND substr(reviewed_at,1,10)<=?", (e,)),
                    new_in_period=_n("SELECT COUNT(*) FROM organization_profiles WHERE substr(created_at,1,10) BETWEEN ? AND ?", (s,e)))
    if kind == "volunteers":
        return dict(registered_by_end=_n("SELECT COUNT(*) FROM users WHERE role='volunteer' AND deleted_at IS NULL AND substr(created_at,1,10)<=?", (e,)),
                    new_in_period=_n("SELECT COUNT(*) FROM users WHERE role='volunteer' AND deleted_at IS NULL AND substr(created_at,1,10) BETWEEN ? AND ?", (s,e)),
                    with_connection=_n("SELECT COUNT(DISTINCT i.volunteer_id) FROM interests i JOIN connections c ON c.interest_id=i.id WHERE substr(c.confirmed_at,1,10) BETWEEN ? AND ?", (s,e)))
    if kind == "opportunities":
        return dict(posted=_n("SELECT COUNT(*) FROM opportunities WHERE substr(created_at,1,10) BETWEEN ? AND ?", (s,e)),
                    active_at_end=_n("SELECT COUNT(*) FROM opportunities WHERE status='active' AND deleted_at IS NULL AND substr(created_at,1,10)<=?", (e,)),
                    filled=_n("SELECT COUNT(*) FROM opportunities WHERE status='filled' AND substr(updated_at,1,10) BETWEEN ? AND ?", (s,e)),
                    expired=_n("SELECT COUNT(*) FROM opportunities WHERE status='expired' AND substr(updated_at,1,10) BETWEEN ? AND ?", (s,e)),
                    spots_posted=_n("SELECT COALESCE(SUM(spots),0) FROM opportunities WHERE substr(created_at,1,10) BETWEEN ? AND ?", (s,e)))
    if kind == "connections":
        return dict(made=_n("SELECT COUNT(*) FROM connections WHERE substr(confirmed_at,1,10) BETWEEN ? AND ?", (s,e)),
                    ended=_n("SELECT COUNT(*) FROM connections WHERE status='ended' AND substr(ended_at,1,10) BETWEEN ? AND ?", (s,e)),
                    confirmed_at_end=_n("SELECT COUNT(*) FROM connections WHERE status='confirmed' AND substr(confirmed_at,1,10)<=?", (e,)))
    spots = _n("SELECT COALESCE(SUM(spots),0) FROM opportunities WHERE substr(created_at,1,10) BETWEEN ? AND ?", (s,e))
    filled = _n("SELECT COUNT(*) FROM connections c JOIN interests i ON i.id=c.interest_id JOIN opportunities o ON o.id=i.opportunity_id WHERE substr(o.created_at,1,10) BETWEEN ? AND ? AND substr(c.confirmed_at,1,10)<=?", (s,e,e))
    return dict(roles_filled=_n("SELECT COUNT(*) FROM connections WHERE substr(confirmed_at,1,10) BETWEEN ? AND ?", (s,e)),
                spots_posted=spots, spots_filled_so_far=filled, fill_percentage=min(100, round(filled * 100 / spots, 1)) if spots else 0)


def _n(sql, args):
    from .db import get_db
    row = get_db().execute(sql, args).fetchone()
    return row[0]


@bp.get("")
def index():
    eastern_today = datetime.now(ZoneInfo("America/New_York")).date()
    default_end = eastern_today
    default_start = default_end - timedelta(days=29)
    kind = request.args.get("type", "organizations")
    start_raw, end_raw = request.args.get("start", default_start.isoformat()), request.args.get("end", default_end.isoformat())
    if kind not in REPORTS:
        abort(404)
    try:
        start, end = date.fromisoformat(start_raw), date.fromisoformat(end_raw)
        if start > end or end > eastern_today or (end - start).days > 1826:
            raise ValueError
    except ValueError:
        return render_template("admin/report.html", error="Choose a valid period within the last five years.",
                               kind=kind, start=start_raw, end=end_raw, metrics=None), 400
    try:
        metrics = _metrics(kind, start, end)
    except Exception:
        return render_template("admin/report.html", error="The report could not be calculated.",
                               kind=kind, start=start_raw, end=end_raw, metrics=None), 500
    empty = not any(metrics.values())
    return render_template("admin/report.html", error=None, kind=kind, start=start_raw, end=end_raw,
                           metrics=metrics, empty=empty)
