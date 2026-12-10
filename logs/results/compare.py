#!/usr/bin/env python3
# Usage: python3 results/compare.py results/conflicts.csv -> chart_modes.png, chart_coverage.png

import csv, math, sys
from collections import defaultdict
import matplotlib.pyplot as plt

BASE = "maplesat"
BLUE, ORANGE = "#257de0", "#f47230"
TEXT, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e7e7e7"

plt.rcParams.update({"font.size": 12, "axes.edgecolor": MUTED, "axes.labelcolor": TEXT,
                     "xtick.color": MUTED, "ytick.color": MUTED, "font.family": "DejaVu Sans"})

rows = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else "conflicts.csv")))

# keep instances with a forced divisor (coverage known) and a finished run
runs = {(r["mode"], r["R"], r["a"], r["b"], r["c"], r["result"]): (int(r["conflicts"]), float(r["coverage"]))
        for r in rows if r["coverage"] and r["conflicts"] and r["result"] in ("SAT", "UNSAT")}

modes = sorted({k[0] for k in runs} - {BASE})

# (+1 so 0-conflict runs don't break the log)
def ratio(mode, key):                     
    m, b = runs.get((mode, *key)), runs.get((BASE, *key))
    return None if not m or not b else ((m[0] + 1) / (b[0] + 1), b[1])

keys = [k[1:] for k in runs if k[0] == BASE]
geo = defaultdict(dict)
for mode in modes:
    for res in ("SAT", "UNSAT"):
        rs = [ratio(mode, k)[0] for k in keys if k[-1] == res and ratio(mode, k)]
        geo[mode][res] = math.exp(sum(map(math.log, rs)) / len(rs))

def style(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=GRID, linewidth=0.8); ax.set_axisbelow(True)

# ---- Chart 1: average conflicts relative to vanilla, per mode ----
fig, ax = plt.subplots(figsize=(9, 5.2))
w, x = 0.38, range(len(modes))
for i, (res, col) in enumerate((("SAT", BLUE), ("UNSAT", ORANGE))):
    vals = [geo[m][res] for m in modes]
    bars = ax.bar([p + (i - 0.5) * w for p in x], vals, w - 0.02, color=col, label=res, zorder=2)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v * 1.04, f"{v:.2f}×", ha="center", va="bottom",
                fontsize=11, color=TEXT)
ax.axhline(1, color=TEXT, linewidth=1.2, zorder=3)
ax.set_ylim(0, max(max(g.values()) for g in geo.values()) * 1.15)
ax.set_xticks(list(x), modes); ax.set_ylabel("Conflicts relative to vanilla (geometric mean)")
ax.set_title("Line at 1 = vanilla MapleSAT; below it = fewer conflicts", loc="left", fontsize=12, color=MUTED)
fig.suptitle("Rado heuristics vs vanilla MapleSAT", x=0.125, ha="left", fontsize=15, color=TEXT)
style(ax); ax.legend(frameon=False, loc="upper right")
fig.tight_layout(); fig.savefig("chart_modes.png", dpi=200)

# ---- Chart 2: phase-init benefit vs coverage of the layer colouring ----
mode = "phase-init" if "phase-init" in modes else modes[0]
fig, ax = plt.subplots(figsize=(9, 5.2))
for res, col, mk in (("SAT", BLUE, "o"), ("UNSAT", ORANGE, "^")):
    pts = [ratio(mode, k) for k in keys if k[-1] == res and ratio(mode, k)]
    ax.scatter([c for _, c in pts], [r for r, _ in pts], s=46, color=col, marker=mk, label=res,
               edgecolors="white", linewidths=1, alpha=0.9, zorder=3)
ax.set_yscale("log"); ax.axhline(1, color=TEXT, linewidth=1.2, zorder=2)
ax.set_xlabel("Coverage  (D²·R₁ / R)"); ax.set_ylabel("Conflicts Relative to MapleSAT (mean, log)")
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
# ax.set_title("Each point is one instance; below the line = fewer conflicts", loc="left", fontsize=12, color=MUTED)
fig.suptitle(f"Initial: Large Gains on High-Coverage SAT Instances", x=0.125, ha="left", fontsize=15, color=TEXT)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}×"))
style(ax); ax.legend(frameon=False, loc="upper right")
fig.tight_layout(); fig.savefig("chart_coverage.png", dpi=200)
print("wrote chart_modes.png, chart_coverage.png")
for m in modes: print(f"{m:>13}: SAT {geo[m]['SAT']:.2f}x  UNSAT {geo[m]['UNSAT']:.2f}x")

# ---- Chart 3: average ratio per coverage band, SAT and UNSAT panels ----
bands = [(0, .25, "<25%"), (.25, .6, "25–60%"), (.6, .999, "60–99%"), (.999, 1.01, "100%")]
show = [m for m in ("phase-init", "phase-reward") if m in modes] or modes[:2]
LABEL = {"phase-init": "Initial", "phase-reward": "Online"}
fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), sharey=True)
for ax, res in zip(axes, ("SAT", "UNSAT")):
    for i, (m, col) in enumerate(zip(show, (BLUE, ORANGE))):
        vals = []
        for lo, hi, _ in bands:
            rs = [r for r, c in (ratio(m, k) or (None, None) for k in keys if k[-1] == res) if r and lo <= c < hi]
            vals.append(math.exp(sum(map(math.log, rs)) / len(rs)) if rs else float("nan"))
        xs = [p + (i - 0.5) * 0.38 for p in range(len(bands))]
        ax.vlines(xs, 1, vals, color=col, linewidth=3, zorder=2)      # lollipop from the 1x line
        ax.scatter(xs, vals, s=90, color=col, marker="o" if i == 0 else "s", label=LABEL.get(m, m),
                   edgecolors="white", linewidths=1.5, zorder=4)
        for xv, v in zip(xs, vals):
            if v == v: ax.text(xv, v * (1.35 if v >= 1 else 0.72), f"{v:.2g}×", ha="center",
                               va="bottom" if v >= 1 else "top", fontsize=10, color=TEXT)
    ax.set_yscale("log"); ax.axhline(1, color=TEXT, linewidth=1.2, zorder=3)
    ax.set_xticks(range(len(bands)), [b[2] for b in bands]); ax.set_xlabel("Coverage")
    ax.set_title(f"{res} Instances", loc="left", fontsize=12, color=MUTED)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}×")); style(ax)
axes[0].set_ylabel("Conflicts Relative to MapleSAT (mean, log)")
axes[0].set_ylim(0.002, 4); axes[1].legend(frameon=False, loc="lower right")
# fig.suptitle("Phase guidance helps SAT instances once coverage is high; UNSAT barely moves",
             # x=0.07, ha="left", fontsize=14, color=TEXT)
fig.tight_layout(); fig.savefig("chart_bands.png", dpi=200)
print("wrote chart_bands.png")