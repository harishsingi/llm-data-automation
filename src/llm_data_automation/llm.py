import hashlib, json
from .redact import redact

class FakeLLM:
    """Deterministic offline stand-in. A real client implements the same interface."""
    model="fake-llm-v1"
    def complete(self, prompt):
        low=prompt.lower()
        if "amount_max" in low or "above maximum" in low:
            category="value_out_of_range"; action="quarantine_and_review_source"
            explanation="The amount is far above the configured maximum, which usually points to a unit or scaling error upstream rather than a real transaction."
        elif "duplicate" in low:
            category="duplicate_key"; action="dedupe_on_key_and_check_replay"
            explanation="The same key appears more than once, which usually means a replay or a retry without idempotency."
        elif "not_null" in low or "null" in low:
            category="missing_key_value"; action="quarantine_row_and_check_source"
            explanation="A required value is missing, so the row cannot be joined or counted reliably."
        elif "reconcile" in low or "drift" in low:
            category="cross_source_drift"; action="compare_by_key_and_hold_publish"
            explanation="Totals differ between sources. Compare by key to find whether rows are missing or values changed, and hold the publish until they agree."
        else:
            category="other"; action="review_manually"
            explanation="The deterministic checks flagged this item. Review the rule and the redacted record before deciding."
        return {"category":category,"suggested_action":action,"explanation":explanation,"model":self.model}

def build_prompt(issue, record, max_chars=4000):
    safe=redact(record)
    prompt=f"Rule: {issue.rule}\nDetail: {issue.detail}\nRecord (redacted): {json.dumps(safe, sort_keys=True)}"
    if len(prompt)>max_chars:
        raise ValueError("prompt exceeds max_prompt_chars")
    return prompt

def prompt_hash(prompt):
    return hashlib.sha256(prompt.encode()).hexdigest()
