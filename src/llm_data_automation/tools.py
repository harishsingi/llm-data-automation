import json
from .validation import validate
from .reconcile import reconcile

class ToolRegistry:
    """MCP-style tool registry: named tools, JSON-schema-like specs, validated calls."""
    def __init__(self, config):
        self.config=config
        self._tools={
            "validate_records": ({"required":["records"]}, lambda a: [{"row_index":i.row_index,"rule":i.rule,"detail":i.detail} for i in validate(a["records"], self.config)]),
            "reconcile_sources": ({"required":["left","right"]}, lambda a: reconcile(a["left"], a["right"], self.config)),
            "summarise_issues": ({"required":["issues"]}, lambda a: {"count":len(a["issues"]), "rules":sorted({x["rule"] for x in a["issues"]})}),
        }
    def list_tools(self):
        return [{"name":n,"input_schema":s} for n,(s,_) in sorted(self._tools.items())]
    def call(self, name, arguments):
        if name not in self._tools:
            raise KeyError(f"unknown tool {name}")
        schema, fn=self._tools[name]
        missing=[k for k in schema["required"] if k not in arguments]
        if missing:
            raise ValueError(f"missing arguments: {missing}")
        return fn(arguments)
