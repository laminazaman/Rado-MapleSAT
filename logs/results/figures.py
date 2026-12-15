#!/usr/bin/env python3
"""
Figures and trace metrics for the report.

python3 figures.py [logs/rado-maplesat]

writes
  fig_cost.png        conflicts and search time vs vanilla MapleSAT, by coverage band (SAT / UNSAT)
  fig_trace.png       how quickly LRB starts branching on multiples of D
  trace_metrics.csv   one row per run: conflicts, CPU and search time, sweep length, bridge rate

Search time = CPU time - parse time - simplification time. On these instances preprocessing
(simplification) is about 97% of total CPU time, so total CPU time hides the search itself.
"""

import csv, glob, math, os, re, sys
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = sys.argv[1] if len(sys.argv) > 1 else "logs/rado-maplesat"
BASE = "maplesat"
MODES = ["learned", "phase-init", "phase-reward"]                    # compared against BASE
NAMES = {"learned": "Learned offline", "phase-init": "Offline", "phase-reward": "Online", "maplesat": "Vanilla"}
COLOURS = {"learned": "#257de0", "phase-init": "#f47230", "phase-reward": "#00b894"}
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
BANDS = [(0, .25, "<25%"), (.25, .6, "25–60%"), (.6, .999, "60–99%"), (.999, 2, "100%")]
MIN_SEARCH = 0.1     # time ratios only where vanilla searches >= 0.1 s (times are printed to 0.01 s)
MIN_N = 3            # leave a band empty if it has fewer instances than this
MAX_BLOCK = 30       # trace figure: first 30 conflicts


# ---------- reading logs ----------

def structure(a, b, c):
    """forced divisor D and coverage numerator D^2 R1 (same formulas as the report)"""
    if a == b and c > 1: return a, a * a * max(a, math.ceil(c / 2))   # ax + ay = cz
    if b == c:           return b, b * b * max(a + 1, b)               # ax + by = bz
    return 1, None

def parse_trace(s):
    """trace string -> list of blocks; block k = positions decided after k recorded conflicts"""
    blocks = [[]]
    for tok in s.split():
        if tok == "|": blocks.append([])
        else:
            m = re.match(r"(\d+)-", tok)
            if m: blocks[-1].append(int(m.group(1)))
    return blocks

def read_runs():
    runs = {}
    for path in glob.glob(os.path.join(ROOT, "*", "*_*_*.*.*.txt")):
        m = re.search(r"([^/]+)/(log|sat)_(\d+)_(\d+)\.(\d+)\.(\d+)\.txt$", path)
        if not m: continue
        mode, kind = m.group(1), m.group(2)
        n, a, b, c = map(int, m.groups()[2:])
        text = open(path, errors = "replace").read()
        res = re.search(r"^(UNSATISFIABLE|SATISFIABLE)", text, re.M)
        conf = re.search(r"^conflicts\s*:\s*(\d+)", text, re.M)
        cpu = re.search(r"^CPU time\s*:\s*([\d.]+)", text, re.M)
        pre = sum(float(x) for x in re.findall(r"(?:Parse|Simplification) time:\s*([\d.]+)", text))
        if not (res and conf and cpu): continue                       # timeout / unfinished
        R = n if kind == "log" else n + 1
        D, bound = structure(a, b, c)
        tr = re.search(r"^c rado-trace: (.*)$", text, re.M)
        runs[(mode, R, a, b, c, "UNSAT" if res.group(1).startswith("UN") else "SAT")] = dict(
            D = D, cov = None if (bound is None or D <= 1) else min(1.0, bound / R),
            conflicts = int(conf.group(1)), cpu = float(cpu.group(1)),
            search = max(float(cpu.group(1)) - pre, 0.0),
            blocks = parse_trace(tr.group(1)) if tr else None)
    return runs


# ---------- trace metrics ----------

def bridge_rate(blocks, D):
    """decisions on multiples of D after the first conflict, relative to chance (1/D)"""
    after = [p for blk in blocks[1:] for p in blk]
    return sum(p % D == 0 for p in after) / len(after) * D if len(after) >= 20 else None

def median(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else float("nan")

def geo(xs):
    return math.exp(sum(map(math.log, xs)) / len(xs)) if xs else float("nan")


# ---------- figures ----------

def style(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(MUTED)
    ax.tick_params(colors = MUTED, labelcolor = TEXT, labelsize = 10)
    ax.grid(axis = "y", color = GRID, linewidth = 0.8, zorder = 0)
    ax.set_axisbelow(True)

def fig_cost(runs):
    """lollipops from the 1x line: geometric-mean ratio vs vanilla, per coverage band"""
    keys = {k[1:] for k in runs if k[0] == BASE}
    fig, axes = plt.subplots(2, 2, figsize = (11, 8), sharey = "row")
    for row, (metric, label) in enumerate((("conflicts", "Conflicts"), ("search", "Search time"))):
        for col, res in enumerate(("SAT", "UNSAT")):
            ax = axes[row][col]
            counts = [0] * len(BANDS)
            for i, mode in enumerate(MODES):
                vals = []
                for lo, hi, _ in BANDS:
                    rs = []
                    for k in keys:
                        if k[-1] != res or (mode,) + k not in runs: continue
                        b, m = runs[(BASE,) + k], runs[(mode,) + k]
                        if b["cov"] is None or not lo <= b["cov"] < hi: continue
                        if metric == "conflicts":
                            rs.append((m["conflicts"] + 1) / (b["conflicts"] + 1))
                        elif b["search"] >= MIN_SEARCH:
                            rs.append(max(m["search"], 0.005) / b["search"])
                    vals.append(geo(rs) if len(rs) >= MIN_N else float("nan"))
                    counts[len(vals) - 1] = max(counts[len(vals) - 1], len(rs))
                xs = [p + (i - 1) * 0.25 for p in range(len(BANDS))]
                ax.vlines(xs, 1, vals, color = COLOURS[mode], linewidth = 2.5, zorder = 2)
                ax.scatter(xs, vals, s = 70, color = COLOURS[mode], edgecolors = "white", linewidths = 2,
                           zorder = 4, label = NAMES[mode])
            ax.set_yscale("log")
            ax.axhline(1, color = TEXT, linewidth = 1, zorder = 3)
            ax.set_xticks(range(len(BANDS)), [f"{b[2]}\nn = {n}" for b, n in zip(BANDS, counts)])
            ax.set_xlim(-0.5, len(BANDS) - 0.5)
            ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
            ax.set_title(f"{label}, {res} instances", loc = "left", fontsize = 12, color = TEXT)
            if row == 1: ax.set_xlabel("Coverage", color = TEXT)
            style(ax)
        axes[row][0].set_ylabel(f"{label} relative to vanilla (geo. mean)", color = TEXT)
        lo, hi = axes[row][0].get_ylim()                              # readable ticks for any range
        ticks = [t for t in (0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10) if lo <= t <= hi]
        if len(ticks) < 3: ticks = [t for t in (0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.1, 1.25, 1.5, 2) if lo <= t <= hi]
        axes[row][0].yaxis.set_major_locator(matplotlib.ticker.FixedLocator(ticks))
        axes[row][0].yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}×"))
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc = "upper center", ncol = 3, frameon = False, fontsize = 11)
    fig.text(0.01, 0.005, f"Below 1× = fewer than vanilla MapleSAT. Search time = CPU time minus parsing and simplification;\n"
             f"only instances where vanilla searches for ≥ {MIN_SEARCH} s. "
             f"Bands with fewer than {MIN_N} instances are left empty.",
             fontsize = 9, color = MUTED)
    fig.tight_layout(rect = (0, 0.04, 1, 0.95))
    fig.savefig("fig_cost.png", dpi = 200)

def fig_trace(runs):
    """(a) bridge rate per conflict block for vanilla; (b) bridge rate after the first conflict, per mode"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize = (11, 4.2), gridspec_kw = dict(width_ratios = (2, 1)))

    hits, expected = [0.0] * (MAX_BLOCK + 1), [0.0] * (MAX_BLOCK + 1)
    for k, r in runs.items():
        if k[0] != BASE or r["D"] <= 1 or not r["blocks"]: continue
        for i, blk in enumerate(r["blocks"][:MAX_BLOCK + 1]):
            hits[i] += sum(p % r["D"] == 0 for p in blk)
            expected[i] += len(blk) / r["D"]
    xs = [i for i in range(MAX_BLOCK + 1) if expected[i] > 0]
    ax1.plot(xs, [hits[i] / expected[i] for i in xs], color = COLOURS["learned"], linewidth = 2, marker = "o", markersize = 4)
    ax1.axhline(1, color = MUTED, linewidth = 1, linestyle = "--")
    ax1.text(MAX_BLOCK, 1.08, "chance", color = MUTED, fontsize = 9, ha = "right")
    ax1.set_xlabel("Conflicts so far", color = TEXT)
    ax1.set_ylabel("Decisions on multiples of D\n(relative to chance)", color = TEXT)
    ax1.set_title("Vanilla LRB learns to branch on multiples of D", loc = "left", fontsize = 12, color = TEXT)
    ax1.set_ylim(bottom = 0)
    style(ax1)

    order = [BASE] + MODES
    meds = [median([v for v in (bridge_rate(r["blocks"], r["D"]) for k, r in runs.items()
                                if k[0] == m and r["D"] > 1 and r["blocks"]) if v is not None]) for m in order]
    ax2.bar(range(len(order)), meds, width = 0.6, color = COLOURS["learned"], zorder = 2)
    for i, v in enumerate(meds):
        ax2.text(i, v + 0.08, f"{v:.1f}×", ha = "center", fontsize = 10, color = TEXT)
    ax2.axhline(1, color = MUTED, linewidth = 1, linestyle = "--")
    ax2.set_xticks(range(len(order)), [NAMES[m] for m in order], fontsize = 10)
    ax2.set_title("After the first conflict (median)", loc = "left", fontsize = 12, color = TEXT)
    style(ax2)
    fig.tight_layout()
    fig.savefig("fig_trace.png", dpi = 200)


def main():
    runs = read_runs()
    print(f"{len(runs)} finished runs in {ROOT}")
    with open("trace_metrics.csv", "w", newline = "") as f:
        w = csv.writer(f)
        w.writerow(["mode", "R", "a", "b", "c", "result", "D", "coverage", "conflicts", "cpu", "search",
                    "sweep_decisions", "bridge_rate"])
        for k in sorted(runs):
            r = runs[k]
            sweep = len(r["blocks"][0]) if r["blocks"] else ""
            br = bridge_rate(r["blocks"], r["D"]) if r["blocks"] and r["D"] > 1 else None
            w.writerow([*k, r["D"], "" if r["cov"] is None else round(r["cov"], 3), r["conflicts"], r["cpu"],
                        round(r["search"], 4), sweep, "" if br is None else round(br, 2)])
    fig_cost(runs)
    fig_trace(runs)
    for m in [BASE] + MODES:
        rs = [r for k, r in runs.items() if k[0] == m and r["D"] > 1 and r["blocks"]]
        print(f"{NAMES[m]:<16} sweep {median([len(r['blocks'][0]) for r in rs]):>5} decisions   "
              f"bridge rate {median([v for v in (bridge_rate(r['blocks'], r['D']) for r in rs) if v]):.1f}x")
    print("wrote fig_cost.png, fig_trace.png, trace_metrics.csv")

main()
