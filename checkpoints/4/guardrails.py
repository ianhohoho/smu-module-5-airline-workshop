"""Visible pre-model and pre-log masking. Not comprehensive PII detection."""
import re
MASK_PHONE = False

def redact(value):
    if isinstance(value,dict): return {k:redact(v) for k,v in value.items()}
    if isinstance(value,list): return [redact(v) for v in value]
    if not isinstance(value,str): return value
    value=re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', '[EMAIL]', value)
    if MASK_PHONE: value=re.sub(r'(?<!\w)(?:\+65[ -]?)?[689]\d{3}[ -]?\d{4}(?!\w)', '[PHONE]', value)
    return value
