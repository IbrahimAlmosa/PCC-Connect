"""Transactional in-place anonymization while retaining anonymous history."""
import os

from flask import current_app

from .db import get_db, iso, q, q1
from .notify import create_notice
from .textcheck import find_contact


def delete_account(user_id, *, actor_id=None, note=""):
    if note and find_contact(note, kinds=("email", "phone")):
        raise ValueError("Take out any email address or phone number. The note is kept in the activity log.")
    user = q1("SELECT id,role,first_name FROM users WHERE id=? AND deleted_at IS NULL", (user_id,))
    if not user:
        raise ValueError("This account has already been deleted.")
    db = get_db()
    now = iso()
    notices = []
    logo = None
    try:
        db.execute("BEGIN IMMEDIATE")
        if user["role"] == "volunteer":
            rows = db.execute("SELECT i.id,i.opportunity_id,o.organization_id,o.title FROM interests i "
                              "JOIN opportunities o ON o.id=i.opportunity_id LEFT JOIN connections c ON c.interest_id=i.id "
                              "WHERE i.volunteer_id=? AND (i.decision_status='pending' OR c.status='confirmed')",
                              (user_id,)).fetchall()
            for row in rows:
                notices.append(("N6", row["organization_id"], row["opportunity_id"], row["id"], row["title"]))
            db.execute("UPDATE interests SET decision_status='withdrawn',decision_at=?,withdrawn_at=? "
                       "WHERE volunteer_id=? AND decision_status='pending'", (now, now, user_id))
            db.execute("UPDATE connections SET status='ended',ended_at=? WHERE interest_id IN "
                       "(SELECT id FROM interests WHERE volunteer_id=?) AND status='confirmed'", (now, user_id))
            db.execute("DELETE FROM saved_opportunities WHERE volunteer_id=?", (user_id,))
            db.execute("DELETE FROM profile_terms WHERE user_id=?", (user_id,))
            db.execute("DELETE FROM notifications WHERE user_id=?", (user_id,))
            db.execute("UPDATE volunteer_profiles SET phone='',city='',zip_code='',credentials_note='',days='[]',times='[]',"
                       "commitments='[]',seasonality='year_round',format='either',travel_miles=25,availability_note='',"
                       "birth_date=NULL,background_check_consent=NULL,is_hidden=1 WHERE user_id=?", (user_id,))
            db.execute("UPDATE moderation_actions SET reason='Erased with the account.' WHERE target_type='volunteer' AND target_id=?", (user_id,))
        elif user["role"] == "organization":
            org = db.execute("SELECT logo_filename FROM organization_profiles WHERE user_id=?", (user_id,)).fetchone()
            logo = org["logo_filename"] if org else None
            opportunities = db.execute("SELECT id,title FROM opportunities WHERE organization_id=?", (user_id,)).fetchall()
            for opportunity in opportunities:
                involved = db.execute("SELECT DISTINCT i.volunteer_id,i.id AS interest_id FROM interests i "
                                      "LEFT JOIN connections c ON c.interest_id=i.id WHERE i.opportunity_id=? "
                                      "AND (i.decision_status='pending' OR c.status='confirmed')", (opportunity["id"],)).fetchall()
                for person in involved:
                    notices.append(("N5", person["volunteer_id"], opportunity["id"], person["interest_id"], opportunity["title"]))
                db.execute("UPDATE opportunities SET deleted_at=?,description='',street_address='',is_hidden=1 WHERE id=?",
                           (now, opportunity["id"]))
            db.execute("UPDATE connections SET status='ended',ended_at=? WHERE interest_id IN "
                       "(SELECT i.id FROM interests i JOIN opportunities o ON o.id=i.opportunity_id WHERE o.organization_id=?) "
                       "AND status='confirmed'", (now, user_id))
            db.execute("DELETE FROM saved_opportunities WHERE opportunity_id IN (SELECT id FROM opportunities WHERE organization_id=?)", (user_id,))
            db.execute("DELETE FROM profile_terms WHERE user_id=?", (user_id,))
            db.execute("DELETE FROM notifications WHERE user_id=?", (user_id,))
            db.execute("UPDATE organization_profiles SET name='Former organization',mission='',city='',zip_code='',contact_name='',"
                       "contact_email='',contact_phone='',website='',logo_filename='',review_note='',verification_note='',name_key='',"
                       "is_hidden=1,updated_at=? WHERE user_id=?", (now, user_id))
            db.execute("UPDATE moderation_actions SET reason='Erased with the account.' WHERE "
                       "(target_type='organization' AND target_id=?) OR (target_type='opportunity' AND target_id IN "
                       "(SELECT id FROM opportunities WHERE organization_id=?))", (user_id, user_id))
        else:
            raise ValueError("Administrator accounts cannot be deleted.")
        db.execute("DELETE FROM backup_codes WHERE user_id=?", (user_id,))
        db.execute("UPDATE users SET first_name='',last_name='',email=?,password_hash='!',email_verified_at=NULL,"
                   "last_login_at=NULL,totp_secret=NULL,totp_confirmed_at=NULL,totp_last_step=0,pending_email=NULL,"
                   "pending_email_at=NULL,is_active=0,deleted_at=?,session_version=session_version+1 WHERE id=?",
                   (f"deleted-{user_id}@deleted.invalid", now, user_id))
        db.execute("INSERT INTO audit_log(at,actor_id,action,target,detail) VALUES(?,?,?,?,?)",
                   (now, actor_id, "account_deleted", f"user:{user_id}", note or ""))
        db.commit()
    except Exception:
        db.rollback()
        raise
    if logo:
        from .profiles import delete_logo
        delete_logo(logo)
    for code, recipient, opp_id, interest_id, title in notices:
        if code == "N6":
            create_notice(recipient, code, f"int{interest_id}", "A volunteer withdrew",
                          f"Former volunteer is no longer connected to {title}.", opportunity_id=opp_id,
                          email=(f"A volunteer withdrew from {title}",
                                 f"Hello organization. A former volunteer withdrew from {title}. Sign in: {current_app.config.get('PUBLIC_BASE_URL','')}/organization/connections"))
        else:
            create_notice(recipient, code, f"opp{opp_id}:{now}", "An opportunity changed",
                          f"{title}: organization removed.", opportunity_id=opp_id,
                          email=(f"Change to {title}",
                                 f"Hello volunteer. {title} from Former organization changed: organization removed. Sign in: {current_app.config.get('PUBLIC_BASE_URL','')}/volunteer/discover"))
    return user["role"]
