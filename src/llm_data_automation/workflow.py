import json
def build_workflow(dataset):
    """n8n-style workflow export. Nodes only; no credentials are ever embedded."""
    return {"name":f"{dataset} validation automation","nodes":[
        {"name":"Schedule","type":"scheduleTrigger","parameters":{"interval":"daily"}},
        {"name":"Validate (deterministic)","type":"toolCall","parameters":{"tool":"validate_records"}},
        {"name":"Triage anomalies","type":"llmNode","parameters":{"note":"redacted records only; suggestions, not decisions"}},
        {"name":"Human approval","type":"waitForApproval","parameters":{"required":True}},
        {"name":"Quarantine or publish","type":"switch","parameters":{"on":"approval outcome"}}],
        "connections":{"Schedule":["Validate (deterministic)"],"Validate (deterministic)":["Triage anomalies"],"Triage anomalies":["Human approval"],"Human approval":["Quarantine or publish"]}}
def workflow_json(dataset):
    return json.dumps(build_workflow(dataset), indent=2)
