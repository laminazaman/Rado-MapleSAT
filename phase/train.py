#!/usr/bin/env python3
"""
learn initial phase from SAT colourings

train: read SAT models, cross-validate (held-out equations), save the model
predict: write a hint file for one instance (one colour per line, line p = position p)
batch: write hint files for every instance in a driver command list

python3 phase/train.py train --models 'logs/kissat/sat3/*'
python3 phase/train.py predict --abc 6 5 5 --n 175 -o logs/hints/hint_175_6.5.5.txt
python3 phase/train.py batch --commands [file] --outdir logs/hints
"""

import argparse, glob, itertools, math, os, re, sys
from math import gcd
import numpy as np
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

K = 3
NAME = re.compile(r"(\d+)_(\d+)\.(\d+)\.(\d+)") # {n}_{a}.{b}.{c} in a file name

# equation structure (D, R1)
def structure(a, b, c):
    g = gcd(gcd(a, b), c)
    A, B, C = a // g, b // g, c // g
    D = max(gcd(B, C), gcd(A, C), gcd(A, B))
    n = 1
    while True: # smallest n such that [1, n] holds a solution
        if any((A * x + B * y) % C == 0 and 1 <= (A * x + B * y) // C <= n
               for x in range(1, n + 1) for y in range(1, n + 1)):
            return A, B, C, D, n
        n += 1

# m-adic valuation of each entry of p, capped
def val(p, m, cap = 4):
    v = np.zeros_like(p)
    if m <= 1:
        return v
    t = p.copy()
    for _ in range(cap):
        hit = t % m == 0
        v += hit
        t = np.where(hit, t // m, t)
    return v

def features(a, b, c, n):
    A, B, C, D, R1 = structure(a, b, c)
    p = np.arange(1, n + 1)
    vD = val(p, D)
    unit = p // (D ** np.minimum(vD, 4))
    bound = D * D * R1
    cols = [
        vD, np.minimum(vD, 2), # layer, hand-written rule
        p % D, unit % D, # residues
        val(p, A), val(p, B), val(p, C), # valuations by each coefficient
        np.log(p), p / n, p / bound, np.log(p / bound),
        np.full(n, D), np.full(n, R1), np.full(n, A), np.full(n, B), np.full(n, C),
        np.full(n, int(B == C)), np.full(n, math.log(n)),
        np.where(p < bound, np.minimum(vD, 2), 3),  # rule colour inside D^2 R1, "3" beyond (interaction)
        np.minimum(vD, 2) * 4 + np.clip(np.floor(np.log2(p / bound)) + 2, 0, 3),  # layer x distance band
    ]
    return np.column_stack(cols).astype(np.float32), bound

# labels
CNF = re.compile(r"clauses_(\d+)_(\d+)\.(\d+)\.(\d+)\.cnf")
HEADER = re.compile(r"p cnf (\d+)")

def read_log(path):
    text = open(path, errors = "replace").read()
    m = CNF.search(text) or NAME.search(os.path.basename(path))
    if not m: return None

    n, a, b, c = map(int, m.groups())
    h = HEADER.search(text)
    if h: n = int(h.group(1)) // K

    if not re.search(r"^s SATISFIABLE", text, re.M): return None 
    body = " ".join(l[1:] for l in text.splitlines() if l.startswith("v "))
    lits = {int(t) for t in body.split() if t.lstrip("-").isdigit() and int(t) > 0}

    return n, a, b, c, lits

def decode(lits, n):
    col = np.full(n, -1)
    for j in range(1, n + 1):
        for i in range(K):
            if K * (j - 1) + i + 1 in lits:
                col[j - 1] = i
                break
    return None if (col < 0).any() else col

# colours are interchangeable: pick the relabelling closest to the layer rule
def align(col, rule):
    best = max(itertools.permutations(range(K)), key = lambda p: (np.array(p)[col] == rule).sum())
    return np.array(best)[col]

# relabel so colours appear in order 0, 1, 2
def canonical(col):
    remap = {}
    for c in col:
        if c not in remap:
            remap[c] = len(remap)
    for c in range(K):
        remap.setdefault(c, len(remap))
    return np.array([remap[c] for c in col])

# don't train on test set
def excluded_equations(folder):
    if not folder: return set()
    if not os.path.isdir(folder):
        print(f"warning: {folder} not found, nothing excluded", file = sys.stderr)
        return set()
    out = set()
    for path in glob.glob(os.path.join(folder, "**", "*"), recursive = True):
        m = NAME.search(os.path.basename(path)) # {n}_{a}.{b}.{c}
        if m: out.add(tuple(map(int, m.groups()[1:]))) # keep (a, b, c), drop n
    return out

def load(pattern, exclude = frozenset()):
    best, skipped = {}, set() # one colouring per equation: the largest n

    for path in sorted(glob.glob(pattern, recursive = True)):
        if not os.path.isfile(path): continue
        r = read_log(path)
        if r is None: continue

        n, a, b, c, lits = r
        if (a, b, c) in exclude: # a test equation: never train on it
            skipped.add((a, b, c))
            continue

        col = decode(lits, n)
        if col is None or n < 2: continue
        if len(col) > len(best.get((a, b, c), [])):
            best[(a, b, c)] = col

    data = []

    for (a, b, c), col in sorted(best.items()):
        n = len(col)
        X, bound = features(a, b, c, n)
        data.append(dict(abc = (a, b, c), n = n, X = X, y = align(col, X[:, 1].astype(int)), bound = bound))

    if exclude: print(f"{len(exclude)} equations excluded; skipped colourings for {len(skipped)} of them")

    return data

# training

COEFFS = [13, 14, 15] # raw a, b, c columns (let the model memorise equations)
CATEGORICAL = [0, 1, 2, 3, 4, 5, 6, 16, 18, 19] # layer, rule, residues, valuations, family, interactions

def make_model(kind = "gbt", keep = None, C = 1.0):
    if kind == "logreg":
        keep = keep or list(range(20))
        cat = [k for k, i in enumerate(keep) if i in CATEGORICAL]
        num = [k for k, i in enumerate(keep) if i not in CATEGORICAL]
        prep = ColumnTransformer([("cat", OneHotEncoder(handle_unknown = "ignore"), cat),
                                  ("num", StandardScaler(), num)])
        return make_pipeline(prep, LogisticRegression(C = C, max_iter = 2000))
    return HistGradientBoostingClassifier(max_iter = 200, learning_rate = 0.1, max_leaf_nodes = 31,
                                          min_samples_leaf = 200, l2_regularization = 1.0, random_state = 0)

def fit(model, X, y, w):
    if hasattr(model, "steps"): # pipeline: route weights to the last step
        return model.fit(X, y, **{f"{model.steps[-1][0]}__sample_weight": w})
    return model.fit(X, y, sample_weight = w)

def group_key(d, how):
    a, b, c = d["abc"]
    D = int(d["X"][0, 11])
    if how == "D": return D # hold out every equation with this D
    if how == "family": return ("abb" if b == c else "aab", D) # same family and D
    return d["abc"] # just the equation

def stack(data, idx):
    X = np.vstack([data[i]["X"] for i in idx])
    y = np.concatenate([data[i]["y"] for i in idx])
    w = np.concatenate([np.full(data[i]["n"], 1.0 / data[i]["n"]) for i in idx])  # each equation counts once
    return X, y, w

def train(args):
    data = load(args.models, excluded_equations(args.exclude))
    if len(data) < 5:
        sys.exit(f"found {len(data)} usable models; need at least 5")
    print(f"{len(data)} equations, {sum(d['n'] for d in data)} positions")

    keep = [i for i in range(data[0]["X"].shape[1]) if not (args.no_coeffs and i in COEFFS)]
    for d in data: d["X"] = d["X"][:, keep]

    keys = [group_key(d, args.group) for d in data]
    uniq = {k: i for i, k in enumerate(dict.fromkeys(keys))}
    groups = np.array([uniq[k] for k in keys])
    folds = GroupKFold(n_splits = min(args.folds, len(uniq)))

    print(f"holding out by {args.group}: {len(uniq)} groups, {folds.n_splits} folds")
    train_acc = []
    fold_of, models = {}, []
    rows = [] # (coverage, inside?, model acc, rule acc) per equation

    for k, (tr, te) in enumerate(folds.split(groups, groups = groups)):
        X, y, w = stack(data, tr)
        model = fit(make_model(args.type, keep, args.C), X, y, w)
        models.append(model)
        train_acc.append(np.average(model.predict(X) == y, weights = w))

        for i in te:
            d = data[i]
            fold_of[d["abc"]] = k
            pred, rule = model.predict(d["X"]), (d["X"][:, 1]).astype(int)
            inside = np.arange(1, d["n"] + 1) < d["bound"]

            for mask, part in ((inside, "inside"), (~inside, "beyond")):
                if mask.any():
                    rows.append((part, (pred[mask] == d["y"][mask]).mean(), (rule[mask] == d["y"][mask]).mean()))
        
        print(f"fold {k + 1}/{folds.n_splits} done")

    print("\nheld-out accuracy vs the solver's colouring (mean over equations)")
    print(f"{'positions':<22}{'equations':>10}{'learned':>10}{'rule':>10}")

    for part, label in (("inside", "p < D^2 R1"), ("beyond", "p >= D^2 R1")):
        r = [(m, ru) for p, m, ru in rows if p == part]
        if r: print(f"{label:<22}{len(r):>10}{np.mean([m for m, _ in r]):>10.3f}{np.mean([ru for _, ru in r]):>10.3f}")

    held = np.mean([m for p, m, _ in rows])
    print(f"\noverfitting check: train {np.mean(train_acc):.3f} vs held-out {held:.3f} "
          f"(gap {np.mean(train_acc) - held:+.3f}; a large gap means it memorises equations)")

    X, y, w = stack(data, range(len(data)))
    final = fit(make_model(args.type, keep, args.C), X, y, w)
    if args.type == "logreg":
        show_weights(final, keep)

    joblib.dump(dict(final = final, folds = models, fold_of = fold_of, keep = keep), args.out)
    print(f"\nsaved {args.out}")

FEATURE_NAMES = ["layer", "rule", "p%D", "unit%D", "v_a", "v_b", "v_c", "log p", "p/n", "p/D2R1",
                "log p/D2R1", "D", "R1", "a", "b", "c", "family", "log n",
                "rule inside", "layer x band"]

# largest logistic-regression weights per colour
def show_weights(pipe, keep):
    names = pipe.steps[0][1].get_feature_names_out()
    lr = pipe.steps[-1][1]

    def pretty(nm):
        part, rest = nm.split("__", 1)
        if part == "num": return FEATURE_NAMES[keep[int(rest[1:])]]
        col, val = rest[1:].split("_", 1)
        return f"{FEATURE_NAMES[keep[int(col)]]} = {val}"
    
    print("\nlargest weights (logistic regression, standardised / one-hot features)")

    for k, coeff in zip(lr.classes_, lr.coef_):
        top = np.argsort(-np.abs(coeff))[:6]
        print(f"\tcolour {k}: " + ", ".join(f"{pretty(names[i])} {coeff[i]:+.2f}" for i in top))

# prediction 

def hint(bundle, a, b, c, n):
    k = bundle["fold_of"].get((a, b, c))
    model = bundle["folds"][k] if k is not None else bundle["final"] # never predict from a model that saw this equation
    X, _ = features(a, b, c, n)
    X = X[:, bundle.get("keep", list(range(X.shape[1])))]
    return canonical(model.predict(X).astype(int)), k is not None

def write(cols, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok = True)
    with open(path, "w") as f:
        f.write("\n".join(map(str, cols)) + "\n")

def predict(args):
    bundle = joblib.load(args.model)
    cols, held = hint(bundle, *args.abc, args.n)
    write(cols, args.out)
    print(f"wrote {args.out} ({'held-out fold model' if held else 'final model'})")

def batch(args):
    bundle = joblib.load(args.model)
    done = set()

    for line in open(args.commands):
        t = line.split()
        if len(t) < 5 or not t[0].endswith("driver.sh"): continue
        R, a, b, c = map(int, t[1:5])
        if (R, a, b, c) in done: continue

        done.add((R, a, b, c))
        cols, held = hint(bundle, a, b, c, R)
        path = os.path.join(args.outdir, f"hint_{R}_{a}.{b}.{c}.txt")

        write(cols, path)
        print(f"{path} ({'held-out' if held else 'final'})")

ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest = "cmd", required = True)
t = sub.add_parser("train")

t.add_argument("--models", required = True, help = "glob, quote it; ** recurses")
t.add_argument("--folds", type = int, default = 5)
t.add_argument("--out", default = "phase/model.joblib")
t.add_argument("--group", choices = ["equation", "family", "D"], default = "equation",
                help = "what to hold out together in cross-validation (D is the strictest)")

t.add_argument("--no-coeffs", action = "store_true", help = "drop raw a, b, c features")
t.add_argument("--type", choices = ["gbt", "logreg"], default = "gbt",
                help = "gradient-boosted trees or multinomial logistic regression")

t.add_argument("--C", type = float, default = 1.0, help = "logreg inverse regularisation (smaller = stronger)")
t.add_argument("--exclude", default = "logs/rado-maplesat/phase-reward",
                help = "never train on equations with a log in this folder ('' = exclude nothing)")

p = sub.add_parser("predict")

p.add_argument("--model", default = "phase/model.joblib")
p.add_argument("--abc", nargs = 3, type = int, required = True)
p.add_argument("--n", type = int, required = True, help = "use R (the UNSAT size); the file also covers R-1")
p.add_argument("-o", "--out", required = True)

bt = sub.add_parser("batch")

bt.add_argument("--model", default = "phase/model.joblib")
bt.add_argument("--commands", required = True)
bt.add_argument("--outdir", default = "hints")

args = ap.parse_args()
{"train": train, "predict": predict, "batch": batch}[args.cmd](args)