# Design

## Principle: deterministic first, language model second
Rules decide pass or quarantine. The language model never decides on its own:
it classifies a flagged issue, explains it in plain English, and suggests an
action. Every suggestion is logged and stays unapplied until a human approves.

## Guardrails
- Redaction before prompting: emails, phone numbers and PII-named fields are
  replaced before any record text reaches a prompt.
- Prompt budget: prompts over the configured limit are rejected, not truncated
  silently.
- Audit: each suggestion stores a SHA-256 of its prompt, the model name, the
  rule, and the suggested action, with applied always starting false.
- No secrets in exports: workflow exports contain node names and tool names
  only, never credentials or key values. A real model client reads its key
  from an environment variable named in deployment config, outside this repo.

## Tool layer
The registry mirrors MCP-style tooling: tools are listed with an input schema,
calls are validated for required arguments, and unknown tools fail fast. That
keeps automation composable without giving a model direct data access.

## Workflow layer
The generated workflow is n8n-style: schedule, deterministic validation,
triage, human approval, then quarantine or publish. The approval node is not
optional in the default config.
