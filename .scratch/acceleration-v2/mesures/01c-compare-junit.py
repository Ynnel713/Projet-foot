"""Compare des rapports JUnit de pytest : identifiants des tests et leur issue (passé, échec, erreur, ignoré)."""
import sys
import xml.etree.ElementTree as ET
from collections import Counter

def outcomes(path):
    out = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        key = f'{case.get("classname")}::{case.get("name")}'
        kind = "passed"
        for child in case:
            if child.tag in ("failure", "error", "skipped"):
                kind = child.tag
        assert key not in out, f"doublon {key}"
        out[key] = kind
    return out

ref_path, *others = sys.argv[1:]
ref = outcomes(ref_path)
print(ref_path, len(ref), dict(Counter(ref.values())))
for p in others:
    o = outcomes(p)
    print(p, len(o), dict(Counter(o.values())),
          "identique" if o == ref else f"DIFFÉRENT : {len(set(o) ^ set(ref))} identifiants, "
          f"{sum(1 for k in set(o) & set(ref) if o[k] != ref[k])} issues")
