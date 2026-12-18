import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class WhatsappHandoffTests(unittest.TestCase):
    def test_manual_contact_persistently_stops_bot_but_keeps_incoming_messages(self):
        script = r'''
import datetime
from types import SimpleNamespace as NS
from unittest.mock import patch
from fastapi import HTTPException
import models, schemas_whatsapp
from database import Base, engine, SessionLocal
import bot_integration as bot
from routers import whatsapp
Base.metadata.create_all(engine)
db = SessionLocal()
db.add_all([models.Company(id=1, name='One'), models.Company(id=2, name='Two')])
db.flush()
user = models.User(id=1, company_id=1, email='advisor@test.local', hashed_password='x')
db.add(user)
lead = models.Lead(id=1, company_id=1, source='whatsapp', name='Cliente', phone='+573001234567', status='new', assigned_to_id=1)
db.add(lead); db.commit()
session, conversation, _, _ = bot.find_or_create_channel_session(db, 1, 'whatsapp', '+573001234567', 'sales')
message = schemas_whatsapp.LeadMessageCreate(content='Hola, soy tu asesor')
with patch.object(whatsapp, 'get_whatsapp_credentials', return_value=('fixture', 'sales')), patch.object(whatsapp, 'send_whatsapp_payload', return_value='advisor-message') as send:
    whatsapp.send_lead_message(1, message, db, user)
    assert send.call_count == 1
assert bot.get_whatsapp_human_handoff(db, 1, '3001234567')
assert not bot.get_whatsapp_human_handoff(db, 2, '3001234567')
assert db.query(models.WhatsappHumanHandoff).count() == 1
assert db.query(models.LeadHistory).filter_by(lead_id=1).count() == 1
# Closing the ORM session simulates a new request/worker and proves durable state.
db.close(); db = SessionLocal()
with patch.object(bot, 'get_company_ai_settings', side_effect=AssertionError('AI must not run after takeover')):
    result = bot.process_channel_bot_message(db, 1, 'whatsapp', '573001234567', 'sales', 'Hola asesor', 'incoming-human-1')
assert result['human_controlled'] and result['assistant_reply'] is None
assert result['lead_id'] == 1
assert db.get(models.Lead, 1).has_unread_reply == 1
assert db.query(models.Message).filter_by(whatsapp_message_id='incoming-human-1', sender_type='lead').count() == 1
# Duplicate webhook neither creates another message nor reopens the unread badge.
db.get(models.Lead, 1).has_unread_reply = 0; db.commit()
again = bot.process_channel_bot_message(db, 1, 'whatsapp', '573001234567', 'sales', 'Hola asesor', 'incoming-human-1')
assert again['duplicate'] and again['assistant_reply'] is None
assert db.get(models.Lead, 1).has_unread_reply == 0
assert db.query(models.Message).filter_by(whatsapp_message_id='incoming-human-1').count() == 1
# Even inventory keywords and attachments must stay with the human advisor.
for i, text in enumerate(['tienen carros disponibles', 'Quiero crédito', 'Mi documento']):
    result = bot.process_channel_bot_message(db, 1, 'whatsapp', '3001234567', 'purchases', text, f'human-{i}', message_type='document' if i == 2 else 'text', media_url='document-id' if i == 2 else None)
    assert result['human_controlled'] and result['assistant_reply'] is None
# Another company and another source still use the normal bot flow.
with patch.object(bot, 'get_company_ai_settings', return_value=(None, 'fixture')):
    assert bot.process_channel_bot_message(db, 2, 'whatsapp', '573001234567', 'sales', 'Hola', 'other-company')['assistant_reply']
    assert bot.process_channel_bot_message(db, 1, 'facebook', '573001234567', None, 'Hola', 'other-channel')['assistant_reply']
# A failed manual send still records ownership before the external request.
user = db.get(models.User, 1)
db.add(models.Lead(id=2, company_id=1, source='web', name='Otro', phone='3009998888', status='new')); db.commit()
with patch.object(whatsapp, 'get_whatsapp_credentials', return_value=('fixture', 'sales')), patch.object(whatsapp, 'send_whatsapp_payload', side_effect=RuntimeError('Meta unavailable')):
    try: whatsapp.send_lead_message(2, message, db, user)
    except RuntimeError: pass
    else: raise AssertionError('failure expected')
db.rollback()
assert bot.get_whatsapp_human_handoff(db, 1, '+573009998888')
# Tenant rejection must happen before takeover and before any external request.
foreign = models.User(id=2, company_id=2, email='other@test.local', hashed_password='x')
db.add(foreign); db.commit()
try: whatsapp.send_lead_message(1, message, db, foreign)
except HTTPException as exc: assert exc.status_code == 403
else: raise AssertionError('foreign company accepted')
assert db.query(models.WhatsappHumanHandoff).filter_by(company_id=2).count() == 0
# Existing AI generation must be discarded if the advisor takes over meanwhile.
lead3 = models.Lead(id=3, company_id=1, source='whatsapp', name='Race', phone='+573001112233', status='new')
db.add(lead3); db.commit()
session3, conversation3, _, _ = bot.find_or_create_channel_session(db, 1, 'whatsapp', '+573001112233', 'sales')
def ai_reply(*args):
    other = SessionLocal()
    bot.take_over_whatsapp_conversation(other, other.get(models.Conversation, conversation3.id), other.get(models.User, 1), '+573001112233')
    other.close()
    return 'Esta respuesta del bot ya no debe salir'
with patch.object(bot, 'get_company_ai_settings', return_value=('fixture', 'model')), patch.object(bot, 'call_openai_chat_with_fallback', side_effect=ai_reply), patch.object(bot, 'extract_prospect_data_with_ai', return_value={}):
    result = bot.process_channel_bot_message(db, 1, 'whatsapp', '+573001112233', 'sales', 'Hola', 'race-incoming')
assert result['assistant_reply'] is None and result['human_controlled']
# Repeated manual contacts do not duplicate the takeover history.
bot.take_over_whatsapp_conversation(db, conversation3, user, '3001112233')
assert db.query(models.LeadHistory).filter_by(lead_id=3).count() == 1
db.close(); engine.dispose()
'''
        with tempfile.TemporaryDirectory() as directory:
            env = dict(os.environ, DATABASE_URL='sqlite:///' + str(Path(directory) / 'handoff.db'),
                       PYTHONPATH=str(Path(__file__).resolve().parent))
            result = subprocess.run([sys.executable, '-c', script], env=env, capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_all_manual_contact_routes_claim_before_external_send(self):
        import ast
        source = Path(__file__).with_name('routers').joinpath('whatsapp.py').read_text(encoding='utf-8')
        tree = ast.parse(source)
        for name in ['send_message', 'send_lead_message', 'send_lead_document', 'start_lead_whatsapp_call', 'send_vehicle_to_whatsapp']:
            fn = next(node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name)
            calls = [node for node in ast.walk(fn) if isinstance(node, ast.Call)]
            claim = next(node.lineno for node in calls if isinstance(node.func, ast.Name) and node.func.id == 'take_over_whatsapp_conversation')
            sends = [node.lineno for node in calls if (isinstance(node.func, ast.Name) and node.func.id == 'send_whatsapp_payload')
                     or (isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id == 'requests' and node.func.attr == 'post')]
            self.assertTrue(sends and all(claim < line for line in sends), name)
