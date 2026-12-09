import ast
import datetime as dt
import os
from pathlib import Path
import subprocess
import sys
import unittest

from fastapi import HTTPException
from backend.lead_maintenance import parse_lead_entry_date


class LeadMaintenanceTests(unittest.TestCase):
    def test_bogota_excel_and_iso_dates_normalize_to_utc(self):
        expected=dt.datetime(2020,6,15,14,30)
        for value in ['15/06/2020 09:30','2020-06-15T09:30:00-05:00','2020-06-15T14:30:00Z',dt.datetime(2020,6,15,9,30)]:
            self.assertEqual(parse_lead_entry_date(value),expected)
        self.assertEqual(parse_lead_entry_date('2020-06-15'),dt.datetime(2020,6,15,5))
        from openpyxl.utils.datetime import to_excel, MAC_EPOCH
        self.assertEqual(parse_lead_entry_date(to_excel(dt.datetime(2020,6,15,9,30)),epoch=None),expected)
        self.assertEqual(parse_lead_entry_date(to_excel(dt.datetime(2020,6,15,9,30),epoch=MAC_EPOCH),epoch=MAC_EPOCH),expected)
        self.assertIsNone(parse_lead_entry_date(None))
        self.assertIsNone(parse_lead_entry_date(''))

    def test_invalid_or_future_date_is_rejected(self):
        for value in ['31/02/2020','2099-01-01',True,'bad',float('inf'),dt.time(3,0)]:
            with self.assertRaises(HTTPException):parse_lead_entry_date(value)

    def test_team_repair_preserves_active_team_and_tenant_boundaries(self):
        code='''
import ast, datetime
from pathlib import Path
import models
from database import Base, engine, SessionLocal
from fastapi import HTTPException
from lead_maintenance import repair_inactive_supervisors
Base.metadata.create_all(engine)
db=SessionLocal()
db.add_all([models.Company(id=1,name='One'),models.Company(id=2,name='Two')])
db.add_all([models.Role(id=i,name=name,label=name) for i,name in [(1,'asesor'),(2,'gestion_creditos'),(3,'admin'),(4,'inventario')]])
db.flush()
for uid,role,active,company in [(1,1,False,1),(2,1,True,1),(3,2,False,1),(4,2,True,1),(5,3,True,1),(6,4,True,1),(7,1,True,2),(8,1,True,1),(9,4,True,1)]:
    db.add(models.User(id=uid,email=f'{uid}@example.com',full_name=f'Persona {uid}',hashed_password='x',role_id=role,company_id=company,is_active=active,advisor_tracking_enabled=uid==6))
db.flush()
lead=models.Lead(id=1,name='Cliente',company_id=1,status='new',created_at=datetime.datetime(2020,1,1,5),assigned_to_id=8)
db.add(lead);db.flush()
db.add_all([models.LeadSupervisor(lead_id=1,user_id=uid,assigned_by_id=5) for uid in [1,5]])
db.commit()
is_active=lambda user: bool(user.is_active)
role_name=lambda user: user.role.name if user.role else ''
source=ast.parse(Path('backend/main.py').read_text(encoding='utf-8'))
nodes=[node for node in source.body if isinstance(node,ast.FunctionDef) and node.name in {'normalize_supervisor_ids','validate_supervisors','sync_lead_supervisors'}]
for node in nodes:
    node.decorator_list=[];node.returns=None
    for arg in node.args.args:arg.annotation=None
ns=dict(models=models,HTTPException=HTTPException,repair_inactive_supervisors=repair_inactive_supervisors,is_active_user=is_active,get_user_role_name=role_name)
exec(compile(ast.Module(body=nodes,type_ignores=[]),'<team repair>','exec'),ns)
sync=ns['sync_lead_supervisors']
team=sync(db,lead,[1,5],5);db.commit()
assert {user.id for user in team}=={2,5}, [(u.id,u.is_active,u.role.name) for u in team]
assert {link.user_id for link in lead.supervisor_links}=={2,5}
assert lead.created_at==datetime.datetime(2020,1,1,5)
history=db.query(models.LeadHistory).all()
assert len(history)==1 and history[0].user_id is None and 'Persona 1' in history[0].comment
sync(db,lead,[2,5],5);db.commit()
assert db.query(models.LeadHistory).count()==1 # idempotent
ids,notes=repair_inactive_supervisors(db,lead,[3],is_active,role_name)
assert ids==[4] and notes
for bad in [[7],[999]]:
    try:repair_inactive_supervisors(db,lead,bad,is_active,role_name)
    except HTTPException as error:assert error.status_code==400
    else:raise AssertionError('foreign/missing supervisor accepted')
db.get(models.User,2).is_active=False;db.get(models.User,4).is_active=False;db.flush()
assert repair_inactive_supervisors(db,lead,[1],is_active,role_name)[0]==[6] # explicitly enabled supervisor
db.get(models.User,6).is_active=False;db.flush()
assert repair_inactive_supervisors(db,lead,[1],is_active,role_name)[0]==[5] # company admin
db.get(models.User,5).is_active=False;db.flush()
ids,notes=repair_inactive_supervisors(db,lead,[1],is_active,role_name)
assert ids==[] and 'no hay reemplazo' in notes[0] # never owner, foreign company or unrelated role
'''
        env=dict(os.environ,DATABASE_URL='sqlite://',PYTHONPATH=str(Path(__file__).resolve().parent))
        result=subprocess.run([sys.executable,'-c',code],env=env,capture_output=True,text=True,timeout=45)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)

    def test_date_mutations_require_admin_and_import_preserves_status_age(self):
        source=Path(__file__).with_name('main.py').read_text(encoding='utf-8')
        functions={node.name:node for node in ast.parse(source).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}
        for name,model in [('create_lead','lead'),('update_lead','lead_update')]:
            code=ast.unparse(functions[name])
            self.assertIn('is_company_admin_user(current_user)',code)
            self.assertIn('parse_lead_entry_date',code)
        self.assertIn('if previous_status != duplicate.status:',ast.unparse(functions['upload_leads_xlsx']))
