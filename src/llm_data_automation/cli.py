import argparse, json
from pathlib import Path
from .config import load_config
from .service import run
from .reconcile import reconcile
from .llm import FakeLLM
from .workflow import workflow_json

def load_json(p): return json.loads(Path(p).read_text())
def main(argv=None):
    ap=argparse.ArgumentParser(prog="llm-data-automation")
    ap.add_argument("--config", default="config/automation.json")
    ap.add_argument("--good", default="examples/records_good.json")
    ap.add_argument("--anomalous", default="examples/records_anomalous.json")
    ap.add_argument("--source-a", default="examples/source_a.json")
    ap.add_argument("--source-b", default="examples/source_b.json")
    args=ap.parse_args(argv)
    cfg=load_config(args.config)
    good=run(load_json(args.good), cfg); print(f"Good batch: {good['status']} ({good['records']} records, {good['issue_count']} issues)")
    bad=run(load_json(args.anomalous), cfg); print(f"Anomalous batch: {bad['status']} ({bad['issue_count']} issues)")
    for t in bad["triage"]: print(f"  row {t['row_index']} [{t['rule']}] -> {t['category']}: {t['suggested_action']} (approval required, not applied)")
    rec=reconcile(load_json(args.source_a), load_json(args.source_b), cfg)
    print(f"Reconcile: agrees={rec['agrees']} totals {rec['total_left']} vs {rec['total_right']} mismatches={rec['amount_mismatches']}")
    if not rec["agrees"]:
        print("  LLM triage:", FakeLLM().complete("reconcile drift between sources")["explanation"])
    print("Workflow nodes:", [n["name"] for n in json.loads(workflow_json(cfg.dataset))["nodes"]])
    return 0
if __name__=="__main__": raise SystemExit(main())
