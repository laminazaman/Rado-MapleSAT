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

## Layout

```
code/                       Rado number generation scripts
datasets/                   training & test data
logs/                       maintain log files for each instance
phase/                      classifier to learn colourings
results/                    experimental results
solvers/rado-maplesat/      MapleSAT with Rado-context (changes in core/Solver.cc)
driver.sh                   driver script to generate CNF files and run Rado-MapleSAT
```

## Setup

```bash
pip install numpy scikit-learn joblib matplotlib

cd solvers/rado-maplesat/simp && make rs      # build MapleSAT

cd solvers/rado-maplesat/simp           # rebuild MapleSAT
make MROOT=.. clean
make MROOT=.. rs
```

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
python3 phase/phase.py batch [test.txt]      # test set: R, a, b, c per line
./driver.sh R a b c learned D
```

## Datasets

Training Set: datasets/train.txt    -   training set for learned offline mode
Test Set: datasets/test.txt         -   test set for all modes

## Figures

```bash
python3 results/figures.py logs/rado-maplesat
```

Writes `cost.png`, `trace.png` and `trace.csv` to `results/`.