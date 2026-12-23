"""Expand long-only nested fund holdings, with explicit unknown exposure and cycle detection."""
import argparse
import json
import math
import sys
from datetime import date
from decimal import Decimal, InvalidOperation

def num(x):
    if isinstance(x, bool) or x is None:
        raise ValueError("expected a finite number")
    try:
        d = Decimal(str(x))
    except (InvalidOperation, ValueError):
        raise ValueError(f"invalid number: {x!r}") from None
    if not d.is_finite():
        raise ValueError("expected a finite number")
    return d

def iso(s):
    if not isinstance(s, str):
        raise ValueError("expected ISO calendar date (YYYY-MM-DD)")
    d = date.fromisoformat(s)
    if d.isoformat() != s:
        raise ValueError("expected ISO calendar date (YYYY-MM-DD)")
    return d

def unique_keys(mapping):
    out = {}
    for k, v in mapping:
        if k in out:
            raise ValueError(f"duplicate JSON key: {k}")
        out[k] = v
    return out

from collections import defaultdict

def analyze(data):
    roots=data["portfolio"]; funds=data["funds"]; leaf_items=data["known_leaves"]
    if not isinstance(leaf_items,list) or any(not isinstance(x,str) or not x for x in leaf_items):
        raise ValueError("known_leaves is a list of nonempty asset IDs")
    leaves=set(leaf_items)
    if leaves & set(funds):raise ValueError("an identifier cannot be both leaf and fund")
    def weights(mapping):
        if not isinstance(mapping,dict) or not mapping:raise ValueError("holdings must be nonempty object")
        out={k:num(v) for k,v in mapping.items()}
        if any(not k or not 0<=v<=1 for k,v in out.items()) or sum(out.values())!=1:
            raise ValueError("all weights must be in [0,1] and sum exactly to 1")
        return {k:v for k,v in out.items() if v}
    top=weights(roots); fund_maps={k:weights(v) for k,v in funds.items()}
    known=defaultdict(Decimal); unknown=defaultdict(Decimal); paths=[]
    max_paths=10000; max_depth=100
    def walk(node, weight, path):
        if node in path:raise ValueError("cycle: "+" -> ".join(path+[node]))
        if len(path)>=max_depth:raise ValueError("maximum nesting depth exceeded")
        if node in fund_maps:
            for child,v in sorted(fund_maps[node].items()):
                walk(child,weight*v,path+[node])
        else:
            target=known if node in leaves else unknown
            target[node]+=weight
            if len(paths)>=max_paths:raise ValueError("maximum leaf paths exceeded")
            paths.append({"path":path+[node],"weight":weight,"known_leaf":node in leaves})
    for k,w in sorted(top.items()):walk(k,w,[])
    return {"known_exposure":dict(known),"unresolved_exposure":dict(unknown),
            "coverage":sum(known.values(),Decimal(0)),
            "unresolved_weight":sum(unknown.values(),Decimal(0)),"paths":paths}

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.strip())
    p.add_argument("input", help="JSON path, or - for stdin")
    args = p.parse_args(argv)
    try:
        if args.input == "-":
            data = json.load(sys.stdin, object_pairs_hook=unique_keys)
        else:
            with open(args.input, encoding="utf-8") as f:
                data = json.load(f, object_pairs_hook=unique_keys)
        result = analyze(data)
        print(json.dumps(result, indent=2, sort_keys=True, default=str, allow_nan=False))
        return 0
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, ArithmeticError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
