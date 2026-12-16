# Learning Rate Branching with Rado-Context

CS 680 / CS 846 Project: Can domain knowledge improve MapleSAT's learning rate branching (LRB)
heuristic for 3-colour and 3-variable Rado numbers?

Each method uses a **layer-colouring**: position `p` is assigned colour `layer(p)`,
where `layer(p)` is the number of times the forced divisor `D` divides `p`.

| Mode | Report Name | Description |
|---|---|---|
| `maplesat` | MapleSAT | Unmodified LRB (baseline) |
| `phase-reward` | Online | Adjusts variable rewards while solving. |
| `phase-init` | Offline | Sets initial polarities based on the layer-colouring |
| `learned` | Learned Offline | Sets initial polarities based on a learned-colouring |

## Setup

```bash
pip install numpy scikit-learn joblib matplotlib
cd solvers/rado-maplesat/simp && make rs        # builds maplesat_static
```

[Kissat](https://github.com/arminbiere/kissat) is needed only to generate training colourings.

## Running

```bash
./driver.sh R a b c mode D      # e.g. ./driver.sh 300 6 5 5 phase-init 5
```

Runs `n = R` (UNSAT) and `n = R - 1` (SAT), logging to
`logs/rado-maplesat/{mode}/log_{R}_{a}.{b}.{c}.txt` and `sat_{R-1}_{a}.{b}.{c}.txt`.
For `D = 1`, every mode runs as plain MapleSAT.

## Learned Offline Mode

```bash
python3 phase/phase.py train 'logs/kissat/sat/*'      # train on existing colourings
python3 phase/phase.py batch [test.txt]
./driver.sh R a b c learned D
```

Equations with logs in `logs/rado-maplesat/phase-reward` are test equations and are never
trained on.

## Figures

```bash
python3 results/figures.py logs/rado-maplesat
```

Writes `cost.png`, `trace.png` and `trace.csv` to `results/`.

Note to self: add reports + navigation info + test.txt + setup.
