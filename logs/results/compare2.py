#!/usr/bin/env python3
"""Compare conflicts across solver modes, paired per instance, against vanilla MapleSAT.

  python3 compare.py                                   # learned, maplesat, phase-init, phase-reward
  python3 compare.py --root logs/rado-maplesat --modes learned phase-init --csv compare.csv

Reads logs/rado-maplesat/{mode}/log_{R}_{a}.{b}.{c}.txt (UNSAT run) and sat_{R-1}_... (SAT run).
Only instances that finished in every mode are compared. Ratio = (mode + 1) / (vanilla + 1),
so < 1 means fewer conflicts than vanilla; averages are geometric means.
"""
import argparse, csv, glob, math, os, re
from collections import defaultdict

BANDS = [(0, .25, "<25%"), (.25, .6, "25-60%"), (.6, .999, "60-99%"), (.999, 2, "100%")]
ORDER = [b[2] for b in BANDS]


def coverage(R, a, b, c):
    if a == b and c > 1: D, R1 = a, max(a, math.ceil(c / 2))   # E(a,a,b): D = a
    elif b == c:         D, R1 = b, max(a + 1, b)               # E(a,b,b): D = b
    else: return None
    return None if D <= 1 else min(1.0, D * D * R1 / R)


def read(root, mode):
    """{(R, a, b, c, SAT/UNSAT): conflicts} for finished runs of one mode."""
    out = {}
    for path in glob.glob(os.path.join(root, mode, "*_*_*.*.*.txt")):
        m = re.search(r"(log|sat)_(\d+)_(\d+)\.(\d+)\.(\d+)\.txt$", os.path.basename(path))
        if not m: continue
        kind, n, a, b, c = m.group(1), *map(int, m.groups()[1:])
        text = open(path, errors="replace").read()
        res = re.search(r"^(UNSATISFIABLE|SATISFIABLE)", text, re.M)
        conf = re.search(r"^conflicts\s*:\s*(\d+)", text, re.M)
        if res and conf:                                       # skip timeouts / unfinished runs
            R = n if kind == "log" else n + 1
            out[(R, a, b, c, "UNSAT" if res.group(1).startswith("UN") else "SAT")] = int(conf.group(1))
    return out


def geo(xs):
    return math.exp(sum(map(math.log, xs)) / len(xs)) if xs else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="logs/rado-maplesat")
    ap.add_argument("--modes", nargs="+", default=["learned", "maplesat", "phase-init", "phase-reward"])
    ap.add_argument("--base", default="maplesat", help="mode every ratio is against")
    ap.add_argument("--csv", help="also write a per-instance table here")
    args = ap.parse_args()

    runs = {m: read(args.root, m) for m in args.modes}
    for m in args.modes:
        print(f"{m:<14}{len(runs[m]):>6} finished runs")
    keys = sorted(set.intersection(*(set(r) for r in runs.values())))
    print(f"{len(keys)} runs finished in every mode\n")
    if not keys: return
    others = [m for m in args.modes if m != args.base]
    base = runs[args.base]

    def table(title, group):
        rows = defaultdict(list)
        for k in keys:
            g = group(k)
            if g is not None: rows[g].append(k)
        print(title)
        print(f"{'':<16}{'n':>5}" + "".join(f"{m:>22}" for m in others))
        for g in sorted(rows, key=lambda g: (ORDER.index(g) if g in ORDER else -1, str(g))):
            cells = []
            for m in others:
                r = [(runs[m][k] + 1) / (base[k] + 1) for k in rows[g]]
                wins = sum(x < 1 for x in r)
                cells.append(f"{geo(r):>8.2f}x  {wins:>4}/{len(r):<4}won")
            print(f"{str(g):<16}{len(rows[g]):>5}" + "".join(f"{c:>22}" for c in cells))
        print()

    print(f"Geometric-mean conflicts relative to {args.base} (<1 = fewer); 'won' = fewer conflicts than {args.base}\n")
    table("By result", lambda k: k[4])
    for res in ("SAT", "UNSAT"):
        def band(k, res=res):
            if k[4] != res: return None
            cov = coverage(*k[:4])
            if cov is None: return None
            return next(lab for lo, hi, lab in BANDS if lo <= cov < hi)
        table(f"{res} by coverage band (D = 1 left out)", band)

    best = defaultdict(lambda: defaultdict(int))                 # fastest mode per instance
    for k in keys:
        top = min(args.modes, key=lambda m: runs[m][k])
        best[k[4]][top] += 1
    for res in ("SAT", "UNSAT"):
        print(f"fewest conflicts ({res}): " + ", ".join(f"{m} {best[res][m]}" for m in args.modes))

    if args.csv:
        with open(args.csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["R", "a", "b", "c", "result", "coverage"] + args.modes)
            for k in keys:
                cov = coverage(*k[:4])
                w.writerow([*k, "" if cov is None else round(cov, 3)] + [runs[m][k] for m in args.modes])
        print(f"\nwrote {args.csv}")


if __name__ == "__main__":
    main()