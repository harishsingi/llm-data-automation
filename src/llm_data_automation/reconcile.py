def reconcile(left, right, config):
    key=config.key_column; amt=config.amount_column
    lm={r[key]:r for r in left if r.get(key) is not None}
    rm={r[key]:r for r in right if r.get(key) is not None}
    missing_in_right=sorted(set(lm)-set(rm)); missing_in_left=sorted(set(rm)-set(lm))
    mismatches=[]
    for k in sorted(set(lm)&set(rm)):
        if abs(float(lm[k].get(amt,0))-float(rm[k].get(amt,0)))>config.reconcile_tolerance:
            mismatches.append({"key":k,"left":lm[k].get(amt),"right":rm[k].get(amt)})
    total_left=round(sum(float(r.get(amt,0)) for r in left),2); total_right=round(sum(float(r.get(amt,0)) for r in right),2)
    return {"left_count":len(left),"right_count":len(right),"total_left":total_left,"total_right":total_right,
            "missing_in_right":missing_in_right,"missing_in_left":missing_in_left,"amount_mismatches":mismatches,
            "agrees": not missing_in_right and not missing_in_left and not mismatches}
