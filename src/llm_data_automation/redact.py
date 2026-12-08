import re
EMAIL=re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE=re.compile(r"\b\d{3}[- ]\d{3}[- ]\d{4}\b")
def redact(value):
    if isinstance(value,str):
        return PHONE.sub("[PHONE]", EMAIL.sub("[EMAIL]", value))
    if isinstance(value,dict):
        return {k: ("[REDACTED]" if k.lower() in {"email","phone","name","address"} else redact(v)) for k,v in value.items()}
    if isinstance(value,list):
        return [redact(v) for v in value]
    return value
