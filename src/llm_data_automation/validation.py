from dataclasses import dataclass

@dataclass
class Issue:
    row_index: int
    rule: str
    detail: str

def validate(records, config):
    issues=[]; seen=set()
    rules=config.rules
    for i,r in enumerate(records):
        for col in rules.get("not_null",[]):
            if r.get(col) is None or r.get(col)=="":
                issues.append(Issue(i,"not_null",f"{col} is null"))
        amt=r.get(config.amount_column)
        if isinstance(amt,(int,float)):
            if amt < rules.get("amount_min", float("-inf")):
                issues.append(Issue(i,"amount_min",f"amount {amt} below minimum"))
            if amt > rules.get("amount_max", float("inf")):
                issues.append(Issue(i,"amount_max",f"amount {amt} above maximum"))
        key=r.get(config.key_column)
        if key is not None:
            if key in seen:
                issues.append(Issue(i,"duplicate_key",f"duplicate key {key}"))
            seen.add(key)
    return issues
