"""Privacy-filtered CSV downloads for PCC reporting."""
import csv
import io

from flask import Blueprint, abort, g, make_response, render_template, request

from .db import audit, q, q1

bp = Blueprint("exports", __name__, url_prefix="/admin/export")
VOL_COLUMNS = ["First name", "Last name", "Email", "Phone", "City", "Causes", "Role types", "Skills", "Availability summary", "Sign-up date", "Status"]
CON_COLUMNS = ["Opportunity", "Organization", "Volunteer name", "Date connected", "Status"]


@bp.before_request
def admin_only():
    if g.get("user") is None or g.user["role"] != "admin":
        abort(403)


def _safe(value):
    value = "" if value is None else str(value)
    return "'" + value if value.startswith(("=", "+", "-", "@")) else value


def _volunteers():
    start, end = request.values.get("start", ""), request.values.get("end", "")
    status = request.values.get("status", "")
    sql = "SELECT u.id,u.first_name,u.last_name,u.email,u.created_at,u.is_active,NULL AS deletion_requested_at,v.phone,v.city,v.days,v.times,v.commitments FROM users u JOIN volunteer_profiles v ON v.user_id=u.id WHERE u.role='volunteer' AND u.deleted_at IS NULL"
    args = []
    if start:
        sql += " AND substr(u.created_at,1,10)>=?"; args.append(start)
    if end:
        sql += " AND substr(u.created_at,1,10)<=?"; args.append(end)
    if status == "active":
        sql += " AND u.is_active=1"
    elif status == "deactivated":
        sql += " AND u.is_active=0"
    elif status == "deletion requested":
        sql += " AND 0"  # This schema has no volunteer deletion-request field.
    rows = q(sql + " ORDER BY u.id", args)
    result = []
    for row in rows:
        terms = q("SELECT t.kind,t.name FROM profile_terms p JOIN terms t ON t.id=p.term_id WHERE p.user_id=? ORDER BY t.sort,t.name", (row["id"],))
        kinds = {kind: "; ".join(t["name"] for t in terms if t["kind"] == kind) for kind in ("cause", "role", "skill")}
        status_text = "deletion requested" if row["deletion_requested_at"] else ("active" if row["is_active"] else "deactivated")
        avail = "; ".join(str(row[k] or "") for k in ("days", "times", "commitments"))
        result.append([row["first_name"], row["last_name"], row["email"], row["phone"], row["city"], kinds["cause"], kinds["role"], kinds["skill"], avail, row["created_at"][:10], status_text])
    return result


def _connections():
    start, end = request.values.get("start", ""), request.values.get("end", "")
    status = request.values.get("status", "")
    sql = ("SELECT o.title,org.name AS org_name,v.first_name||' '||v.last_name AS volunteer,"
           "c.confirmed_at,c.status FROM connections c JOIN interests i ON i.id=c.interest_id "
           "JOIN opportunities o ON o.id=i.opportunity_id JOIN organization_profiles org ON org.user_id=o.organization_id "
           "JOIN users v ON v.id=i.volunteer_id WHERE 1=1")
    args = []
    if start:
        sql += " AND substr(c.confirmed_at,1,10)>=?"; args.append(start)
    if end:
        sql += " AND substr(c.confirmed_at,1,10)<=?"; args.append(end)
    if status in ("confirmed", "ended"):
        sql += " AND c.status=?"; args.append(status)
    return [[r["title"], r["org_name"], r["volunteer"], r["confirmed_at"][:10], r["status"]]
            for r in q(sql + " ORDER BY c.confirmed_at", args)]


@bp.route("/<kind>", methods=["GET", "POST"])
def export(kind):
    if kind not in ("volunteers", "connections"):
        abort(404)
    if request.values.get("columns"):
        abort(400)
    headers, rows = (VOL_COLUMNS, _volunteers()) if kind == "volunteers" else (CON_COLUMNS, _connections())
    if request.method == "GET":
        return render_template("admin/export_review.html", kind=kind, headers=headers, count=len(rows))
    if not rows:
        return render_template("admin/export_review.html", kind=kind, headers=headers, count=0, no_records=True)
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(headers)
    writer.writerows([_safe(cell) for cell in row] for row in rows)
    audit(f"export_{kind}", g.user["id"], f"export:{kind}", f"rows={len(rows)}; filters applied")
    response = make_response(output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = f"attachment; filename=pcc-{kind}.csv"
    return response
