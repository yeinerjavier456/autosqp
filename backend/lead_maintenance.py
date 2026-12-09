"""Legacy lead entry dates and safe, company-scoped team repair."""
import datetime as dt
import random
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy.orm import joinedload

BOGOTA = ZoneInfo('America/Bogota')


def parse_lead_entry_date(value, epoch=None):
    if value is None or value == '':
        return None
    try:
        if isinstance(value, bool):
            raise ValueError()
        if isinstance(value, (float, int)):
            from openpyxl.utils.datetime import from_excel, WINDOWS_EPOCH
            value = from_excel(value, epoch=epoch or WINDOWS_EPOCH)
        if isinstance(value, dt.date) and not isinstance(value, dt.datetime):
            value = dt.datetime.combine(value, dt.time.min)
        if isinstance(value, str):
            text = value.strip()
            try:
                value = dt.datetime.fromisoformat(text.replace('Z', '+00:00'))
            except ValueError:
                for pattern in ('%d/%m/%Y %H:%M:%S', '%d/%m/%Y %H:%M', '%d/%m/%Y'):
                    try:
                        value = dt.datetime.strptime(text, pattern)
                        break
                    except ValueError:
                        pass
        if not isinstance(value, dt.datetime):
            raise ValueError()
        aware = value if value.tzinfo else value.replace(tzinfo=BOGOTA)
        result = aware.astimezone(dt.timezone.utc).replace(tzinfo=None)
        if result.year < 1900 or result > dt.datetime.now(dt.timezone.utc).replace(tzinfo=None):
            raise ValueError()
        return result
    except (ValueError, TypeError, OverflowError):
        raise HTTPException(400, 'Fecha de ingreso inválida. Usa DD/MM/AAAA o AAAA-MM-DD, con hora opcional de Bogotá, y no una fecha futura.')


def repair_inactive_supervisors(db, lead, supervisor_ids, is_active, role_name):
    import models
    ids = list(dict.fromkeys(supervisor_ids or []))
    if not ids:
        return ids, []
    users = db.query(models.User).options(joinedload(models.User.role)).filter(models.User.id.in_(ids)).all()
    by_id = {user.id: user for user in users}
    if len(by_id) != len(ids):
        raise HTTPException(400, 'Uno o más supervisores no existen')
    if any(user.company_id != lead.company_id for user in users):
        raise HTTPException(400, 'Todos los supervisores deben pertenecer a la misma empresa')
    inactive = [by_id[user_id] for user_id in ids if not is_active(by_id[user_id])]
    if not inactive:
        return ids, []
    # Never choose a random user from another tenant, even on incomplete legacy data.
    candidates = db.query(models.User).options(joinedload(models.User.role)).filter(
        models.User.company_id == lead.company_id,
        models.User.is_active.is_(True),
    ).all() if lead.company_id else []
    candidates = [user for user in candidates if is_active(user) and role_name(user)]
    result = [user_id for user_id in ids if is_active(by_id[user_id])]
    notes = []
    for old in inactive:
        pool = [user for user in candidates if user.id not in result and user.id != lead.assigned_to_id]
        same_role = [user for user in pool if role_name(old) and role_name(user) == role_name(old)]
        supervisors = [user for user in pool if bool(getattr(user, 'advisor_tracking_enabled', False))]
        admins = [user for user in pool if role_name(user) in {'admin', 'super_admin'}]
        available = same_role or supervisors or admins
        old_name = old.full_name or old.email or str(old.id)
        if available:
            chosen = random.choice(available)
            result.append(chosen.id)
            notes.append(f'{old_name} → {chosen.full_name or chosen.email or chosen.id}')
        else:
            notes.append(f'{old_name}: retirado, no hay reemplazo activo elegible en la empresa')
    return result, notes
