#!/usr/bin/env python3
"""
Figures and trace metrics for the report.

python3 figures.py [logs/rado-maplesat]

writes
  logs/results/cost.png        conflicts and search time vs MapleSAT, by coverage band (SAT / UNSAT)
  logs/results/trace.png       LRB reward per layer, and how often each layer is branched on 
  logs/results/trace.csv   one row per run: conflicts, CPU and search time, sweep length, bridge rate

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
NAMES = {"learned": "Learned offline", "phase-init": "Offline", "phase-reward": "Online", "maplesat": "MapleSAT"}
COLOURS = {"learned": "#257de0", "phase-init": "#f47230", "phase-reward": "#00b894"}
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
BANDS = [(0, .25, "<25%"), (.25, .6, "25–60%"), (.6, .999, "60–99%"), (.999, 2, "100%")]
EPS = 0.005         # floor for search times: parse/simplification times are printed to 0.01 s,
                    # so a search time near 0 is rounding error and would divide by zero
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
        diag = [(int(l), float(sm), float(mn)) for l, _, sm, mn in
                re.findall(r"^c rado-diag:\s+(\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)", text, re.M)]
        runs[(mode, R, a, b, c, "UNSAT" if res.group(1).startswith("UN") else "SAT")] = dict(
            D = D, cov = None if (bound is None or D <= 1) else min(1.0, bound / R),
            conflicts = int(conf.group(1)), cpu = float(cpu.group(1)),
            search = max(float(cpu.group(1)) - pre, 0.0),
            blocks = parse_trace(tr.group(1)) if tr else None, diag = diag)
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
    """lollipops from the 1x line: geometric-mean ratio vs MapleSAT, per coverage band"""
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
                        else:
                            rs.append(max(m["search"], EPS) / max(b["search"], EPS))
                    vals.append(geo(rs))
                    counts[len(vals) - 1] = max(counts[len(vals) - 1], len(rs))
                xs = [p + (i - 1) * 0.25 for p in range(len(BANDS))]
                ax.vlines(xs, 1, vals, color = COLOURS[mode], linewidth = 2.5, zorder = 2)
                ax.scatter(xs, vals, s = 70, color = COLOURS[mode], edgecolors = "white", linewidths = 2,
                           zorder = 4, label = NAMES[mode])
                for x, v in zip(xs, vals):                             # near 0 a linear axis can't separate values,
                    if v == v and v < 0.3:                             # so label them
                        side = -1 if i == 0 else 1                     # beside the stem, away from its neighbour
                        ax.text(x + 0.05 * side, v + 0.03, "<0.01×" if v < 0.01 else f"{v:.2f}×",
                                ha = "right" if side < 0 else "left", fontsize = 9, color = TEXT, zorder = 5)
            ax.axhline(1, color = TEXT, linewidth = 1, zorder = 3)
            ax.set_xticks(range(len(BANDS)), [f"{b[2]}\nn = {n}" for b, n in zip(BANDS, counts)])
            ax.set_xlim(-0.5, len(BANDS) - 0.5)
            ax.set_title(f"{label}, {res} instances", loc = "left", fontsize = 12, color = TEXT)
            if row == 1: ax.set_xlabel("Coverage", color = TEXT)
            style(ax)
        axes[row][0].set_ylabel(f"{label} relative to MapleSAT (geo. mean)", color = TEXT)
        lo, hi = axes[row][0].get_ylim()
        axes[row][0].set_ylim(0, max(1.3, hi * 1.1))                  # linear, from 0; rows share y
        axes[row][0].yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}×"))
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc = "upper center", ncol = 3, frameon = False, fontsize = 11)
    fig.tight_layout(rect = (0, 0.04, 1, 0.95))
    fig.savefig("logs/results/cost.png", dpi = 200)

def layer(p, D):
    """layer of position p, with layers >= 2 merged (they share a colour)"""
    l = 0
    while l < 2 and p % D == 0: p //= D; l += 1
    return l

def fig_trace(runs):
    """(a) LRB's mean reward per layer, relative to layer 0 (from -rado-diag)
       (b) decisions per position in each layer, relative to chance, before / after the first conflict"""
    rew = [[], [], []]
    pos, before, after = [0.0] * 3, [0.0] * 3, [0.0] * 3
    for k, r in runs.items():
        if k[0] != BASE or r["D"] <= 1: continue
        if r["diag"]:
            acc = [[0.0, 0.0] for _ in range(3)]                       # (reward sum, samples), layers >= 2 merged
            for l, samples, mean in r["diag"]:
                acc[min(l, 2)][0] += samples * mean
                acc[min(l, 2)][1] += samples
            if acc[0][0] > 0:
                for l in range(3):
                    if acc[l][1] > 0: rew[l].append(acc[l][0] / acc[l][1] / (acc[0][0] / acc[0][1]))
        if r["blocks"] and len(r["blocks"]) > 1:
            n, D = k[1] if k[-1] == "UNSAT" else k[1] - 1, r["D"]
            cnt = [0] * 3
            for p in range(1, n + 1): cnt[layer(p, D)] += 1
            for l in range(3): pos[l] += cnt[l] / n                     # each run counts once
            for blocks, acc in ((r["blocks"][:1], before), (r["blocks"][1:], after)):
                ps = [p for blk in blocks for p in blk]
                for p in ps: acc[layer(p, D)] += 1 / len(ps)
    rate = lambda acc: [acc[l] / pos[l] for l in range(3)]             # share of decisions / share of positions
    reward = [median(x) for x in rew]
    lo = [sorted(x)[len(x) // 4] for x in rew]
    hi = [sorted(x)[3 * len(x) // 4] for x in rew]

    names = ["Layer 0", "Layer 1", "Layer ≥ 2"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize = (11, 4.3))
    ax1.bar(range(3), reward, width = 0.55, color = "#257de0", zorder = 2,
            yerr = [[m - l for m, l in zip(reward, lo)], [h - m for m, h in zip(reward, hi)]],
            error_kw = dict(ecolor = MUTED, capsize = 4, linewidth = 1.2))
    for x, v, h in zip(range(3), reward, hi):
        ax1.text(x, h + 0.08, f"{v:.1f}×", ha = "center", fontsize = 10, color = TEXT)
    ax1.set_title("LRB reward, relative to layer 0", loc = "left", fontsize = 12, color = TEXT)
    ax1.set_ylabel("Mean reward (median over runs)", color = TEXT)

    for i, (vals, lab, col) in enumerate(((rate(before), "Before first conflict", "#b3b3b3"),
                                           (rate(after), "After first conflict", "#257de0"))):
        xs = [l + (i - 0.5) * 0.36 for l in range(3)]
        ax2.bar(xs, vals, width = 0.34, color = col, label = lab, zorder = 2, edgecolor = "white", linewidth = 2)
        for x, v in zip(xs, vals):
            ax2.text(x, v + 0.1, f"{v:.1f}×", ha = "center", fontsize = 10, color = TEXT)
    ax2.set_title("How often each layer is branched on", loc = "left", fontsize = 12, color = TEXT)
    ax2.set_ylabel("Decisions per position (vs. chance)", color = TEXT)
    ax2.legend(frameon = False, fontsize = 10, loc = "upper left")
    for ax in (ax1, ax2):
        ax.axhline(1, color = MUTED, linewidth = 1, linestyle = "--", zorder = 3)
        ax.set_xticks(range(3), names)
        ax.set_ylim(0, None)
        style(ax)
    fig.tight_layout()
    fig.savefig("logs/results/trace.png", dpi = 200)
    return reward, rate(before), rate(after), len(rew[1])


def main():
    runs = read_runs()
    print(f"{len(runs)} finished runs in {ROOT}")
    with open("logs/results/trace.csv", "w", newline = "") as f:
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
    reward, before, after, nrew = fig_trace(runs)
    print(f"LRB reward vs layer 0 ({nrew} MapleSAT runs): " + ", ".join(f"{v:.2f}x" for v in reward))
    print("decisions per position vs chance, before 1st conflict: " + ", ".join(f"{v:.2f}x" for v in before))
    print("decisions per position vs chance, after 1st conflict:  " + ", ".join(f"{v:.2f}x" for v in after))
    for m in [BASE] + MODES:
        rs = [r for k, r in runs.items() if k[0] == m and r["D"] > 1 and r["blocks"]]
        print(f"{NAMES[m]:<16} sweep {median([len(r['blocks'][0]) for r in rs]):>5} decisions   "
              f"bridge rate {median([v for v in (bridge_rate(r['blocks'], r['D']) for r in rs) if v]):.1f}x")
    print("wrote logs/results/cost.png, logs/results/trace.png, logs/results/trace.csv")

main()