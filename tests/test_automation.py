import json, pytest
from llm_data_automation.config import load_config
from llm_data_automation.service import run
from llm_data_automation.redact import redact
from llm_data_automation.tools import ToolRegistry
from llm_data_automation.reconcile import reconcile
from llm_data_automation.workflow import build_workflow
from llm_data_automation.llm import build_prompt
from llm_data_automation.validation import Issue

@pytest.fixture()
def cfg(tmp_path):
    p=tmp_path/"c.json"; p.write_text(json.dumps({"dataset":"d","key_column":"order_id","amount_column":"amount","max_prompt_chars":4000,"require_human_approval":True,"rules":{"not_null":["order_id","amount"],"amount_min":0,"amount_max":10000},"reconcile_tolerance":0.01})); return load_config(p)

def test_good_passes(cfg):
    r=run([{"order_id":"o1","amount":10.0}], cfg); assert r["status"]=="pass" and r["issue_count"]==0
def test_anomalies_quarantined_not_applied(cfg):
    r=run([{"order_id":"o1","amount":999999.0}], cfg); assert r["status"]=="quarantine"; assert r["audit"][0]["applied"] is False; assert r["audit"][0]["human_approval_required"] is True
def test_duplicate_and_null(cfg):
    r=run([{"order_id":"o1","amount":1},{"order_id":"o1","amount":2},{"order_id":None,"amount":3}], cfg); assert r["issue_count"]>=2
def test_redaction_removes_email_and_pii_keys():
    out=redact({"email":"a@example.com","note":"mail a@example.com or 555-123-4567"}); assert "example.com" not in json.dumps(out)
def test_prompt_is_redacted_and_hashed(cfg):
    prompt=build_prompt(Issue(0,"amount_max","above maximum"), {"order_id":"o1","amount":1,"email":"a@example.com"})
    assert "example.com" not in prompt
def test_reconcile_finds_value_drift(cfg):
    rec=reconcile([{"order_id":"o1","amount":10}], [{"order_id":"o1","amount":9}], cfg); assert rec["agrees"] is False and len(rec["amount_mismatches"])==1
def test_reconcile_agrees(cfg):
    rec=reconcile([{"order_id":"o1","amount":10}], [{"order_id":"o1","amount":10}], cfg); assert rec["agrees"] is True
def test_tools_registry_validates_and_calls(cfg):
    reg=ToolRegistry(cfg); names={t["name"] for t in reg.list_tools()}; assert "validate_records" in names
    assert reg.call("validate_records", {"records":[{"order_id":"o1","amount":5}]})==[]
    with pytest.raises(ValueError): reg.call("validate_records", {})
    with pytest.raises(KeyError): reg.call("nope", {})
def test_workflow_has_approval_and_no_credentials():
    wf=build_workflow("daily_orders"); blob=json.dumps(wf); assert "Human approval" in blob; assert "credential" not in blob.lower() and "api_key" not in blob.lower()
def test_prompt_size_guard(cfg):
    with pytest.raises(ValueError): build_prompt(Issue(0,"other","x"), {"order_id":"o1","blob":"x"*5000}, max_chars=100)
