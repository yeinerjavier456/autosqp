import os
from pathlib import Path
import subprocess
import sys
import unittest


class RecoveryTests(unittest.TestCase):
    def test_real_endpoint_preserves_lead_enforces_permissions_and_is_repeat_safe(self):
        script='''
import ast, datetime, random
from pathlib import Path
from types import SimpleNamespace as NS
from fastapi import HTTPException, Depends
from sqlalchemy.orm import joinedload
import models, schemas
from database import Base,engine,SessionLocal
Base.metadata.create_all(engine)
db=SessionLocal()
db.add_all([models.Company(id=1,name='One'),models.Company(id=2,name='Two')])
db.add_all([models.Role(id=i,name=name,label=name) for i,name in [(1,'admin'),(2,'reactivacion'),(3,'asesor'),(4,'inventario')]])
db.flush()
for uid,role,company,active in [(1,1,1,1),(2,2,1,1),(3,3,1,1),(4,3,1,0),(5,3,2,1),(6,2,1,1),(7,3,1,1),(8,4,1,1)]:
    db.add(models.User(id=uid,role_id=role,company_id=company,is_active=active,email=f'{uid}@example.com',full_name=f'Usuario {uid}',hashed_password='x'))
db.flush()
lead=models.Lead(id=1,name='Cliente recuperado',company_id=1,assigned_to_id=2,status='autofinancing',phone='3001234567',message='Información original',created_at=datetime.datetime(2020,1,1,5))
db.add(lead)
db.add(models.Lead(id=2,name='Otra empresa',company_id=2,assigned_to_id=5,status='new'))
db.flush()
db.add(models.LeadHistory(lead_id=1,user_id=2,previous_status='new',new_status='autofinancing',comment='Historial original'))
db.add(models.LeadFile(lead_id=1,user_id=2,file_name='documento.pdf',file_path='static/leads/documento.pdf'))
db.add(models.LeadSupervisor(lead_id=1,user_id=6,assigned_by_id=1));db.commit()
get_role=lambda user: user.role.name if user and user.role else ''
assignment_allowed=True
def sync(db,lead,ids,actor):
    assert ids==[]
    db.query(models.LeadSupervisor).filter_by(lead_id=lead.id).delete(synchronize_session=False)
    db.flush();db.refresh(lead)
def auto(db,company_id):return [db.get(models.User,3)]
source=ast.parse(Path('backend/main.py').read_text(encoding='utf-8'))
fn=next(node for node in source.body if isinstance(node,ast.FunctionDef) and node.name=='recover_financial_solution_lead')
fn.decorator_list=[];fn.returns=None
for arg in fn.args.args:arg.annotation=None
ns=dict(models=models,HTTPException=HTTPException,Depends=Depends,get_db=lambda:None,get_current_user=lambda:None,
    get_user_role_name=get_role,ensure_can_modify_lead=lambda *args:None,normalize_lead_status_value=lambda x:x,
    is_active_user=lambda user:bool(user and user.is_active),is_advisor_role=lambda role:bool(role and role.name=='asesor'),
    is_reactivation_role=lambda role:bool(role and role.name=='reactivacion'),joinedload=joinedload,
    can_assign_lead_to_user=lambda *args:assignment_allowed,get_auto_assign_candidate_users=auto,
    random=random,datetime=datetime,sync_lead_supervisors=sync,build_lead_board_link=lambda user,id:f'/admin/leads?leadId={id}',
    log_action_to_db=lambda *args:None)
exec(compile(ast.Module(body=[fn],type_ignores=[]),'<recovery endpoint>','exec'),ns)
recover=ns['recover_financial_solution_lead']
def request(actor=1,target=3,lead_id=1):
    return recover(lead_id,schemas.LeadRecoverCommercialRequest(assigned_to_id=target),db,db.get(models.User,actor))
def denied(code,**kw):
    try:request(**kw)
    except HTTPException as error:assert error.status_code==code,(error.status_code,error.detail)
    else:raise AssertionError('operation should have failed')
denied(403,actor=3) # advisor cannot recover financial cases
denied(403,actor=6) # another reactivation user's case
denied(404,lead_id=2) # another company
for invalid in [4,5,8,999]:denied(400,target=invalid) # inactive, foreign, wrong role, missing
assignment_allowed=False;denied(403);assignment_allowed=True
ns['get_auto_assign_candidate_users']=lambda *args:[]
denied(400,target=None)
ns['get_auto_assign_candidate_users']=auto
assert lead.status=='autofinancing' and lead.assigned_to_id==2
result=request(actor=2,target=None)
assert result['id']==1 and result['assigned_to_id']==3 and result['status']=='new'
assert db.query(models.Lead).count()==2 # no copied/duplicate lead
assert lead.created_at==datetime.datetime(2020,1,1,5) and lead.message=='Información original' and lead.phone=='3001234567'
assert db.query(models.LeadFile).filter_by(lead_id=1).count()==1
assert db.query(models.LeadSupervisor).filter_by(lead_id=1).count()==0
assert db.query(models.LeadHistory).filter_by(lead_id=1).count()==2
assert db.query(models.Notification).filter_by(user_id=3).count()==1
denied(409) # repeated recovery must not assign/notify a second time
assert db.query(models.Notification).count()==1
# Pending/lost financial cases can be recovered manually too.
lead.assigned_to_id=2;lead.status='lost';db.commit();db.refresh(lead)
result=request(target=7)
assert result['assigned_to_id']==7 and lead.status=='new'
# Closed sales must never be reopened by this action.
lead.assigned_to_id=2;lead.status='financial_reactivation'
db.add(models.Sale(company_id=1,lead_id=1,status='approved',sale_price=100,commission_percentage=0,commission_amount=0,net_revenue=100));db.commit();db.refresh(lead)
denied(400)
assert lead.status=='financial_reactivation' and lead.assigned_to_id==2
'''
        env=dict(os.environ,DATABASE_URL='sqlite://',PYTHONPATH=str(Path(__file__).resolve().parent))
        result=subprocess.run([sys.executable,'-c',script],env=env,capture_output=True,text=True,timeout=45)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
