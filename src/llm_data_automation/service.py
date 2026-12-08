from .llm import FakeLLM, build_prompt, prompt_hash
from .validation import validate

def run(records, config, llm=None):
    llm=llm or FakeLLM()
    issues=validate(records, config)
    audit=[]; triage=[]
    for issue in issues:
        prompt=build_prompt(issue, records[issue.row_index], config.max_prompt_chars)
        suggestion=llm.complete(prompt)
        triage.append({"row_index":issue.row_index,"rule":issue.rule,"detail":issue.detail, **suggestion})
        audit.append({"prompt_sha256":prompt_hash(prompt),"model":suggestion["model"],"rule":issue.rule,
                      "suggested_action":suggestion["suggested_action"],"applied":False,
                      "human_approval_required":config.require_human_approval})
    return {"dataset":config.dataset,"records":len(records),"issue_count":len(issues),
            "status":"pass" if not issues else "quarantine","triage":triage,"audit":audit}
