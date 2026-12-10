# !/usr/bin/env python3
# Usage: python3 results/conflicts.py logs/rado-maplesat > results/conflicts.csv
import glob, math, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else "logs/rado-maplesat"

def coverage(R, a, b, c):
    if a == b and c > 1: D, R1 = a, max(a, math.ceil(c / 2)) 
    elif b == c: D, R1 = b, max(a + 1, b)            
    else: return ""
    return "" if D <= 1 else round(min(1, D * D * R1 / R), 3)

print("mode,R,a,b,c,result,conflicts,coverage")

for path in sorted(glob.glob(f"{root}/*/*_*_*.*.*.txt")):
    m = re.search(r"([^/]+)/(log|sat)_(\d+)_(\d+)\.(\d+)\.(\d+)\.txt$", path)
    if not m: continue
    mode, kind, R, a, b, c = m.group(1), m.group(2), *map(int, m.groups()[2:])
    text = open(path, errors="replace").read()
    conf = re.search(r"^conflicts\s*:\s*(\d+)", text, re.M)
    res = re.search(r"^(UNSATISFIABLE|SATISFIABLE|INDETERMINATE)", text, re.M)
    print(f"{mode},{R},{a},{b},{c},{ {'UNSATISFIABLE': 'UNSAT', 'SATISFIABLE': 'SAT'}.get(res.group(1), 'TIMEOUT') if res else 'NONE'},"
          f"{conf.group(1) if conf else ''},{coverage(R, a, b, c)}")