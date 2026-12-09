"""Shared cash/credit branch for public sales chat and messaging channels."""
import re
import unicodedata

CASH_FLOW_RULES = (
    '\nREGLA OBLIGATORIA DE FORMA DE PAGO: las preguntas de cuota inicial, monto a financiar, '
    'centrales de riesgo, reportes, entidad del reporte, acuerdos de pago, paz y salvo, '
    'ocupación, ingresos y residencia del perfil crediticio son EXCLUSIVAS de compras a crédito. '
    'Si el cliente elige contado/efectivo/sin crédito, omite todo ese perfil, aunque otras '
    'instrucciones enumeren esas preguntas. Solo completa vehículo y datos de contacto '
    'faltantes, una pregunta por turno, sin pedir otra vez datos que ya compartió. '
    'Continúa la asesoría comercial de compra de contado. Solo vuelve al flujo de crédito '
    'si el cliente cambia explícitamente su decisión. No deduzcas la elección de tus propias preguntas.'
)


def normalized(text):
    return ' '.join(''.join(char for char in unicodedata.normalize('NFKD', str(text or '').lower())
                           if not unicodedata.combining(char)).split())


def explicit_payment_mode(text):
    value = normalized(text)
    if re.search(r'^(?:[¿? ]*)(?:que (?:es|significa)|cual es la diferencia|como funciona)\b', value):
        return None
    cash = bool(re.search(r'\b(?:contado|efectivo)\b', value))
    credit = bool(re.search(r'\b(?:credito|financiado|financiada|financiacion|financiamiento|financiar)\b', value))
    no_credit = bool(re.search(r'\b(?:sin|no (?:quiero|necesito|deseo|es|sera|seria|me interesa|voy a usar|usare))\s+(?:a |con |un |el )?(?:credito|financiacion|financiamiento)\b|\bno\s+(?:a |con )?credito\b|\bcredito\s+no\b', value))
    no_cash = bool(re.search(r'\bno\s+(?:(?:sera|seria|es|quiero|puedo pagar)\s+)?(?:de |al |a )?(?:contado|efectivo)\b|\bcontado\s+no\b', value))
    cash = (cash and not no_cash) or no_credit
    credit = credit and not no_credit
    if cash and not credit and not no_credit and 'contado' not in value and 'cuota inicial' in value:
        return None  # cash down payment alone is not a cash purchase
    if cash and credit:
        # A mixed down payment + financed remainder is a credit purchase.
        if re.search(r'\b(?:resto|parte|mixto|mixta|mitad|saldo)\b', value):
            return 'credit'
        return None  # comparison/question, not a confirmed choice
    return 'cash' if cash else 'credit' if credit else None


def infer_payment_mode(history):
    mode = None
    for message in history:
        if message.get('role') == 'user':
            choice = explicit_payment_mode(message.get('content'))
            if choice:
                mode = choice
    return mode


def sales_chat_messages(system_prompt, history):
    mode = infer_payment_mode(history)
    prompt = system_prompt if CASH_FLOW_RULES in system_prompt else system_prompt + CASH_FLOW_RULES
    messages = [{'role': 'system', 'content': prompt}, *history[-20:]]
    if mode == 'cash':
        messages.append({'role': 'system', 'content': 'Estado confirmado de esta conversación: compra DE CONTADO. No hagas ninguna pregunta de perfil crediticio, cuota inicial ni ingresos. Completa únicamente los datos comerciales/de contacto que falten y continúa la compra de contado.'})
    elif mode == 'credit':
        messages.append({'role': 'system', 'content': 'Última elección explícita del cliente: compra A CRÉDITO. Puedes continuar el perfil crediticio, sin repetir datos ya respondidos.'})
    return messages, mode


def guard_cash_reply(reply, payment_mode):
    if payment_mode != 'cash':
        return reply
    value = normalized(reply)
    forbidden = (
        r'cuota\s+inicial', r'monto\s+a\s+financiar', r'centrales?\s+de\s+riesgo',
        r'datacredito', r'transunion', r'reportad[oa]', r'\breportes?\b', r'\bscore\b', r'puntaje\s+crediticio',
        r'acuerdo\s+de\s+pago', r'paz\s+y\s+salvo', r'ingresos?', r'salario', r'sueldo',
        r'ocupacion', r'profesion', r'actividad\s+laboral', r'empleado', r'independiente', r'a\s+que\s+te\s+dedicas', r'trabajas', r'cuanto\s+ganas',
        r'perfil\s+crediticio', r'historial\s+crediticio', r'entidad\s+(?:del\s+)?reporte',
        r'financiar', r'financiacion', r'financiamiento', r'residencia', r'donde\s+(?:vives|resides)',
        r'[¿?][^?]*(?:credito|cuotas|plazos)',
    )
    if any(re.search(pattern, value) for pattern in forbidden):
        return ('Perfecto, la compra será de contado; no necesitas aportar datos para un crédito. '
                'Continuemos con tu compra: ¿qué información del vehículo te gustaría revisar?')
    return reply
