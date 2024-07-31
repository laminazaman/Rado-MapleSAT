# multiple colours, four terms

from pysat.solvers import Solver
import math
import time
import itertools

k = 3 # number of colours
m = 4 # number of terms
n = 1 # counter

# equation: a_0 x_0 + ... + a_{m-1} x_{m-1} + c = 0
a = [1, 1, 1, -1] # coefficients
x = [0, 0, 0, 0] # terms
c = 0 # constant

start = time.time()
neg_time = 0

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
def negative_clause(col, x):
    clause = []
    for i in range(m):
        clause.append(-1 * mapped_variable(col, x[i]))
    return clause

# one position can't be a specified colour
def optional_clause(col, pos):
    clause = []
    for i in range(1, k + 1):
        if i != col:
            clause.append(-1 * mapped_variable(i, pos))
    return clause

# return list of values that satisfy equation
def solve_equation(n):
    solutions = []

    x[0] = n
    for x[1] in range(1, n + 1):
        for x[2] in range(1, n + 1):
            x[3] = (a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + c) // -a[3]
            if a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + c == 0 and 1 <= x[3] and x[3] <= n:
                solutions.append((x[0], x[1], x[2], x[3]))

    x[1] = n
    for x[0] in range(1, n + 1):
        for x[2] in range(1, n + 1):
            x[3] = (a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + c) // -a[3]
            if a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + c == 0 and 1 <= x[3] and x[3] <= n:
                solutions.append((x[0], x[1], x[2], x[3]))

    x[2] = n
    for x[0] in range(1, n + 1):
        for x[1] in range(1, n + 1):
            x[3] = (a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + c) // -a[3]
            if a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + c == 0 and 1 <= x[3] and x[3] <= n:
                solutions.append((x[0], x[1], x[2], x[3]))

    x[3] = n
    for x[0] in range(1, n + 1):
        for x[1] in range(1, n + 1):
            x[2] = (a[0] * x[0] + a[1] * x[1] + a[3] * x[3] + c) // -a[2]
            if a[0] * x[0] + a[1] * x[1] + a[2] * x[2] + a[3] * x[3] + c == 0 and 1 <= x[2] and x[2] <= n:
                solutions.append((x[0], x[1], x[2], x[3]))

    return solutions

# validate coefficients by checking regularity
# Theorem 1.1 (i)
def regular(coeffs):
    for i in range(1, len(coeffs) + 1):
        for subset in itertools.combinations(coeffs, i):
            if sum(subset) == 0:
                return True
    return False

# implement exact formulas for families of 3-colour Rado numbers
# Theorem 1.2 from ISAAC paper
def theorems():
    if a[0] == 1 and a[1] == -1 and -a[2] >= 1: # eqn: x - y = (m - 2)z
        m = -a[2] + 2
        return m ** 3 - m ** 2 - m - 1
    elif a[0] == -a[1] and -a[2] == a[0] - 1 and a[0] >= 3: # eqn: a(x - y) = (a - 1)z
        return a[0] ** 3 + (a[0] - 1) ** 2
    elif a[0] == -a[1] and -a[2] >= 1 and a[0] >= -a[2] + 2 and math.gcd(a[0], -a[2]) == 1: # eqn: a(x - y) = bz
        return a[0] ** 3
    else:
        return 0

# converts model to RGB string
def toWord(model):
    model = [m % k for m in model if m > 0]
    cols = []
    
    current = model[0]
    count = 1

    for i in range (1, len(model)):
        if model[i] == current:
            count += 1
        else:
            cols.append(str(current) + "^" + str(count))
            current = model[i]
            count = 1

    cols.append(str(current) + "^" + str(count))
    return " + ".join(cols)

# consistency checking
def check(model, n):
    model = [m % k for m in model if m > 0]
    equation_solutions = solve_equation(n)

    for i in range(len(equation_solutions)):
        for j in range(m):
            x[j] = equation_solutions[i][j]

        if model[x[0] - 1] == model[x[1] - 1] and model[x[1] - 1] == model[x[2] - 1] and model[x[2] - 1] == model[x[3] - 1]:
            return "Monochromatic Solution Found"
    
    return ""

# validate coefficients by checking regularity
if regular(a) == False:
    print("Not Regular")
    # exit(1)

"""
# check that a theorem can be applied, output results
if theorems():
    end = time.time() #end timer
    print("R = %d" % (theorems()))
    print("Program Time: %.2f seconds" % (end - start))
    exit(1)
"""

with Solver(use_timer = True) as s:

    while True:

        # generate positive clauses
        s.add_clause(positive_clause(n))

        neg_start = time.time()

        # list of values that satisfy equation
        equation_solutions = solve_equation(n)

        # generate negative clauses
        for i in range(len(equation_solutions)):
            for j in range(m):
                x[j] = equation_solutions[i][j]

            for j in range(1, k + 1):
                s.add_clause(negative_clause(j, x))

        neg_end = time.time()
        neg_time += (neg_end - neg_start)

        # generate optional clauses
        for i in range(1, k + 1):
            s.add_clause(optional_clause(i, n))

        result = s.solve()
        end = time.time()

        # no monochromatic solution found
        if result:
            model = s.get_model()
            print("R > %d" % (n), toWord(model), check(model, n))

        # monochromatic solution found    
        else:
            print("R = %d" % (n))
            print("Program Time: %.2f seconds" % (end - start))
            print("SAT Time: %.2f seconds" % s.time_accum())
            print("Negative Clause Time: %.2f seconds" % neg_time)

            f = open("runtimes.txt", "a")
            f.write("%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%.2f\t%.2f\t%.2f\n" % (k, m, c, a[0], a[1], a[2], a[3], n, s.time_accum(), end - start, neg_time))
            f.close()

            break

        n += 1