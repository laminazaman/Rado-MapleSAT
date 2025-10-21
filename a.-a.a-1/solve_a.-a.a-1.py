from pysat.solvers import Cadical153
import math
import sympy as sp
import time

k = 3 # number of colours

# equation
a = sp.symbols('a', integer = True, positive = True)
a, b, c = a, -a, a - 1

# input/output files
S_file = "S_a.-a.a-1.txt"
log_file = "log_a.-a.a-1.txt"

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

# return mapped variable (integer from [1, k * n])
# col = colour of variable, pos = position of variable
def mapped_variable(col, pos):
    return (S[pos] - 1) * k + col

# return colour of variable (integer from [1, k])
# var = mapped variable
def variable_colour(var):
    if var % k == 0:
        return k
    else:
        return var % k

# return position of variable (integer from [1, n])
# var = mapped variable
def variable_position(var):
    return math.ceil(var / k)

# one position can be any of the given colours
def positive_clause(pos):
    clause = []
    for i in range(1, k + 1):
        clause.append(mapped_variable(i, pos))
    return clause

# three specified positions don't form a monochromatic solution
def negative_clause(col, x, y, z):
    clause = []
    clause.append(mapped_variable(col, x))
    clause.append(mapped_variable(col, y))
    clause.append(mapped_variable(col, z))
    clause = [-i for i in clause]
    return clause

# one position is assigned at most one colour
def optional_clause(i, j, pos):
    clause = []
    clause.append(mapped_variable(i, pos))
    clause.append(mapped_variable(j, pos))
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