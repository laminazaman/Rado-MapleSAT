# multiple colours, six terms

from pysat.solvers import Solver
import math

k = 3 # number of colours
m = 6 # number of terms
n = 1 # counter

# equation: a_1 x_1 + ... + a_{m-1} x_{m-1} + c = a_m x_m
a = [1, 1, 1, 1, 1, 1] # coefficients
x = [0, 0, 0, 0, 0, 0] # terms
c = 0 # constant

# return mapped variable (integer from [1, k * n])
# col = colour of variable, pos = position of variable
def mapped_variable(col, pos):
    return (pos - 1) * k + col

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

# specified positions don't form a monochromatic solution
def negative_clause(col, x):
    clause = []
    for i in range(m):
        clause.append(mapped_variable(col, x[i]))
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

# return list of values that satisfy equation
def solve_equation(n):
    solutions = []

    x[0] = n
    for x[1] in range(1, n + 1):
        for x[2] in range(1, n + 1):
            for x[3] in range(1, n + 1):
                for x[4] in range(1, n + 1):
                    x[5] = (a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + a[4] * x[4] + c) // a[5]
                    if a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + a[4] * x[4] + c == a[5] * x[5] and 1 <= x[5] and x[5] <= n:
                        solutions.append((x[0], x[1], x[2], x[3], x[4], x[5]))
    
    """
    x[1] = n
    for x[0] in range(1, n + 1):
        for x[2] in range(1, n + 1):
            for x[3] in range(1, n + 1):
                for x[4] in range(1, n + 1):
                    x[5] = (a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + a[4] * x[4] + c) // a[5]
                    if a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + a[4] * x[4] + c == a[5] * x[5] and 1 <= x[5] and x[5] <= n:
                        solutions.append((x[0], x[1], x[2], x[3], x[4], x[5]))

    x[2] = n
    for x[0] in range(1, n + 1):
        for x[1] in range(1, n + 1):
            for x[3] in range(1, n + 1):
                for x[4] in range(1, n + 1):
                    x[5] = (a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + a[4] * x[4] + c) // a[5]
                    if a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + a[4] * x[4] + c == a[5] * x[5] and 1 <= x[5] and x[5] <= n:
                        solutions.append((x[0], x[1], x[2], x[3], x[4], x[5]))

    x[3] = n
    for x[0] in range(1, n + 1):
        for x[1] in range(1, n + 1):
            for x[2] in range(1, n + 1):
                for x[4] in range(1, n + 1):
                    x[5] = (a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + a[4] * x[4] + c) // a[5]
                    if a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + a[4] * x[4] + c == a[5] * x[5] and 1 <= x[5] and x[5] <= n:
                        solutions.append((x[0], x[1], x[2], x[3], x[4], x[5]))

    x[4] = n
    for x[0] in range(1, n + 1):
        for x[1] in range(1, n + 1):
            for x[2] in range(1, n + 1):
                for x[3] in range(1, n + 1):
                    x[5] = (a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + a[4] * x[4] + c) // a[5]
                    if a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + a[4] * x[4] + c == a[5] * x[5] and 1 <= x[5] and x[5] <= n:
                        solutions.append((x[0], x[1], x[2], x[3], x[4], x[5]))
    """
    
    x[5] = n
    for x[0] in range(1, n + 1):
        for x[1] in range(1, n + 1):
            for x[2] in range(1, n + 1):
                for x[3] in range(1, n + 1):
                    x[4] = (-a[0] * x[0] - a[1] * x[1] - a[2] * x[2] - a[3] * x[3] + a[5] * x[5] - c) // a[4]
                    if a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + a[4] * x[4] + c == a[5] * x[5] and 1 <= x[4] and x[4] <= n:
                        solutions.append((x[0], x[1], x[2], x[3], x[4], x[5]))

    return solutions

with Solver(use_timer = True) as s:

    while True:

        # generate positive clauses
        s.add_clause(positive_clause(n))

        # list of values that satisfy equation
        equation_solutions = solve_equation(n)

        # generate negative clauses
        for i in range(len(equation_solutions)):
            for j in range(m):
                x[j] = equation_solutions[i][j]

            for j in range(1, k + 1):
                s.add_clause(negative_clause(j, x))

        # generate optional clauses
        for i in range(1, k + 1):
            s.add_clause(optional_clause(i, n))

        result = s.solve()

        # no monochromatic solution found
        if result:
            print("%d" % (n))

        # monochromatic solution found    
        else:
            print("%d %d %d %d %d %d %d" % (a[0], a[1], a[2], a[3], a[4], a[5], n))
            break

        n += 1