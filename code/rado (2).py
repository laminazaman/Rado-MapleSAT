# multiple colours, three terms, not incremental

# goal: find multiple colourings

from pysat.solvers import Solver
import math

k = 3 # number of colours
n = 94 # check sat or unsat

# equation: ax + by = cz
a = 3
b = 1
c = 1

# return mapped variable (integer from [1, r * n])
# col = colour of variable, pos = position of variable
def mapped_variable(col, pos):
    return (pos - 1) * k + col

# return colour of variable (integer from [1, r])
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

# one position can't be a specified colour
def optional_clause(col, pos):
    clause = []
    for i in range(1, k + 1):
        if i != col:
            clause.append(mapped_variable(i, pos))
    clause = [-i for i in clause]
    return clause

# return list of x, y, z values that satisfy ax + by = cz
def solve_equation(n):
    solutions = []

    for x in range(1, n + 1):
        for y in range(1, n + 1):
            z = (a*x + b*y) // c
            if a*x + b*y == c*z and 1 <= z and z <= n:
                solutions.append((x, y, z))

    return solutions

with Solver(use_timer = True) as s:

    # generate positive clauses
    s.add_clause(positive_clause(n))

    # list of x, y, z values that satisfy ax + by = cz
    equation_solutions = solve_equation(n)

    # generate negative clauses
    for i in range(len(equation_solutions)):
        x = equation_solutions[i][0]
        y = equation_solutions[i][1]
        z = equation_solutions[i][2]

        for j in range(1, k + 1):
            s.add_clause(negative_clause(j, x, y, z))

    # generate optional clauses
    for i in range(1, k + 1):
        s.add_clause(optional_clause(i, n))

    # output results
    result = s.solve()
    if result:
        print("No Monochromatic Solution Found")
    else:
        print("Monochromatic Solution Found")