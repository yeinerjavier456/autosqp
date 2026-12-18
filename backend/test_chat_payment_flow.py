import ast
import datetime
import os
from pathlib import Path
import requests
from types import SimpleNamespace as NS
import unittest

from backend.chat_payment_flow import CASH_FLOW_RULES, explicit_payment_mode, infer_payment_mode, sales_chat_messages, guard_cash_reply


def load_function(filename, name, namespace):
    tree=ast.parse(Path(__file__).with_name(filename).read_text(encoding='utf-8'))
    fn=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name==name)
    fn.decorator_list=[];fn.returns=None
    for arg in fn.args.args:arg.annotation=None
    exec(compile(ast.Module(body=[fn],type_ignores=[]),'<chat payment integration>','exec'),namespace)
    return namespace[name]


class PaymentFlowTests(unittest.TestCase):
    def test_cash_and_negated_credit_are_recognized(self):
        for message in ['Contado','A contado','DE CONTADO','En efectivo','Sin crédito','No quiero crédito','No es a crédito, sino de contado','Crédito no, efectivo','Contado, no crédito','No me interesa el crédito']:
            self.assertEqual(explicit_payment_mode(message),'cash',message)

    def test_credit_mixed_payment_and_negated_cash(self):
        for message in ['Crédito','Financiado','No de contado, crédito','20 millones de contado y el resto a crédito']:
            self.assertEqual(explicit_payment_mode(message),'credit',message)
        for message in ['¿Qué es contado?','¿Contado o crédito?','quiero un Mazda','ya te dije','Tengo la cuota inicial en efectivo']:
            self.assertIsNone(explicit_payment_mode(message),message)

    def test_only_user_choices_set_mode_and_latest_choice_wins(self):
        history=[{'role':'assistant','content':'¿De contado o a crédito?'}]
        self.assertIsNone(infer_payment_mode(history))
        history.append({'role':'user','content':'De contado'})
        history.extend([{'role':'assistant','content':'¿Cuánto crédito necesitas?'},{'role':'user','content':'Me llamo Ana'}])
        self.assertEqual(infer_payment_mode(history),'cash')
        history.append({'role':'user','content':'Mejor a crédito'})
        self.assertEqual(infer_payment_mode(history),'credit')

    def test_choice_survives_trimmed_history_and_new_request(self):
        history=[{'role':'user','content':'Contado'}]+[{'role':'user','content':f'Dato de contacto {i}'} for i in range(30)]
        messages,mode=sales_chat_messages('Prompt empresa',history)
        self.assertEqual(mode,'cash')
        self.assertEqual(len(messages),22)
        self.assertIn('DE CONTADO',messages[-1]['content'])
        self.assertIn(CASH_FLOW_RULES,messages[0]['content'])

    def test_financial_questions_are_blocked_only_in_cash_branch(self):
        for reply in ['¿Cuánto tienes de cuota inicial?','Dime tus ingresos mensuales.','¿Estás reportado en centrales de riesgo?',
            '¿Tienes reportes?','¿Con qué entidad tienes acuerdo de pago o paz y salvo?','¿Eres empleado o independiente?',
            '¿Cuál es tu ocupación?','¿En dónde resides?','¿Quieres financiación?','¿Cuánto crédito deseas?',
            '¿Cuál es tu salario?','¿Cuánto ganas?']:
            self.assertNotEqual(guard_cash_reply(reply,'cash'),reply,reply)
            self.assertEqual(guard_cash_reply(reply,'credit'),reply)
        contact='¿Cuál es tu número de teléfono para continuar con la compra?'
        self.assertEqual(guard_cash_reply(contact,'cash'),contact)
        close='Gracias, ya tenemos tus datos. Nos pondremos en contacto contigo.'
        self.assertEqual(guard_cash_reply(close,'cash'),close)

    def prompt_namespace(self):
        return dict(WHATSAPP_CHANNEL_SALES='sales',WHATSAPP_CHANNEL_PURCHASES='purchases',DIRECT_CONTACT_NUMBER='fixture',CASH_FLOW_RULES=CASH_FLOW_RULES)

    def test_default_and_custom_whatsapp_sales_but_not_purchases(self):
        fn=load_function('bot_integration.py','build_channel_system_prompt',self.prompt_namespace())
        self.assertIn(CASH_FLOW_RULES,fn('Asesora','sales'))
        self.assertIn(CASH_FLOW_RULES,fn('Asesora','sales','Pide siempre ingresos'))
        self.assertNotIn(CASH_FLOW_RULES,fn('Compras','purchases'))
        self.assertNotIn(CASH_FLOW_RULES,fn('Compras','purchases','Perfil de compra'))

    def test_public_chat_does_not_persist_offending_ai_reply(self):
        class Field:
            def __eq__(self,value):return self
            def asc(self):return self
        class Message:
            session_id=Field();created_at=Field()
            def __init__(self,**values):self.__dict__.update(values,created_at=datetime.datetime(2026,1,1))
        rows=[Message(role='assistant',content='¿Contado o crédito?')]
        class Query:
            def filter(self,*args):return self
            def order_by(self,*args):return self
            def all(self):return list(rows)
        db=NS(query=lambda model:Query(),add=rows.append,commit=lambda:None)
        ns=dict(os=os,requests=requests,models=NS(PublicChatMessage=Message),
            get_company_ai_settings=lambda *args:('test-key','test-model'),
            get_company_chatbot_settings=lambda *args:('Asesora',0,0),is_inventory_request=lambda message:False,
            sales_chat_messages=sales_chat_messages,guard_cash_reply=guard_cash_reply,
            call_openai_chat_with_fallback=lambda *args:'¿Cuál es tu ingreso mensual y cuota inicial?',
            should_attempt_public_lead_extraction=lambda *args:False)
        fn=load_function('main.py','_public_chat_message_locked',ns)
        result=fn(NS(vehicle_id=None),db,NS(id=1,company_id=1,session_token='fixture',lead_id=None),'De contado')
        self.assertIn('compra será de contado',result['reply'])
        self.assertEqual(rows[-1].content,result['reply'])
        self.assertNotIn('ingreso mensual',result['reply'])

    def test_whatsapp_sales_guard_applies_with_a_custom_prompt(self):
        ns=self.prompt_namespace()
        prompt=load_function('bot_integration.py','build_channel_system_prompt',ns)
        session=NS(id=1,company_id=1,lead_id=None)
        conversation=NS(id=1)
        ns.update(os=os,datetime=datetime,requests=requests,FACEBOOK_BOT_REPLY_WINDOW=datetime.timedelta(days=1),
            find_or_create_channel_session=lambda **kw:(session,conversation,True,None),
            whatsapp_handoff_result=lambda *args:None,
            store_conversation_message=lambda **kw:(NS(id=2),True),
            get_company_ai_settings=lambda *args:('test-key','model'),
            build_full_conversation_text=lambda *args:'user: De contado',resolve_whatsapp_channel=lambda *args:'sales',
            get_company_whatsapp_agent_settings=lambda *args:('Asesora','Siempre pide cuota inicial',0,0),
            is_inventory_request=lambda *args:False,build_channel_system_prompt=prompt,
            build_ai_history=lambda *args,**kw:[{'role':'user','content':'De contado'}],
            sales_chat_messages=sales_chat_messages,guard_cash_reply=guard_cash_reply,
            call_openai_chat_with_fallback=lambda *args:'¿Qué ingresos mensuales tienes?',
            extract_prospect_data_with_ai=lambda *args:{},maybe_create_channel_lead=lambda *args:None)
        fn=load_function('bot_integration.py','_process_channel_bot_message_locked',ns)
        result=fn(NS(),1,'whatsapp','3001234567',None,'De contado','fixture')
        self.assertIn('compra será de contado',result['assistant_reply'])
