import json
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Config:
    dataset: str
    key_column: str
    amount_column: str
    max_prompt_chars: int
    require_human_approval: bool
    rules: dict
    reconcile_tolerance: float

def load_config(path):
    d=json.loads(Path(path).read_text())
    return Config(dataset=d["dataset"], key_column=d["key_column"], amount_column=d["amount_column"],
        max_prompt_chars=int(d.get("max_prompt_chars",4000)), require_human_approval=bool(d.get("require_human_approval",True)),
        rules=d.get("rules",{}), reconcile_tolerance=float(d.get("reconcile_tolerance",0.01)))
