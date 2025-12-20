import sympy as sp
from z3 import *
import time

a = sp.symbols('a', integer = True, positive = True)
c = sp.symbols('c', integer = True, positive = True)

lower = 1
upper = a**3

max = 1

S0_file = "S0.txt"
G0_file = "G0.txt"
S_file = "S.txt"
C_file = "C.txt"

def read_polynomials(file):
    S = set()
    f = open(file, 'r')
    for line in f:
        poly = sp.sympify(line.strip(), locals = {'a': a, 'c': c})
        S.add(poly)
    f.close()
    return S

S0 = read_polynomials(S0_file)
G0 = read_polynomials(G0_file)

def bounded_integer_polynomial(r):
    A = Int('a')
    C = Int('c')

    x = Int('x')
    y = Int('y')

    R = eval(str(r), {'a': A, 'c': C})
    Lower = eval(str(lower), {'a': A, 'c': C})
    Upper = eval(str(upper), {'a': A, 'c': C})

    s = Solver()

    s.add(And(R >= Lower, R <= Upper))
    s.add(C >= 1)
    s.add(A >= C + 2)
    s.add(A * x + C * y == 1)

    return s.check() == sat

def find_polynomials(S0, G0, max):
    S = S0
    G = G0

    for i in range(1, max + 1):
        temp = set()

        for p in S:
            for q in S:
                quo, rem = sp.div(p - q, c)
                r = sp.expand(quo)
                if rem == 0 and bounded_integer_polynomial(r):
                    G.add(r)

        for p in S:
            for q in G:
                r = sp.expand(p + c * q)
                if bounded_integer_polynomial(r):
                    temp.add(r)
                r = sp.expand(p - c * q)
                if bounded_integer_polynomial(r):
                    temp.add(r)

        S = S.union(temp)

    C = set()
    temp = set()

    for p in S:
        for q in S:
            x = sp.expand(p)
            y = sp.expand(p - c * q)
            z = sp.expand(a * q)
            if bounded_integer_polynomial(x) and bounded_integer_polynomial(y) and bounded_integer_polynomial(z):
                temp.add(x)
                temp.add(y)
                temp.add(z)
                C.add((x, y, z))

    S = S.union(temp)
    return S, C

start = time.time()
S, C = find_polynomials(S0, G0, max)
end = time.time()
print(f"Time: {end - start} seconds")

f = open(S_file, 'w')
for s in S:
    f.write(str(s) + '\n')
f.close()

f = open(C_file, 'w')
for c in C:
    f.write(str(c) + '\n')
f.close()
