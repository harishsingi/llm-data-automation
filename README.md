# LLM Data Automation

LLM-assisted data validation and pipeline operations where deterministic
rules make the decisions, a language model explains and triages the
failures, and a human approves anything that would change data.

Built from hands-on automation practice: using LLMs alongside workflow
automation for cross-source data validation and pipeline operations,
where the useful question was never "can a model check this" but "how
do we let it help without letting it silently decide".

## Pipeline at a glance

```
records -> deterministic rules -> quarantine on failure
flagged rows -> redact -> LLM triage (classify, explain, suggest)
suggestions -> audit log -> human approval -> action (never automatic)
two sources -> reconcile by key -> drift explained, publish held
```

## What it does

- **Deterministic gates first** - not-null, range and duplicate-key rules
  from config decide pass or quarantine. No model output can override them.
- **LLM triage, not LLM decisions** - each flagged row is classified
  (out-of-range, duplicate, missing value, cross-source drift) with a
  plain-English explanation and a suggested action.
- **Redaction before prompting** - emails, phone numbers and PII-named
  fields are stripped before any record text enters a prompt, and prompts
  over a configured size limit are rejected.
- **Audit log** - every suggestion records a SHA-256 prompt hash, model
  name, rule and suggested action, with `applied` starting false and
  human approval required by default.
- **Cross-source reconciliation** - two sources are compared by key and
  total; mismatches and missing keys hold the publish and get a triage
  explanation.
- **MCP-style tool registry** - validation, reconciliation and issue
  summaries exposed as named tools with input schemas and validated calls.
- **Workflow export** - an n8n-style workflow (schedule, validate, triage,
  human approval, quarantine-or-publish) with no credentials embedded.
- **Offline by default** - a deterministic fake model runs the whole demo
  with no network or key; a real client implements the same interface.

## Quick start

```bash
pip install -e .
python -m llm_data_automation
pytest -q
```

The demo validates a good batch, quarantines an anomalous batch
(including a personal email in a record, which the output never shows),
reconciles two sources that drift by one amount, and prints the
workflow nodes.

## Layout

```
config/automation.json        rules, prompt budget, approval policy
examples/                     synthetic good / anomalous batches, two sources
src/llm_data_automation/
  validation.py               deterministic rules
  redact.py                   PII redaction before prompting
  llm.py                      fake offline model, prompt building and hashing
  service.py                  run: validate, triage, audit
  reconcile.py                cross-source comparison by key and total
  tools.py                    MCP-style tool registry
  workflow.py                 n8n-style workflow export, no credentials
  cli.py                      demo
tests/                        pytest suite (10 tests)
docs/design.md                deterministic-first principle, guardrails
```

## Design choices

- **Suggestions, never actions.** Automation proposes; a person disposes.
  That is what makes LLM help safe to use on production data paths.
- **Redact at the boundary.** Anything that could identify a person is
  removed before prompting, not filtered from the answer afterwards.
- **The fake model is a feature.** The full flow is testable offline, so
  behaviour is pinned by tests rather than by a provider's mood.

Synthetic data only. No real datasets, credentials, or proprietary code.
