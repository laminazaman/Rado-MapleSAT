# k = 2, E = x + my = z, R = m**2 + 3m + 1, for all m > 0

from pysat.solvers import Cadical153
import math
import sympy as sp

k = 2 # number of colours

# equation: x + my = z
m = sp.symbols('m', integer = True, positive = True)
a, b, c = 1, m, 1
S = {1: 1, m + 1: 2, m + 2: 3, m**2 + 2*m + 1: 4, m**2 + 3*m + 1: 5}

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

    """
    for x in S:
        for y in S:
            for z in S:
                if sp.expand(a*x + b*y - c*z) == 0:
                    solutions.add((x, y, z))
    """

    for x in S:
        for y in S:
            z, rem = sp.div(a*x + b*y, c)
            if rem == 0 and sp.expand(z) in S:
                solutions.add((x, y, z))

    return solutions

with Cadical153(use_timer = True) as s:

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

    # track results
    result = s.solve()
    print(result)