#!/usr/bin/env python3
"""
model: gradient-boosted decision tree classifier
learn: SAT colourings

python3 phase/phase.py train 'logs/kissat/sat3/*'
python3 phase/phase.py batch test.txt
"""

import glob, itertools, math, os, re, sys
from math import gcd
import numpy as np
import joblib
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import GroupKFold

K = 3 # colours
FOLDS = 5 # cross-validation folds
MODEL = "phase/model.joblib" # where the trained model is saved
HINTS = "logs/hints" # where batch writes hint files
EXCLUDE = "logs/rado-maplesat/phase-reward" # test equations: never trained on

CNF = re.compile(r"clauses_(\d+)_(\d+)\.(\d+)\.(\d+)\.cnf") # instance path inside a Kissat log
NAME = re.compile(r"(\d+)_(\d+)\.(\d+)\.(\d+)") # {n}_{a}.{b}.{c} in a file name

# FEATURES

# reduced coefficients A, B, C, forced divisor D, and R1 (smallest n with a solution in [1, n])
def structure(a, b, c):
    g = gcd(gcd(a, b), c)
    A, B, C = a // g, b // g, c // g
    D = max(gcd(B, C), gcd(A, C), gcd(A, B))
    n = 1
    while not any((A * x + B * y) % C == 0 and 1 <= (A * x + B * y) // C <= n
                for x in range(1, n + 1) for y in range(1, n + 1)):
        n += 1
    return A, B, C, D, n

# how many times m divides each position (capped)
def val(pos, m, cap = 4):
    v = np.zeros_like(pos)
    if m <= 1: return v
    t = pos.copy()
    for _ in range(cap):
        hit = t % m == 0
        v += hit
        t = np.where(hit, t // m, t)
    return v

# one row of features per position 1...n
def features(a, b, c, n):
    A, B, C, D, R1 = structure(a, b, c)
    pos = np.arange(1, n + 1)
    layer = val(pos, D)
    rule = np.minimum(layer, 2) # hand-written layer colouring
    unit = pos // (D ** np.minimum(layer, 4))
    bound = D * D * R1
    cols = [
        layer, rule,
        pos % D, unit % D, # residues
        val(pos, A), val(pos, B), val(pos, C), # divisibility by each coefficient
        np.log(pos), pos / n, pos / bound, np.log(pos / bound),
        np.full(n, D), np.full(n, R1), np.full(n, A), np.full(n, B), np.full(n, C),
        np.full(n, int(B == C)), np.full(n, math.log(n)),
        np.where(pos < bound, rule, 3), # rule inside D^2 R1, "3" beyond
        rule * 4 + np.clip(np.floor(np.log2(pos / bound)) + 2, 0, 3), # layer x distance band
    ]
    return np.column_stack(cols).astype(np.float32), bound

# READING LOGS

# Kissat log -> (n, a, b, c, colouring), or None if not SAT
def read_log(path):
    text = open(path, errors = "replace").read()
    if not re.search(r"^s SATISFIABLE", text, re.M): return None
    m = CNF.search(text) or NAME.search(os.path.basename(path))
    if not m: return None
    n, a, b, c = map(int, m.groups())
    header = re.search(r"p cnf (\d+)", text)
    if header: n = int(header.group(1)) // K

    true = {int(t) for l in text.splitlines() if l.startswith("v ")
            for t in l[1:].split() if int(t) > 0}
    col = np.full(n, -1)

    for pos in range(1, n + 1):
        for i in range(K):
            if K * (pos - 1) + i + 1 in true: # variable for (pos, colour i)
                col[pos - 1] = i
                break

    return None if (col < 0).any() else (n, a, b, c, col)

# colours are interchangeable: relabel to agree with the layer rule as much as possible
def align(col, rule):
    perm = max(itertools.permutations(range(K)), key = lambda q: (np.array(q)[col] == rule).sum())
    return np.array(perm)[col]

# relabel so colours first appear in order 0, 1, 2 (position 1 gets colour 0)
def canonical(col):
    remap = {}
    for c in list(col) + list(range(K)):
        remap.setdefault(c, len(remap))
    return np.array([remap[c] for c in col])

# equations with any log in EXCLUDE
def test_equations():
    if not os.path.isdir(EXCLUDE):
        print(f"warning: {EXCLUDE} not found, nothing excluded")
        return set()
    out = set()
    for path in glob.glob(os.path.join(EXCLUDE, "**", "*"), recursive = True):
        m = NAME.search(os.path.basename(path))
        if m: out.add(tuple(map(int, m.groups()[1:])))
    return out

# one colouring per equation (the largest n), test equations skipped
def load(pattern):
    if os.path.isdir(pattern): pattern = os.path.join(pattern, "*")
    test = test_equations()
    best, skipped = {}, set()
    for path in sorted(glob.glob(pattern)):
        if not os.path.isfile(path): continue
        r = read_log(path)
        if r is None: continue
        n, a, b, c, col = r
        if (a, b, c) in test:
            skipped.add((a, b, c))
        elif n > len(best.get((a, b, c), [])):
            best[(a, b, c)] = col
    print(f"{len(skipped)} test equations skipped")

    data = []
    for (a, b, c), col in sorted(best.items()):
        X, bound = features(a, b, c, len(col))
        data.append(dict(abc = (a, b, c), n = len(col), X = X, y = align(col, X[:, 1].astype(int)), bound = bound))
    return data

# TRAINING

def new_model():
    return HistGradientBoostingClassifier(max_iter = 200, learning_rate = 0.1, max_leaf_nodes = 31,
                                          min_samples_leaf = 200, l2_regularization = 1.0, random_state = 0)

# stack equations into one training set; each equation gets total weight 1
def stack(data, idx):
    X = np.vstack([data[i]["X"] for i in idx])
    y = np.concatenate([data[i]["y"] for i in idx])
    w = np.concatenate([np.full(data[i]["n"], 1.0 / data[i]["n"]) for i in idx])
    return X, y, w

def train(pattern):
    data = load(pattern)
    if len(data) < FOLDS: sys.exit(f"only {len(data)} usable colourings")
    print(f"{len(data)} equations, {sum(d['n'] for d in data)} positions")

    # cross-validation: each equation is tested once, by a model that never trained on it
    fold_of, models, scores, train_acc = {}, [], [], []
    groups = np.arange(len(data))

    for k, (tr, te) in enumerate(GroupKFold(n_splits = FOLDS).split(groups, groups = groups)):
        X, y, w = stack(data, tr)
        model = new_model().fit(X, y, sample_weight = w)
        models.append(model)
        train_acc.append(np.average(model.predict(X) == y, weights = w))

        for i in te:
            d = data[i]
            fold_of[d["abc"]] = k
            pred, rule = model.predict(d["X"]), d["X"][:, 1].astype(int)
            inside = np.arange(1, d["n"] + 1) < d["bound"]
            for mask, part in ((inside, "inside"), (~inside, "beyond")):
                if mask.any():
                    scores.append((part, (pred[mask] == d["y"][mask]).mean(), (rule[mask] == d["y"][mask]).mean()))

        print(f"fold {k + 1}/{FOLDS} done")

    print("\nheld-out accuracy vs Kissat's colouring (mean over equations)")
    print(f"{'positions':<16}{'equations':>10}{'learned':>10}{'rule':>10}")

    for part, label in (("inside", "pos < D^2 R1"), ("beyond", "pos >= D^2 R1")):
        s = [(m, r) for where, m, r in scores if where == part]
        if s: print(f"{label:<16}{len(s):>10}{np.mean([m for m, _ in s]):>10.3f}{np.mean([r for _, r in s]):>10.3f}")

    held = np.mean([m for _, m, _ in scores])
    print(f"\ntrain {np.mean(train_acc):.3f} vs held-out {held:.3f} (a large gap means it memorises equations)")

    X, y, w = stack(data, range(len(data)))
    final = new_model().fit(X, y, sample_weight = w)
    os.makedirs(os.path.dirname(MODEL), exist_ok = True)
    joblib.dump(dict(final = final, folds = models, fold_of = fold_of), MODEL)
    print(f"saved {MODEL}")

# BATCH

def batch(path):
    bundle = joblib.load(MODEL)
    os.makedirs(HINTS, exist_ok = True)

    for line in open(path):
        if not line.strip() or line.startswith("#"): continue
        R, a, b, c = map(int, line.strip().split(","))

        # use the model that never saw this equation: its fold model, or the final model for test equations
        k = bundle["fold_of"].get((a, b, c))
        model = bundle["final"] if k is None else bundle["folds"][k]
        X, _ = features(a, b, c, R)
        cols = canonical(model.predict(X).astype(int))

        out = os.path.join(HINTS, f"hint_{R}_{a}.{b}.{c}.txt")
        with open(out, "w") as f:
            f.write("\n".join(map(str, cols)) + "\n")
        print(out)

if len(sys.argv) != 3 or sys.argv[1] not in ("train", "batch"):
    sys.exit(__doc__)
train(sys.argv[2]) if sys.argv[1] == "train" else batch(sys.argv[2])