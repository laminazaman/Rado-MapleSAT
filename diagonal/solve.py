from pysat.solvers import Cadical153
import sympy as sp

import math
import sys
import time

k = int(sys.argv[1]) # number of colours

# equation
a = sp.symbols('a', integer = True, positive = True)
a = sp.sympify(sys.argv[2], locals = {'a': a})
b = sp.sympify(sys.argv[3], locals = {'a': a})
c = sp.sympify(sys.argv[2], locals = {'a': a})

# input/output files
S_file = sys.argv[5]
log_file = sys.argv[6]

# read polynomials from file into set S
def read_polynomials(file):
    S = {}
    f = open(file, 'r')
    for i, line in enumerate(f, start = 1):
        poly = sp.sympify(line.strip(), locals = {'a': a})
        S[poly] = i
    f.close()
    return S

S = read_polynomials(S_file)

# return mapped variable (integer from [1, k * len(S)])
# col = colour of variable, pos = position of variable
def mapped_variable(col, pos):
    return (pos - 1) * k + col

# one polynomial (p) can be any of the given colours
def positive_clause(p):
    clause = []
    for i in range(1, k + 1):
        clause.append(mapped_variable(i, S[p]))
    return clause

# three specified polynomials don't form a monochromatic solution
def negative_clause(col, x, y, z):
    clause = []
    clause.append(mapped_variable(col, S[x]))
    clause.append(mapped_variable(col, S[y]))
    clause.append(mapped_variable(col, S[z]))
    clause = [-i for i in clause]
    return clause

# one polynomial is assigned at most one colour
def optional_clause(i, j, p):
    clause = []
    clause.append(mapped_variable(i, S[p]))
    clause.append(mapped_variable(j, S[p]))
    clause = [-i for i in clause]
    return clause

# return list of x, y, z values that satisfy ax + by = cz
def solve_equation():
    solutions = set()

    for x in S:
        for y in S:
            z, rem = sp.div(a*x + b*y, c)
            if rem == 0 and sp.expand(z) in S:
                solutions.add((x, y, z))

    return solutions

with Cadical153(use_timer = True) as s:

    generation_start = time.time()

    # list of x, y, z values that satisfy ax + by = cz
    equation_solutions = solve_equation()

    # generate negative clauses
    for (x, y, z) in equation_solutions:
        for i in range(1, k + 1):
            s.add_clause(negative_clause(i, x, y, z))

    for p in S:

        # generate positive clauses
        s.add_clause(positive_clause(p))

        # generate optional clauses
        for i in range(1, k + 1):
            for j in range(i + 1, k + 1):
                s.add_clause(optional_clause(i, j, p))

    generation_end = time.time()

    # track results
    solving_start = time.time()
    result = s.solve()
    solving_end = time.time()

    generation_time = generation_end - generation_start
    solving_time = solving_end - solving_start

    clause_count = s.nof_clauses()

f = open(log_file, "w")
f.write("Result: %s\n" % (result))
f.write("Generation time: %.2f seconds\n" % (generation_time))
f.write("Solving time: %.2f seconds\n" % (solving_time))
f.write("Number of clauses: %d\n" % (clause_count))
f.close()