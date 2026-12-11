# Created and owned by Shoukhin.
"""Stream JSONL data through a bounded top-level type audit."""
import argparse
import collections
import json
import math
import sys

MAX_LINE=1024*1024
TYPES={"string","integer","number","boolean","object","array","null"}

def pairs(items):
    result={}
    for key,value in items:
        if key in result:
            raise ValueError("duplicate key")
        result[key]=value
    return result

def finite_float(value):
    result=float(value)
    if not math.isfinite(result):
        raise ValueError("nonfinite number")
    return result

def invalid_constant(_):
    raise ValueError("invalid JSON constant")

def decode(raw):
    return json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=invalid_constant,parse_float=finite_float)

def contract(value):
    if not isinstance(value,dict) or set(value)-{"fields","allow_extra"}:
        raise ValueError("invalid contract")
    fields=value.get("fields")
    allow=value.get("allow_extra",False)
    if not isinstance(fields,dict) or not fields or type(allow) is not bool:
        raise ValueError("invalid contract fields")
    for name,spec in fields.items():
        if not isinstance(name,str) or not name or not isinstance(spec,dict) or set(spec)-{"type","required"}:
            raise ValueError("invalid field specification")
        if not isinstance(spec.get("type"),str) or spec["type"] not in TYPES or type(spec.get("required",True)) is not bool:
            raise ValueError("invalid field type or required flag")
    return fields,allow

def matches(v,t):
    if t=="null": return v is None
    if t=="number": return type(v) in (int,float)
    return type(v) is {"string":str,"integer":int,"boolean":bool,"object":dict,"array":list}[t]

def audit(stream,schema,max_diagnostics=25):
    fields,allow=contract(schema)
    if type(max_diagnostics) is not int or not 0<=max_diagnostics<=1000:
        raise ValueError("invalid diagnostic cap")
    errors=collections.Counter()
    diagnostics=[]
    valid=invalid=blank=physical=0
    def fail(line,code):
        nonlocal invalid
        invalid+=1
        errors[code]+=1
        if len(diagnostics)<max_diagnostics:
            diagnostics.append({"line":line,"code":code})
    while True:
        raw=stream.readline(MAX_LINE+1)
        if not raw:
            break
        physical+=1
        if len(raw)>MAX_LINE:
            while raw and not raw.endswith(b"\n"):
                raw=stream.readline(MAX_LINE+1)
            fail(physical,"line_too_long")
            continue
        if not raw.strip():
            blank+=1
            continue
        try:
            value=decode(raw)
        except (ValueError,UnicodeError,RecursionError,OverflowError):
            fail(physical,"invalid_json")
            continue
        if not isinstance(value,dict):
            fail(physical,"not_object")
        elif any(spec.get("required",True) and key not in value for key,spec in fields.items()):
            fail(physical,"missing_required")
        elif not allow and set(value)-set(fields):
            fail(physical,"extra_field")
        elif any(not matches(value[k],spec["type"]) for k,spec in fields.items() if k in value):
            fail(physical,"type_mismatch")
        else:
            valid+=1
    return {"physical_lines":physical,"valid_records":valid,"invalid_records":invalid,
            "blank_lines":blank,"error_counts":dict(sorted(errors.items())),
            "diagnostics":diagnostics,"diagnostics_omitted":invalid-len(diagnostics)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("contract")
    p.add_argument("records")
    p.add_argument("--max-diagnostics",type=int,default=25)
    a=p.parse_args()
    try:
        with open(a.contract,"rb") as f:
            raw=f.read(MAX_LINE+1)
            if len(raw)>MAX_LINE:
                raise ValueError("contract too large")
            schema=decode(raw)
        with open(a.records,"rb") as f:
            result=audit(f,schema,a.max_diagnostics)
        print(json.dumps(result,indent=2))
    except (OSError,ValueError,UnicodeError,RecursionError,OverflowError):
        p.error("invalid contract, diagnostic limit or input file")
    return 1 if result["invalid_records"] else 0
if __name__=="__main__":
    sys.exit(main())
